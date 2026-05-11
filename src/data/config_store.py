"""JSON persistence layer for app settings and instance configs.

Directory structure:
    %AppData%/Roaming/RimHululu/
        settings.json              # AppSettings serialized as JSON
        instances/{uuid}.json      # one file per GameInstance
        mod-cache/{uuid}.json      # cached ModInfo[] per instance
        backups/{uuid}/            # ModsConfig.xml backups
"""

import json
import os
from pathlib import Path
from typing import Optional

from src.models.config import AppSettings
from src.models.instance import GameInstance


def _get_data_dir() -> Path:
    appdata = os.environ.get("APPDATA", "")
    if not appdata:
        appdata = str(Path.home() / "AppData" / "Roaming")
    return Path(appdata) / "RimHululu"


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _read_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, data: object) -> None:
    _ensure_dir(path.parent)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


# ---- AppSettings ----

def load_settings() -> AppSettings:
    path = _get_data_dir() / "settings.json"
    if not path.exists():
        return AppSettings()
    raw = _read_json(path)
    return AppSettings(
        instances=raw.get("instances", []),
        language=raw.get("language", "zh_CN"),
        theme=raw.get("theme", "system"),
    )


def save_settings(settings: AppSettings) -> None:
    path = _get_data_dir() / "settings.json"
    _write_json(path, {
        "instances": settings.instances,
        "language": settings.language,
        "theme": settings.theme,
    })


# ---- GameInstance ----

def load_instance(instance_id: str) -> Optional[GameInstance]:
    path = _get_data_dir() / "instances" / f"{instance_id}.json"
    if not path.exists():
        return None
    raw = _read_json(path)
    return GameInstance(
        id=raw["id"],
        name=raw["name"],
        game_path=raw["game_path"],
        save_data_path=raw.get("save_data_path", ""),
        instance_type=raw.get("instance_type", "local"),
        detected_version=raw.get("detected_version", ""),
        steam_beta_branch=raw.get("steam_beta_branch", ""),
        created_at=raw.get("created_at", ""),
        last_launched_at=raw.get("last_launched_at", ""),
    )


def save_instance(instance: GameInstance) -> None:
    path = _get_data_dir() / "instances" / f"{instance.id}.json"
    _write_json(path, {
        "id": instance.id,
        "name": instance.name,
        "game_path": instance.game_path,
        "save_data_path": instance.save_data_path,
        "instance_type": instance.instance_type,
        "detected_version": instance.detected_version,
        "steam_beta_branch": instance.steam_beta_branch,
        "created_at": instance.created_at,
        "last_launched_at": instance.last_launched_at,
    })


def delete_instance_file(instance_id: str) -> None:
    path = _get_data_dir() / "instances" / f"{instance_id}.json"
    if path.exists():
        path.unlink()


def list_instance_ids() -> list[str]:
    dir_path = _get_data_dir() / "instances"
    _ensure_dir(dir_path)
    return sorted([
        p.stem for p in dir_path.glob("*.json")
    ])


# ---- Mod cache ----

def load_mod_cache_meta(instance_id: str) -> dict:
    """Return {fingerprint: ..., updated_at: ...} or {} if no cache."""
    path = _get_data_dir() / "mod-cache" / f"{instance_id}.json"
    if not path.exists():
        return {}
    raw = _read_json(path)
    return {
        "fingerprint": raw.get("fingerprint", ""),
        "updated_at": raw.get("updated_at", ""),
    }


def load_mod_cache(instance_id: str) -> list[dict]:
    path = _get_data_dir() / "mod-cache" / f"{instance_id}.json"
    if not path.exists():
        return []
    raw = _read_json(path)
    return raw.get("mods", [])


def save_mod_cache(instance_id: str, mods: list[dict],
                   fingerprint: str = "", cache_version: int = 0) -> None:
    from datetime import datetime
    path = _get_data_dir() / "mod-cache" / f"{instance_id}.json"
    _write_json(path, {
        "cache_version": cache_version,
        "fingerprint": fingerprint,
        "updated_at": datetime.now().isoformat(),
        "mods": mods,
    })


def clear_mod_cache(instance_id: str) -> None:
    path = _get_data_dir() / "mod-cache" / f"{instance_id}.json"
    if path.exists():
        path.unlink()


# ---- ModsConfig backups ----

def backup_mods_config(instance_id: str, xml_content: str) -> None:
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = _get_data_dir() / "backups" / instance_id / f"ModsConfig_{ts}.xml"
    _ensure_dir(path.parent)
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml_content)
