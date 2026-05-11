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


def get_all_steam_libraries() -> list[str]:
    """Return all Steam library paths (main + additional)."""
    steam_path = find_steam_path()
    if not steam_path:
        return []

    libs = [steam_path]

    # Parse libraryfolders.vdf for additional library paths
    vdf_path = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
    if os.path.isfile(vdf_path):
        try:
            import re
            with open(vdf_path, "r", encoding="utf-8") as f:
                content = f.read()
            # Match "path"\t\t"C:\\path\\to\\library"
            for m in re.finditer(r'"path"\s+"([^"]+)"', content):
                p = m.group(1).replace("\\\\", "\\")
                p = os.path.normpath(p)
                if os.path.isdir(p) and p not in libs:
                    libs.append(p)
        except Exception:
            pass

    return libs


def get_workshop_path() -> str:
    """Return first Workshop path found (backward compatible)."""
    paths = get_workshop_paths()
    return paths[0] if paths else ""


def get_workshop_paths() -> list[str]:
    """Return ALL RimWorld Workshop content folder paths across all libraries."""
    result = []
    for lib in get_all_steam_libraries():
        workshop = os.path.join(lib, "steamapps", "workshop", "content", "294100")
        if os.path.isdir(workshop):
            result.append(workshop)
    return result


def get_steam_rimworld_path() -> str:
    """Return Steam-installed RimWorld directory, or "" if not found.

    Searches all Steam libraries for the RimWorld installation.
    """
    for lib in get_all_steam_libraries():
        common = os.path.join(lib, "steamapps", "common", "RimWorld")
        if os.path.isdir(common) and os.path.isfile(
            os.path.join(common, "RimWorldWin64.exe")
        ):
            return common
    return ""


def is_steam_available() -> bool:
    """Check if Steam is installed and accessible."""
    return bool(find_steam_path())
