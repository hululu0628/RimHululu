"""Mod list view - tabular display with drag-reorder, enable/disable checkboxes."""
import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QHeaderView,
    QAbstractItemView, QLabel, QPushButton, QHBoxLayout,
    QMenu,
)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, Signal, QThread, QByteArray, QMimeData
from PySide6.QtGui import QColor

from src.models.instance import GameInstance
from src.models.mod import ModInfo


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


class ModTableModel(QAbstractTableModel):
    COLUMNS = ["", "Package ID", "名称", "版本", "来源"]

    def __init__(self):
        super().__init__()
        self._mods: list[ModInfo] = []
        self._enabled: set[str] = set()

    def set_data(self, mods: list[ModInfo], enabled: set[str]):
        self.beginResetModel()
        self._mods = mods
        self._enabled = {p.lower() for p in enabled}
        self.endResetModel()

    def mods(self) -> list[ModInfo]:
        return list(self._mods)

    def enabled_package_ids(self) -> list[str]:
        return [m.package_id for m in self._mods
                if m.package_id.lower() in self._enabled]

    def rowCount(self, parent=QModelIndex()):
        return len(self._mods)

    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS)

    def headerData(self, section, orientation, role):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self.COLUMNS[section]
        return None

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        mod = self._mods[index.row()]
        col = index.column()

        if role == Qt.DisplayRole:
            if col == 0:
                pid = mod.package_id.lower()
                return "☑" if pid in self._enabled else "☐"
            if col == 1:
                return mod.package_id
            elif col == 2:
                return mod.name
            elif col == 3:
                return mod.mod_version
            elif col == 4:
                labels = {"gamedata": "Core/DLC", "local": "本地", "steam": "Steam"}
                return labels.get(mod.source, mod.source)
            return ""

        if role == Qt.ForegroundRole:
            if mod.is_dlc:
                return QColor("#cc6600")
            if mod.source == "gamedata":
                return QColor("#555555")

        if role == Qt.ToolTipRole:
            lines = [f"Package ID: {mod.package_id}", f"Name: {mod.name}",
                     f"Author: {mod.author}", f"Source: {mod.source_path}"]
            if mod.dependencies:
                lines.append(f"依赖: {', '.join(mod.dependencies)}")
            if mod.load_after:
                lines.append(f"Load After: {', '.join(mod.load_after)}")
            if mod.incompatible_with:
                lines.append(f"不兼容: {', '.join(mod.incompatible_with)}")
            return "\n".join(lines)

        return None

    def flags(self, index):
        f = Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsDropEnabled
        if index.column() > 0:
            f |= Qt.ItemIsDragEnabled
        return f

    def supportedDropActions(self):
        return Qt.MoveAction

    def mimeData(self, indexes):
        """Serialize dragged row indices for InternalMove."""
        rows = sorted({idx.row() for idx in indexes})
        data = QMimeData()
        data.setData("application/x-rimhululu-rows",
                     QByteArray(",".join(str(r) for r in rows).encode()))
        return data

    def canDropMimeData(self, data, action, row, column, parent):
        return data.hasFormat("application/x-rimhululu-rows")

    def dropMimeData(self, data, action, row, column, parent):
        """Reorder rows based on drag-drop."""
        if not data.hasFormat("application/x-rimhululu-rows"):
            return False

        encoded = bytes(data.data("application/x-rimhululu-rows")).decode()
        source_rows = sorted([int(r) for r in encoded.split(",")], reverse=True)
        if not source_rows:
            return False

        if row < 0:
            row = self.rowCount()

        # Save items to move (from bottom to top)
        moved = [self._mods[r] for r in reversed(source_rows)]

        # Remove items from source positions (highest first)
        for src in source_rows:
            self.beginRemoveRows(QModelIndex(), src, src)
            del self._mods[src]
            self.endRemoveRows()

        # Calculate insert position accounting for removed items above
        insert_at = row
        for src in source_rows:
            if src < insert_at:
                insert_at -= 1

        # Insert at destination
        self.beginInsertRows(QModelIndex(), insert_at,
                             insert_at + len(moved) - 1)
        for i, item in enumerate(moved):
            self._mods.insert(insert_at + i, item)
        self.endInsertRows()

        return True


