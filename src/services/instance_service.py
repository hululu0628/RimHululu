"""Game instance management: create, read, update, delete, version detection."""
import os
from pathlib import Path
from typing import Optional

from src.models.instance import GameInstance
from src.data import config_store


def create_instance(
    name: str,
    game_path: str,
    instance_type: str = "local",
    save_data_path: str = "",
    steam_beta_branch: str = "",
) -> GameInstance:
    instance = GameInstance(
        name=name,
        game_path=game_path,
        instance_type=instance_type,
        save_data_path="",
        steam_beta_branch=steam_beta_branch,
    )
    instance.detected_version = detect_game_version(game_path)
    _finalize_save_path(instance, save_data_path)
    config_store.save_instance(instance)
    return instance


def _finalize_save_path(instance: GameInstance, user_save_path: str):
    """Set instance.save_data_path based on instance_type and user input."""
    if instance.instance_type in ("steam", "steam_depot"):
        instance.save_data_path = ""
        return
    if user_save_path:
        instance.save_data_path = user_save_path
        return
    # Local with no user path: auto-generate isolated directory
    appdata = os.environ.get("APPDATA", "")
    if not appdata:
        appdata = str(os.path.join(os.path.expanduser("~"), "AppData", "Roaming"))
    instance.save_data_path = os.path.join(
        appdata, "RimHululu", "instances", instance.id, "data")


def update_instance(instance: GameInstance) -> None:
    instance.detected_version = detect_game_version(instance.game_path)
    _finalize_save_path(instance, instance.save_data_path)
    config_store.save_instance(instance)


def delete_instance(instance_id: str) -> None:
    config_store.delete_instance_file(instance_id)
    settings = config_store.load_settings()
    if instance_id in settings.instances:
        settings.instances.remove(instance_id)
    config_store.save_settings(settings)


def get_instance(instance_id: str) -> Optional[GameInstance]:
    return config_store.load_instance(instance_id)


def get_all_instances() -> list[GameInstance]:
    ids = config_store.list_instance_ids()
    instances = []
    for iid in ids:
        inst = config_store.load_instance(iid)
        if inst:
            instances.append(inst)
    return instances


def detect_game_version(game_path: str) -> str:
    """Read game version from Version.txt or exe metadata."""
    if not game_path:
        return ""

    # Try Version.txt first
    version_file = os.path.join(game_path, "Version.txt")
    if os.path.exists(version_file):
        try:
            with open(version_file, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            pass

    # Fallback: try reading from executable FileVersion (Windows only)
    for exe_name in ("RimWorldWin64.exe", "RimWorldWin.exe", "RimWorld.exe"):
        exe_path = os.path.join(game_path, exe_name)
        if os.path.exists(exe_path):
            try:
                import subprocess
                import sys
                if sys.platform == "win32":
                    result = subprocess.run(
                        ["powershell", "-Command",
                         f"(Get-Item '{exe_path}').VersionInfo.FileVersion"],
                        capture_output=True, text=True, timeout=10
                    )
                    if result.returncode == 0 and result.stdout.strip():
                        return result.stdout.strip()
            except Exception:
                pass
            break

    return ""


def resolve_save_data_path(instance: GameInstance) -> str:
    """Return the effective save data path for this instance.

    If user configured a custom path, use it.
    Otherwise return empty string (RimWorld uses default location).
    """
    if instance.save_data_path:
        return instance.save_data_path
    return ""
