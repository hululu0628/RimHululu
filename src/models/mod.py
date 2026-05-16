"""Mod info model - parsed from About/About.xml."""
from dataclasses import dataclass, field


@dataclass
class ModInfo:
    """Represents a single RimWorld mod discovered on disk."""
    package_id: str                     # unique identifier (lowercase)
    name: str
    source_path: str                    # absolute path to mod folder
    author: str = ""
    supported_versions: list[str] = field(default_factory=list)
    mod_version: str = ""               # optional <modVersion>
    dependencies: list[str] = field(default_factory=list)
    load_after: list[str] = field(default_factory=list)
    load_before: list[str] = field(default_factory=list)
    incompatible_with: list[str] = field(default_factory=list)
    description: str = ""                # from About.xml <description>
    source: str = "local"               # "gamedata" | "local" | "steam"
    steam_workshop_id: str = ""         # only for steam mods
    is_dlc: bool = False
