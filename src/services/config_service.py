"""Read and write RimWorld's ModsConfig.xml with automatic backup."""
import os
import xml.etree.ElementTree as ET
from typing import Optional

from src.models.config import ModListConfig
from src.models.instance import GameInstance
from src.data import config_store


def _config_dir(instance: GameInstance) -> str:
    """Return the Config directory for this instance."""
    if instance.save_data_path:
        return os.path.join(instance.save_data_path, "Config")
    return os.path.join(get_default_config_root(), "Config")


def get_default_config_root() -> str:
    """Return RimWorld's default config/save root directory."""
    appdata = os.environ.get("APPDATA", "")
    local_low = appdata.replace("Roaming", "LocalLow") if "Roaming" in appdata else ""
    if not local_low:
        import tempfile
        return tempfile.gettempdir()
    return os.path.join(local_low, "Ludeon Studios",
                        "RimWorld by Ludeon Studios")


def get_default_config_dir() -> str:
    """Return RimWorld's default Config directory."""
    return os.path.join(get_default_config_root(), "Config")


def _mods_config_path(instance: GameInstance) -> str:
    return os.path.join(_config_dir(instance), "ModsConfig.xml")


def read_mods_config(instance: GameInstance) -> Optional[ModListConfig]:
    """Read existing ModsConfig.xml. Returns None if not found."""
    path = _mods_config_path(instance)
    if not os.path.isfile(path):
        return None

    try:
        tree = ET.parse(path)
        root = tree.getroot()

        version = ""
        v_el = root.find("version")
        if v_el is not None and v_el.text:
            version = v_el.text.strip()

        active_mods = []
        am_el = root.find("activeMods")
        if am_el is not None:
            active_mods = [li.text.strip() for li in am_el.findall("li") if li.text]

        known_expansions = []
        ke_el = root.find("knownExpansions")
        if ke_el is not None:
            known_expansions = [li.text.strip() for li in ke_el.findall("li") if li.text]

        return ModListConfig(
            instance_id=instance.id,
            game_version=version,
            active_mods=active_mods,
            known_expansions=known_expansions,
        )
    except (ET.ParseError, FileNotFoundError):
        return None


def write_mods_config(instance: GameInstance, active_mods: list[str],
                      known_expansions: list[str] = None) -> None:
    """Write ModsConfig.xml. Backs up existing file first."""
    # Backup existing
    path = _mods_config_path(instance)
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            config_store.backup_mods_config(instance.id, f.read())

    if known_expansions is None:
        known_expansions = []

    # Build XML
    root = ET.Element("ModsConfigData")
    version_el = ET.SubElement(root, "version")
    version_el.text = instance.detected_version

    am_el = ET.SubElement(root, "activeMods")
    for pid in active_mods:
        li = ET.SubElement(am_el, "li")
        li.text = pid.lower()

    if known_expansions:
        ke_el = ET.SubElement(root, "knownExpansions")
        for name in known_expansions:
            li = ET.SubElement(ke_el, "li")
            li.text = name

    # Ensure directory exists
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Pretty-print XML
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def ensure_save_data_dirs(instance_or_path) -> None:
    """Create Config/ and Saves/ directories. Accepts GameInstance or str path."""
    if isinstance(instance_or_path, GameInstance):
        inst = instance_or_path
        if inst.save_data_path:
            base = inst.save_data_path
        else:
            base = get_default_config_root()
    else:
        base = instance_or_path
    for sub in ("Config", "Saves"):
        d = os.path.join(base, sub)
        os.makedirs(d, exist_ok=True)
