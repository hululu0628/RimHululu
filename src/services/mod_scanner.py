"""Mod scanner: discovers mods from Data/, Mods/, and Steam Workshop.

Parses About/About.xml for each mod folder and returns ModInfo objects.
"""
import os
import xml.etree.ElementTree as ET
from typing import Optional

from src.models.mod import ModInfo
from src.models.instance import GameInstance
from src.services.steam_service import get_workshop_path


def scan_all_mods(instance: GameInstance) -> list[ModInfo]:
    """Scan all three mod sources for a game instance, filter by version."""
    mods = []

    # 1. Game Data/ (Core + DLCs)
    data_path = os.path.join(instance.game_path, "Data")
    if os.path.isdir(data_path):
        for folder in sorted(os.listdir(data_path)):
            full = os.path.join(data_path, folder)
            if not os.path.isdir(full):
                continue
            about = os.path.join(full, "About", "About.xml")
            if os.path.isfile(about):
                mod = _parse_about_xml(about, full, "gamedata")
                pid_lower = mod.package_id.lower()
                mod.is_dlc = bool(pid_lower.startswith("ludeon.rimworld") and
                                  pid_lower != "ludeon.rimworld")
                mods.append(mod)

    # 2. Local Mods/
    mods_path = os.path.join(instance.game_path, "Mods")
    if os.path.isdir(mods_path):
        for folder in sorted(os.listdir(mods_path)):
            full = os.path.join(mods_path, folder)
            if not os.path.isdir(full):
                continue
            about = os.path.join(full, "About", "About.xml")
            if os.path.isfile(about):
                mod = _parse_about_xml(about, full, "local")
                mods.append(mod)

    # 3. Steam Workshop
    workshop = get_workshop_path()
    if workshop and os.path.isdir(workshop):
        for folder in sorted(os.listdir(workshop)):
            full = os.path.join(workshop, folder)
            if not os.path.isdir(full):
                continue
            about = os.path.join(full, "About", "About.xml")
            if os.path.isfile(about):
                mod = _parse_about_xml(about, full, "steam")
                mod.steam_workshop_id = folder
                mods.append(mod)

    # Filter by game version
    version = instance.detected_version
    if version:
        mods = _filter_by_version(mods, version)

    return mods


def _parse_about_xml(about_path: str, source_path: str, source: str) -> ModInfo:
    """Parse About/About.xml and return a ModInfo. Graceful on malformed XML."""
    try:
        tree = ET.parse(about_path)
        root = tree.getroot()
    except ET.ParseError:
        # Malformed XML — return minimal ModInfo
        folder_name = os.path.basename(source_path)
        return ModInfo(
            package_id=f"unknown.{folder_name}",
            name=folder_name,
            source_path=source_path,
            source=source,
        )

    def _li_values(tag: str) -> list[str]:
        el = root.find(tag)
        if el is None:
            return []
        return [li.text.strip() for li in el.findall("li") if li.text]

    def _text(tag: str) -> str:
        el = root.find(tag)
        return el.text.strip() if el is not None and el.text else ""

    def _dep_package_ids() -> list[str]:
        """Extract packageId from modDependencies/li elements."""
        deps_el = root.find("modDependencies")
        if deps_el is None:
            return []
        result = []
        for li in deps_el.findall("li"):
            pid_el = li.find("packageId")
            if pid_el is not None and pid_el.text:
                result.append(pid_el.text.strip())
        return result

    return ModInfo(
        package_id=_text("packageId") or f"unknown.{os.path.basename(source_path)}",
        name=_text("name") or os.path.basename(source_path),
        author=_text("author"),
        supported_versions=_li_values("supportedVersions"),
        mod_version=_text("modVersion"),
        dependencies=_dep_package_ids(),
        load_after=_li_values("loadAfter"),
        load_before=_li_values("loadBefore"),
        incompatible_with=_li_values("incompatibleWith"),
        source=source,
        source_path=source_path,
    )


def _filter_by_version(mods: list[ModInfo], game_version: str) -> list[ModInfo]:
    """Filter mods: keep if supported_versions is empty or contains game_version prefix."""
    # Normalize: extract major.minor from e.g. "1.5.4243 rev1234"
    parts = game_version.replace("rev", ".").split(".")
    if len(parts) >= 2:
        major_minor = f"{parts[0]}.{parts[1]}"
    else:
        major_minor = game_version

    result = []
    for mod in mods:
        if not mod.supported_versions:
            result.append(mod)
            continue
        for sv in mod.supported_versions:
            if sv == major_minor or sv.startswith(major_minor):
                result.append(mod)
                break
    return result


def scan_directory(directory: str) -> list[ModInfo]:
    """Scan a single directory for mods (utility for refreshing one source)."""
    if not os.path.isdir(directory):
        return []
    mods = []
    for folder in sorted(os.listdir(directory)):
        full = os.path.join(directory, folder)
        if not os.path.isdir(full):
            continue
        about = os.path.join(full, "About", "About.xml")
        if os.path.isfile(about):
            mods.append(_parse_about_xml(about, full, "local"))
    return mods
