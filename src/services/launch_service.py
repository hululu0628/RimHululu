"""Launch RimWorld — Steam via steam://run, Local via exe + -savedatafolder.

Steam: launch via Steam URI protocol. ModsConfig.xml must already be written
       to RimWorld's default Config directory by the caller.
Local: launch directly with -savedatafolder for full save data isolation.
"""
import os
import subprocess
import sys
from datetime import datetime

from src.models.instance import GameInstance
from src.data import config_store


def _find_exe(game_path: str) -> str:
    for name in ("RimWorldWin64.exe", "RimWorldWin.exe", "RimWorld.exe"):
        path = os.path.join(game_path, name)
        if os.path.isfile(path):
            return path
    return ""


def launch_game(instance: GameInstance) -> subprocess.Popen | None:
    """Launch RimWorld for the given instance."""
    instance.last_launched_at = datetime.now().isoformat()
    config_store.save_instance(instance)

    if instance.instance_type in ("steam", "steam_depot"):
        return _launch_steam()
    else:
        return _launch_local(instance)


def _launch_local(instance: GameInstance) -> subprocess.Popen | None:
    exe = _find_exe(instance.game_path)
    if not exe:
        raise FileNotFoundError(f"找不到 RimWorld 可执行文件: {instance.game_path}")

    args = [exe]
    save_path = instance.save_data_path
    if save_path:
        args.append(f"-savedatafolder={save_path}")

    return subprocess.Popen(args, cwd=instance.game_path)


def _launch_steam() -> subprocess.Popen | None:
    if sys.platform == "win32":
        return subprocess.Popen(
            ["cmd", "/c", "start", "", "steam://run/294100"], shell=True
        )
    else:
        return subprocess.Popen(["xdg-open", "steam://run/294100"])
