"""Launch RimWorld with correct arguments for save data isolation."""
import os
import subprocess
import sys
import urllib.parse
from datetime import datetime

from src.models.instance import GameInstance
from src.data import config_store


def _find_exe(game_path: str) -> str:
    """Find the RimWorld executable in the game directory."""
    for name in ("RimWorldWin64.exe", "RimWorldWin.exe", "RimWorld.exe"):
        path = os.path.join(game_path, name)
        if os.path.isfile(path):
            return path
    return ""


def launch_game(instance: GameInstance) -> subprocess.Popen | None:
    """Launch RimWorld for the given instance. Returns Popen or None on failure."""
    if instance.instance_type in ("steam", "steam_depot"):
        return _launch_steam(instance)
    else:
        return _launch_local(instance)


def _launch_local(instance: GameInstance) -> subprocess.Popen | None:
    """Launch local DRM-free RimWorld."""
    exe = _find_exe(instance.game_path)
    if not exe:
        raise FileNotFoundError(f"找不到 RimWorld 可执行文件: {instance.game_path}")

    args = [exe]
    save_path = instance.save_data_path
    if save_path:
        args.append(f"-savedatafolder={save_path}")

    # Update last launched
    instance.last_launched_at = datetime.now().isoformat()
    config_store.save_instance(instance)

    return subprocess.Popen(args, cwd=instance.game_path)


def _launch_steam(instance: GameInstance) -> subprocess.Popen | None:
    """Launch RimWorld via Steam protocol."""
    uri = "steam://run/294100"
    save_path = instance.save_data_path
    if save_path:
        encoded = urllib.parse.quote(f"-savedatafolder={save_path}", safe="")
        uri += f"//{encoded}"

    instance.last_launched_at = datetime.now().isoformat()
    config_store.save_instance(instance)

    if sys.platform == "win32":
        return subprocess.Popen(["cmd", "/c", "start", "", uri], shell=True)
    else:
        return subprocess.Popen(["xdg-open", uri])
