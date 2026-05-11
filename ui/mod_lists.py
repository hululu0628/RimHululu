"""Dual mod list widgets — enabled (left) and disabled (right) with drag-drop."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QLabel, QAbstractItemView,
)
from PySide6.QtCore import Qt, Signal, QMimeData, QByteArray
from PySide6.QtGui import QColor


class _ModListWidget(QListWidget):
    """List with cross-list drag-drop and optional internal reorder."""
    mods_dropped = Signal(str, list)  # source_list_id, [package_ids]

    def __init__(self, list_id: str):
        super().__init__()
        self._list_id = list_id
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDrop)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self._mods: list = []

        # Source icons
        self._source_icon = {"steam": "🛠", "local": "📁", "gamedata": "🎮"}

    def set_mods(self, mods):
        self._mods = list(mods)
        self.clear()
        for m in self._mods:
            icon = self._source_icon.get(m.source, "?")
            text = f"{m.name}\n{icon} {m.mod_version or '—'}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, m.package_id)
            item.setToolTip(f"{m.package_id}\n{m.source_path}")
            if m.is_dlc:
                item.setForeground(QColor("#ffc533"))
            elif m.source == "gamedata":
                item.setForeground(QColor("#6a6b6c"))
            self.addItem(item)

    def get_mods(self):
        return list(self._mods)

    def remove_mod_by_pid(self, pid: str):
        lower = pid.lower()
        for i, m in enumerate(self._mods):
            if m.package_id.lower() == lower:
                del self._mods[i]
                self.takeItem(i)
                return m
        return None

    def add_mod(self, mod):
        self._mods.append(mod)
        icon = self._source_icon.get(mod.source, "?")
        text = f"{mod.name}\n{icon} {mod.mod_version or '—'}"
        item = QListWidgetItem(text)
        item.setData(Qt.UserRole, mod.package_id)
        item.setToolTip(f"{mod.package_id}\n{mod.source_path}")
        if mod.is_dlc:
            item.setForeground(QColor("#ffc533"))
        elif mod.source == "gamedata":
            item.setForeground(QColor("#6a6b6c"))
        self.addItem(item)

    def mimeData(self, items):
        pids = []
        for it in items:
            pid = it.data(Qt.UserRole)
            if pid and any(m.package_id.lower() == pid.lower() for m in self._mods):
                pids.append(pid)
        if not pids:
            return None
        data = QMimeData()
        data.setData("application/x-rimhululu-mod",
                     QByteArray((",".join(pids) + "|" + self._list_id).encode()))
        return data

    def dropMimeData(self, data, action, row, column, parent):
        if not data.hasFormat("application/x-rimhululu-mod"):
            # Internal reorder: accept default behavior
            return super().dropMimeData(data, action, row, column, parent)
        return True  # Accept; actual transfer handled by controller

    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat("application/x-rimhululu-mod"):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData().hasFormat("application/x-rimhululu-mod"):
            raw = bytes(event.mimeData().data(
                "application/x-rimhululu-mod")).decode()
            parts = raw.split("|")
            pids = parts[0].split(",")
            source_list = parts[1] if len(parts) > 1 else ""
            if source_list != self._list_id:
                self.mods_dropped.emit(source_list, pids)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def clear(self):
        self._mods = []
        super().clear()


class EnabledList(QWidget):
    """Currently enabled mods. Supports internal reorder + drag-out to disable."""
    mod_moved = Signal()
    mod_selected = Signal(object)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.header = QLabel("已启用")
        self.header.setStyleSheet(
            "font-size: 14px; font-weight: 500; color: #f4f4f6; "
            "padding: 4px 8px; background: transparent;")
        layout.addWidget(self.header)
        self.list_widget = _ModListWidget("enabled")
        self.list_widget.currentItemChanged.connect(self._on_select)
        layout.addWidget(self.list_widget)

    def set_mods(self, mods):
        self.list_widget.set_mods(mods)
        self.header.setText(f"已启用 ({len(mods)})")

    def get_mods(self):
        return self.list_widget.get_mods()

    def clear(self):
        self.list_widget.clear()
        self.header.setText("已启用")

    def set_loading(self):
        self.list_widget.clear()
        self.list_widget.addItem("加载中...")
        self.header.setText("已启用")

    def _on_select(self, current, previous):
        if current:
            pid = current.data(Qt.UserRole)
            for m in self.list_widget.get_mods():
                if m.package_id.lower() == pid.lower():
                    self.mod_selected.emit(m)
                    return


class DisabledList(QWidget):
    """Currently disabled mods. Drag-out to enable."""
    mod_moved = Signal()
    mod_selected = Signal(object)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.header = QLabel("未启用")
        self.header.setStyleSheet(
            "font-size: 14px; font-weight: 500; color: #f4f4f6; "
            "padding: 4px 8px; background: transparent;")
        layout.addWidget(self.header)
        self.list_widget = _ModListWidget("disabled")
        self.list_widget.currentItemChanged.connect(self._on_select)
        layout.addWidget(self.list_widget)

    def set_mods(self, mods):
        self.list_widget.set_mods(mods)
        self.header.setText(f"未启用 ({len(mods)})")

    def get_mods(self):
        return self.list_widget.get_mods()

    def clear(self):
        self.list_widget.clear()
        self.header.setText("未启用")

    def set_loading(self):
        self.list_widget.clear()
        self.list_widget.addItem("加载中...")
        self.header.setText("未启用")

    def _on_select(self, current, previous):
        if current:
            pid = current.data(Qt.UserRole)
            for m in self.list_widget.get_mods():
                if m.package_id.lower() == pid.lower():
                    self.mod_selected.emit(m)
                    return