class ModListView(QWidget):
    mod_list_changed = Signal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        toolbar = QHBoxLayout()
        self.info_label = QLabel("未选择实例")
        toolbar.addWidget(self.info_label)
        toolbar.addStretch()
        self.scan_btn = QPushButton("重新扫描")
        self.scan_btn.setObjectName("outlineBtn")
        self.scan_btn.clicked.connect(self._on_refresh)
        toolbar.addWidget(self.scan_btn)
        layout.addLayout(toolbar)

        self.table = QTableView()
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setDragEnabled(True)
        self.table.setAcceptDrops(True)
        self.table.setDragDropMode(QAbstractItemView.DragDrop)
        self.table.setDropIndicatorShown(True)
        self.table.setDragDropOverwriteMode(False)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._on_context_menu)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 30)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.detail_label = QLabel("")
        self.detail_label.setStyleSheet("color: #9c9c9d; padding: 4px; font-size: 12px; background: transparent;")
        layout.addWidget(self.detail_label)

        self._model = ModTableModel()
        self.table.setModel(self._model)
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)
        self.table.clicked.connect(self._on_table_clicked)

        self._instance: GameInstance = None
        self._worker: ScanWorker = None

    def load_instance(self, instance: GameInstance):
        self._instance = instance
        self.info_label.setText(f"实例: {instance.name} [{instance.detected_version}]")
        self.detail_label.setText("正在扫描 Mod...")
        self.scan_btn.setEnabled(False)
        self._model.set_data([], set())

        self._worker = ScanWorker(instance)
        self._worker.finished_scan.connect(self._on_scan_done)
        self._worker.start()

    def _on_scan_done(self, mods: list[ModInfo]):
        self.scan_btn.setEnabled(True)
        count = len(mods)
        gamedata_count = sum(1 for m in mods if m.source == "gamedata")
        steam_count = sum(1 for m in mods if m.source == "steam")

        from src.services.config_service import read_mods_config
        existing = read_mods_config(self._instance)
        if existing and existing.active_mods:
            enabled = set(pkg.lower() for pkg in existing.active_mods)
            order_map = {pkg.lower(): i for i, pkg in enumerate(existing.active_mods)}
            mods.sort(key=lambda m: order_map.get(m.package_id.lower(), 9999))
        else:
            enabled = {m.package_id for m in mods if m.source == "gamedata"}

        self._model.set_data(mods, enabled)
        self.detail_label.setText(
            f"共 {count} 个 Mod | Core/DLC: {gamedata_count} | Steam: {steam_count} | "
            f"已启用: {len(enabled)}"
        )

    def _on_table_clicked(self, index):
        """Handle checkbox toggles via direct click (not Qt model setData)."""
        if index.column() != 0:
            return
        mod = self._model._mods[index.row()]
        if mod.is_dlc or mod.source == "gamedata":
            return
        self._toggle_mod(index.row())

    def _on_selection_changed(self):
        idx = self.table.currentIndex()
        if not idx.isValid():
            return
        mod = self._model._mods[idx.row()]
        self.detail_label.setText(
            f"选中: {mod.name} ({mod.package_id}) | "
            f"来源: {mod.source} | 路径: {mod.source_path}"
        )

    def _on_refresh(self):
        if self._instance:
            from src.data.mod_cache import invalidate_cache
            invalidate_cache(self._instance.id)
            self.load_instance(self._instance)

    def get_active_order(self) -> list[str]:
        return [m.package_id for m in self._model._mods
                if m.package_id.lower() in self._model._enabled]

    def all_mods(self) -> list[ModInfo]:
        return self._model.mods()

    def set_active_mods(self, package_ids: list[str]):
        self._model._enabled = {pkg.lower() for pkg in package_ids}
        self._model.layoutChanged.emit()

    def _on_context_menu(self, pos):
        index = self.table.indexAt(pos)
        if not index.isValid():
            return
        row = index.row()
        mod = self._model._mods[row]
        menu = QMenu(self)

        is_enabled = mod.package_id.lower() in self._model._enabled
        if not mod.is_dlc and mod.source != "gamedata":
            toggle_text = "禁用" if is_enabled else "启用"
            toggle_action = menu.addAction(toggle_text)
            toggle_action.triggered.connect(
                lambda r=row: self._toggle_mod(r))

        open_action = menu.addAction("打开 Mod 文件夹")
        open_action.triggered.connect(
            lambda p=mod.source_path: os.startfile(p))

        if mod.steam_workshop_id:
            wid = mod.steam_workshop_id
            steam_action = menu.addAction("Steam 创意工坊页面")
            steam_action.triggered.connect(
                lambda w=wid: webbrowser.open(
                    f"https://steamcommunity.com/sharedfiles/filedetails/"
                    f"?id={w}"))

        menu.exec(self.table.viewport().mapToGlobal(pos))

    def _toggle_mod(self, row: int):
        mod = self._model._mods[row]
        pid = mod.package_id.lower()
        if pid in self._model._enabled:
            self._model._enabled.discard(pid)
        else:
            self._model._enabled.add(pid)
        top_left = self._model.index(row, 0)
        bottom_right = self._model.index(row, self._model.columnCount() - 1)
        self._model.dataChanged.emit(top_left, bottom_right)
        self.mod_list_changed.emit()
