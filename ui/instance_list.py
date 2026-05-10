"""Instance list widget - left sidebar showing all managed game instances."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QHBoxLayout, QLabel,
)
from PySide6.QtCore import Signal, Qt


class InstanceListWidget(QWidget):
    instance_selected = Signal(str)   # instance_id
    add_clicked = Signal()
    delete_clicked = Signal(str)      # instance_id

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QLabel("游戏实例")
        header.setStyleSheet("font-weight: bold; font-size: 14px; padding: 4px;")
        layout.addWidget(header)

        # Instance list
        self.list_widget = QListWidget()
        self.list_widget.currentRowChanged.connect(self._on_selection_changed)
        layout.addWidget(self.list_widget)

        # Buttons
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("添加")
        self.add_btn.clicked.connect(self.add_clicked)
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self._on_delete)
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.delete_btn)
        layout.addLayout(btn_layout)

        self._instance_ids: list[str] = []

    def set_instances(self, instances):
        """Populate the list with GameInstance objects."""
        self.list_widget.clear()
        self._instance_ids = []
        for inst in instances:
            item = QListWidgetItem()
            text = inst.name
            if inst.detected_version:
                text += f"  [{inst.detected_version}]"
            text += f"\n{inst.game_path}"
            if inst.instance_type == "steam":
                text += "  (Steam)"
            item.setText(text)
            item.setData(Qt.UserRole, inst.id)
            self.list_widget.addItem(item)
            self._instance_ids.append(inst.id)

    def _on_selection_changed(self, row: int):
        if row < 0 or row >= len(self._instance_ids):
            self.delete_btn.setEnabled(False)
            return
        self.delete_btn.setEnabled(True)
        self.instance_selected.emit(self._instance_ids[row])

    def _on_delete(self):
        row = self.list_widget.currentRow()
        if 0 <= row < len(self._instance_ids):
            current = self._instance_ids[row]
            self.delete_clicked.emit(current)
