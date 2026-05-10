"""Mod list view - tabular display of mods with drag-reorder, enable/disable."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableView, QHeaderView,
    QAbstractItemView, QLabel, QPushButton, QHBoxLayout,
)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, Signal

from src.models.instance import GameInstance


class ModTableModel(QAbstractTableModel):
    COLUMNS = ["启用", "Package ID", "名称", "版本", "来源"]

    def __init__(self):
        super().__init__()
        self._mods: list[dict] = []
        self._enabled: set[str] = set()

    def set_data(self, mods: list[dict], enabled: set[str]):
        self.beginResetModel()
        self._mods = mods
        self._enabled = enabled
        self.endResetModel()

    def enabled_package_ids(self) -> set[str]:
        return self._enabled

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

        if col == 0 and role == Qt.CheckStateRole:
            return Qt.Checked if mod["package_id"] in self._enabled else Qt.Unchecked

        if role == Qt.DisplayRole:
            if col == 1:
                return mod.get("package_id", "")
            elif col == 2:
                return mod.get("name", "")
            elif col == 3:
                return mod.get("mod_version", "")
            elif col == 4:
                return mod.get("source", "local")
        return None

    def flags(self, index):
        f = super().flags(index)
        if index.column() == 0:
            mod = self._mods[index.row()]
            if not mod.get("is_dlc", False):
                f |= Qt.ItemIsUserCheckable
        return f

    def setData(self, index, value, role=Qt.EditRole):
        if index.column() == 0 and role == Qt.CheckStateRole:
            mod = self._mods[index.row()]
            pid = mod["package_id"]
            if mod.get("is_dlc", False):
                return False
            if value == Qt.Checked:
                self._enabled.add(pid)
            else:
                self._enabled.discard(pid)
            self.dataChanged.emit(index, index, [role])
            return True
        return False

    # Drag-drop support
    def supportedDropActions(self):
        return Qt.MoveAction

    def flags(self, index):
        f = Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsDragEnabled
        if index.column() == 0:
            mod = self._mods[index.row()]
            if not mod.get("is_dlc", False):
                f |= Qt.ItemIsUserCheckable
        return f


class ModListView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Toolbar
        toolbar = QHBoxLayout()
        self.info_label = QLabel("Mod 列表")
        toolbar.addWidget(self.info_label)
        toolbar.addStretch()
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self._on_refresh)
        toolbar.addWidget(self.refresh_btn)
        layout.addLayout(toolbar)

        # Table
        self.table = QTableView()
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setDragEnabled(True)
        self.table.setAcceptDrops(True)
        self.table.setDragDropMode(QAbstractItemView.InternalMove)
        self.table.setDropIndicatorShown(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self._model = ModTableModel()
        self.table.setModel(self._model)
        self._instance: GameInstance = None

    def load_instance(self, instance: GameInstance):
        """Called when an instance is selected. Will be fleshed out in Phase 3."""
        self._instance = instance
        self.info_label.setText(f"实例: {instance.name} [{instance.detected_version}]")
        # Placeholder: Phase 3 will scan mods and populate the table
        self._model.set_data([], set())

    def _on_refresh(self):
        if self._instance:
            self.load_instance(self._instance)
