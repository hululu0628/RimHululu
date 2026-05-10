"""App-level config models."""
from dataclasses import dataclass, field


@dataclass
class ModListConfig:
    """Mirrors RimWorld's ModsConfig.xml - active mods in load order."""
    instance_id: str
    game_version: str = ""
    active_mods: list[str] = field(default_factory=list)     # ordered package_ids
    known_expansions: list[str] = field(default_factory=list)


@dataclass
class AppSettings:
    """Top-level application settings."""
    instances: list[str] = field(default_factory=list)  # list of instance IDs
    language: str = "zh_CN"
    theme: str = "system"  # "light" | "dark" | "system"
