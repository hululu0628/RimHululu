"""Steam integration: locate Steam installation and RimWorld Workshop folder.

Reads Steam install path from Windows registry, falls back to common paths,
then locates:
  - steamapps/workshop/content/294100/ (RimWorld Workshop mods)
  - steamapps/common/RimWorld/ (Steam RimWorld installation)
"""

import os
import sys
from pathlib import Path
from typing import Optional


def _read_registry_steam_path() -> Optional[str]:
    """Read Steam installation path from Windows registry."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:
        return None

    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for subkey in (
            r"Software\Valve\Steam",
            r"Software\WOW6432Node\Valve\Steam",
        ):
            try:
                key = winreg.OpenKey(hive, subkey)
                value, _ = winreg.QueryValueEx(key, "SteamPath")
                winreg.CloseKey(key)
                if value and os.path.isdir(value):
                    return value
            except (FileNotFoundError, OSError):
                continue
    return None


def _common_steam_paths() -> list[str]:
    """Return common Steam installation paths to check."""
    home = str(Path.home())
    candidates = []
    for drive in ("C:", "D:", "E:", "F:"):
        candidates.append(f"{drive}\\Program Files (x86)\\Steam")
        candidates.append(f"{drive}\\Program Files\\Steam")
        candidates.append(f"{drive}\\Steam")
    candidates.append(f"{home}\\Steam")
    candidates.append(f"{home}\\.steam\\steam")
    return candidates


def find_steam_path() -> str:
    """Locate the Steam installation directory. Returns "" if not found."""
    # Try registry first
    path = _read_registry_steam_path()
    if path and os.path.isdir(path):
        return path

    # Fall back to common paths
    for path in _common_steam_paths():
        if os.path.isdir(path):
            return path

    return ""


def get_workshop_path() -> str:
    """Return RimWorld Workshop content folder path, or "" if not found."""
    steam_path = find_steam_path()
    if not steam_path:
        return ""

    workshop = os.path.join(steam_path, "steamapps", "workshop", "content", "294100")
    if os.path.isdir(workshop):
        return workshop
    return ""


def get_steam_rimworld_path() -> str:
    """Return Steam-installed RimWorld directory, or "" if not found."""
    steam_path = find_steam_path()
    if not steam_path:
        return ""

    common = os.path.join(steam_path, "steamapps", "common", "RimWorld")
    if os.path.isdir(common):
        return common
    return ""


def is_steam_available() -> bool:
    """Check if Steam is installed and accessible."""
    return bool(find_steam_path())
