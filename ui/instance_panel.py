"""Instance panel — collapsible selector + CRUD/launch/import/export buttons."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QComboBox, QLabel,
    QPushButton, QHBoxLayout, QFrame,
)
from PySide6.QtCore import Signal


class InstancePanel(QWidget):
    instance_changed = Signal(str)   # instance_id
    add_clicked = Signal()
    delete_clicked = Signal()
    launch_clicked = Signal()
    save_clicked = Signal()
    import_clicked = Signal()
    export_clicked = Signal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Instance selector
        self.combo = QComboBox()
        self.combo.currentIndexChanged.connect(self._on_select)
        layout.addWidget(self.combo)

        # Current instance info
        self.info_label = QLabel("未选择实例")
        self.info_label.setStyleSheet(
            "color: #9c9c9d; font-size: 12px; padding: 4px 0; background: transparent;")
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #242728; max-height: 1px;")
        layout.addWidget(line)

        # Buttons
        btn_grid = QVBoxLayout()
        btn_grid.setSpacing(4)

        row1 = QHBoxLayout()
        self.add_btn = QPushButton("+ 添加")
        self.add_btn.clicked.connect(self.add_clicked)
        self.del_btn = QPushButton("− 删除")
        self.del_btn.clicked.connect(self.delete_clicked)
        row1.addWidget(self.add_btn)
        row1.addWidget(self.del_btn)
        btn_grid.addLayout(row1)

        row2 = QHBoxLayout()
        self.import_btn = QPushButton("导入")
        self.import_btn.setObjectName("outlineBtn")
        self.import_btn.clicked.connect(self.import_clicked)
        self.export_btn = QPushButton("导出")
        self.export_btn.setObjectName("outlineBtn")
        self.export_btn.clicked.connect(self.export_clicked)
        row2.addWidget(self.import_btn)
        row2.addWidget(self.export_btn)
        btn_grid.addLayout(row2)

        self.save_btn = QPushButton("💾 保存")
        self.save_btn.setObjectName("primaryBtn")
        self.save_btn.clicked.connect(self.save_clicked)
        btn_grid.addWidget(self.save_btn)

        self.launch_btn = QPushButton("▶ 启动游戏")
        self.launch_btn.setObjectName("primaryBtn")
        self.launch_btn.clicked.connect(self.launch_clicked)
        btn_grid.addWidget(self.launch_btn)

        layout.addLayout(btn_grid)
        self._instances = []

    def set_instances(self, instances):
        self._instances = instances
        current = self.combo.currentData()
        self.combo.blockSignals(True)
        self.combo.clear()
        for inst in instances:
            label = f"{inst.name} [{inst.detected_version or '?'}]"
            self.combo.addItem(label, inst.id)
        self.combo.blockSignals(False)
        # Restore selection
        if current:
            idx = self.combo.findData(current)
            if idx >= 0:
                self.combo.setCurrentIndex(idx)
                return
        if instances:
            self.combo.setCurrentIndex(0)

    def _on_select(self, idx):
        if idx < 0 or idx >= len(self._instances):
            return
        inst = self._instances[idx]
        type_icon = "Steam" if inst.instance_type == "steam" else "Local"
        path = inst.game_path
        if len(path) > 50:
            path = path[:47] + "..."
        self.info_label.setText(
            f"{type_icon} · {inst.detected_version or '未知版本'}\n"
            f"{path}"
        )
        self.instance_changed.emit(inst.id)
