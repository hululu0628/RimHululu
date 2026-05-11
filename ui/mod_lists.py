"""Dual mod list widgets — enabled (left) and disabled (right) with drag-drop."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QLabel,
    QAbstractItemView, QStyledItemDelegate, QStyle,
)
from PySide6.QtCore import Qt, Signal, QMimeData, QByteArray, QSize
from PySide6.QtGui import QColor, QPainter, QPen

SOURCE_ROLE = Qt.UserRole + 1  # stores "steam" | "local" | "gamedata"
SOURCE_BARS = {"steam": "#ffffff", "local": "#57c1ff", "gamedata": "#ffc533"}


class SourceBarDelegate(QStyledItemDelegate):
    """Draws a 3px colored bar on the left of each item based on mod source."""

    def paint(self, painter, option, index):
        painter.save()

        # Draw selection background
        if option.state & QStyle.State_Selected:
            painter.fillRect(option.rect, option.palette.highlight())

        # Draw 3px source color bar
        source = index.data(SOURCE_ROLE)
        bar_color = QColor(SOURCE_BARS.get(source, "#434345"))
        bar_rect = option.rect.adjusted(0, 2, 0, -2)
        bar_rect.setWidth(3)
        painter.fillRect(bar_rect, bar_color)

        # Draw text
        text = index.data(Qt.DisplayRole) or ""
        text_rect = option.rect.adjusted(10, 0, -4, 0)
        painter.setPen(QColor("#cdcdcd") if not (option.state & QStyle.State_Selected)
                       else QColor("#ffffff"))
        painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, text)
        painter.restore()

    def sizeHint(self, option, index):
        return QSize(0, 28)


class _ModListWidget(QListWidget):
    """List with cross-list drag-drop and internal reorder."""
    mods_dropped = Signal(str, list, int)  # source_list_id, [pids], target_row

    def __init__(self, list_id: str):
        super().__init__()
        self._list_id = list_id
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDrop)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setWordWrap(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setItemDelegate(SourceBarDelegate())
        self._mods: list = []

    def set_mods(self, mods):
        super().clear()
        self._mods = list(mods)
        for m in self._mods:
            item = QListWidgetItem(m.name)
            item.setData(Qt.UserRole, m.package_id)
            item.setData(SOURCE_ROLE, m.source)
            item.setToolTip(f"{m.package_id}\n{m.source_path}")
            item.setSizeHint(QSize(0, 28))
            self.addItem(item)

    def get_mods(self):
        return list(self._mods)

    def sync_mods_from_items(self):
        """Re-sync _mods order from widget item order (after internal reorder)."""
        pids = []
        for i in range(self.count()):
            pid = self.item(i).data(Qt.UserRole)
            if pid:
                pids.append(pid.lower())
        self._mods.sort(key=lambda m: pids.index(m.package_id.lower())
                         if m.package_id.lower() in pids else 9999)

    def remove_mod_by_pid(self, pid: str):
        lower = pid.lower()
        for i, m in enumerate(self._mods):
            if m.package_id.lower() == lower:
                del self._mods[i]
                self.takeItem(i)
                return m
        for i in range(self.count()):
            if self.item(i).data(Qt.UserRole).lower() == lower:
                self.takeItem(i)
                break
        return None

    def add_mod(self, mod):
        self._mods.append(mod)
        item = QListWidgetItem(mod.name)
        item.setData(Qt.UserRole, mod.package_id)
        item.setData(SOURCE_ROLE, mod.source)
        item.setToolTip(f"{mod.package_id}\n{mod.source_path}")
        item.setSizeHint(QSize(0, 28))
        self.addItem(item)

    def mimeData(self, items):
        """Include BOTH Qt's default format (for internal reorder) AND
        our custom format (for cross-list drag)."""
        data = super().mimeData(items) or QMimeData()
        pids = [it.data(Qt.UserRole) for it in items
                if it.data(Qt.UserRole)]
        if pids:
            data.setData("application/x-rimhululu-mod",
                         QByteArray((",".join(pids) + "|" + self._list_id).encode()))
        return data

    def dropMimeData(self, data, action, row, column, parent):
        if data.hasFormat("application/x-rimhululu-mod"):
            raw = bytes(data.data("application/x-rimhululu-mod")).decode()
            source = raw.split("|")[1] if "|" in raw else ""
            if source != self._list_id:
                return True  # Cross-list: accept, handled in dropEvent
        # Internal reorder or unknown: let Qt handle with its default format
        return super().dropMimeData(data, action, row, column, parent)

    def dropEvent(self, event):
        if event.mimeData().hasFormat("application/x-rimhululu-mod"):
            raw = bytes(event.mimeData().data(
                "application/x-rimhululu-mod")).decode()
            parts = raw.split("|")
            pids = parts[0].split(",")
            source_list = parts[1] if len(parts) > 1 else ""
            if source_list != self._list_id:
                event.acceptProposedAction()
                target_row = self.indexAt(event.position().toPoint()).row()
                if target_row < 0:
                    target_row = self.count()
                self.mods_dropped.emit(source_list, pids, target_row)
                return
        # Internal reorder: let Qt handle, then re-sync
        super().dropEvent(event)
        self.sync_mods_from_items()

    def clear(self):
        self._mods = []
        super().clear()


class EnabledList(QWidget):
    """Currently enabled mods. Internal reorder + drag-out to disable."""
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
        self.list_widget.sync_mods_from_items()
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
