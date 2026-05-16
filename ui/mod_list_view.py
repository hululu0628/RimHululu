"""Mod scanning worker thread."""
from PySide6.QtCore import QThread, Signal

from src.models.instance import GameInstance


class ScanWorker(QThread):
    """Background thread for mod scanning."""
    finished_scan = Signal(object)

    def __init__(self, instance: GameInstance):
        super().__init__()
        self.instance = instance

    def run(self):
        from src.data.mod_cache import get_cached_mods, save_mod_cache
        from src.services.mod_scanner import scan_all_mods

        cached = get_cached_mods(self.instance)
        if cached is not None:
            self.finished_scan.emit(cached)
            return

        mods = scan_all_mods(self.instance)
        if mods:
            save_mod_cache(self.instance, mods)
        self.finished_scan.emit(mods)
