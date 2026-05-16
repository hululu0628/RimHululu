"""Mod cache: JSON persistence for scanned mod lists with timestamp invalidation.

Cache lives at %APPDATA%/Roaming/RimHululu/mod-cache/{instance_id}.json
Cache is invalidated when: code version changes, or any scanned directory changes.
"""

CACHE_VERSION = 3  # Bump when scanner logic changes to auto-invalidate old caches

import os
from pathlib import Path
from typing import Optional

from src.models.mod import ModInfo
from src.models.instance import GameInstance
from src.data import config_store
from src.services.steam_service import get_workshop_paths


def _get_source_dirs(instance: GameInstance) -> list[str]:
    """Return the directories that mod_scanner reads from."""
    dirs = []
    data = os.path.join(instance.game_path, "Data")
    mods = os.path.join(instance.game_path, "Mods")
    if os.path.isdir(data):
        dirs.append(data)
    if os.path.isdir(mods):
        dirs.append(mods)
    if instance.instance_type in ("steam", "steam_depot"):
        for w in get_workshop_paths():
            dirs.append(w)
    return dirs


def _compute_fingerprint(instance: GameInstance) -> str:
    """Compute a fingerprint from subfolder listing + mtime."""
    parts = []
    for d in _get_source_dirs(instance):
        try:
            items = sorted(os.listdir(d)) if os.path.isdir(d) else []
            items_str = ",".join(items)
            mtime = os.path.getmtime(d)
            import hashlib
            digest = hashlib.md5(items_str.encode()).hexdigest()[:8]
            parts.append(f"{d}:{mtime}:{len(items)}:{digest}")
        except OSError:
            parts.append(f"{d}:error")
    return "|".join(parts)


def _mod_to_dict(mod: ModInfo) -> dict:
    return {
        "package_id": mod.package_id,
        "name": mod.name,
        "author": mod.author,
        "supported_versions": mod.supported_versions,
        "mod_version": mod.mod_version,
        "description": mod.description,
        "dependencies": mod.dependencies,
        "load_after": mod.load_after,
        "load_before": mod.load_before,
        "incompatible_with": mod.incompatible_with,
        "source": mod.source,
        "source_path": mod.source_path,
        "steam_workshop_id": mod.steam_workshop_id,
        "is_dlc": mod.is_dlc,
    }


def _dict_to_mod(d: dict) -> ModInfo:
    return ModInfo(
        package_id=d["package_id"],
        name=d["name"],
        author=d.get("author", ""),
        supported_versions=d.get("supported_versions", []),
        mod_version=d.get("mod_version", ""),
        description=d.get("description", ""),
        dependencies=d.get("dependencies", []),
        load_after=d.get("load_after", []),
        load_before=d.get("load_before", []),
        incompatible_with=d.get("incompatible_with", []),
        source=d.get("source", "local"),
        source_path=d.get("source_path", ""),
        steam_workshop_id=d.get("steam_workshop_id", ""),
        is_dlc=d.get("is_dlc", False),
    )


def get_cached_mods(instance: GameInstance) -> Optional[list[ModInfo]]:
    """Return cached mods if fingerprint matches and version is current."""
    cache_entry = config_store.load_mod_cache_meta(instance.id)
    if not cache_entry:
        return None
    if cache_entry.get("cache_version") != CACHE_VERSION:
        return None
    current_fp = _compute_fingerprint(instance)
    if cache_entry.get("fingerprint") != current_fp:
        return None
    raw_mods = config_store.load_mod_cache(instance.id)
    if not raw_mods:
        return None
    return [_dict_to_mod(m) for m in raw_mods]


def save_mod_cache(instance: GameInstance, mods: list[ModInfo]) -> None:
    """Save mod list, fingerprint, and cache version."""
    config_store.save_mod_cache(
        instance.id,
        [_mod_to_dict(m) for m in mods],
        _compute_fingerprint(instance),
        CACHE_VERSION,
    )


def invalidate_cache(instance_id: str) -> None:
    """Force-invalidate the cache for an instance."""
    config_store.clear_mod_cache(instance_id)
