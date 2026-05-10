"""Game instance model."""
from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class GameInstance:
    """A managed RimWorld installation (one per game version)."""
    name: str
    game_path: str
    save_data_path: str = ""
    instance_type: str = "local"          # "local" | "steam" | "steam_depot"
    detected_version: str = ""            # e.g. "1.5.4243"
    steam_beta_branch: str = ""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_launched_at: str = ""
