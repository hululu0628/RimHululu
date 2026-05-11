"""Dialog for creating or editing a game instance."""
import os

from PySide6.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QComboBox,
    QPushButton, QVBoxLayout, QHBoxLayout, QFileDialog, QLabel,
    QMessageBox,
)
from PySide6.QtCore import Qt

from src.services.instance_service import create_instance, update_instance
from src.services.steam_service import get_steam_rimworld_path, get_workshop_path
from src.models.instance import GameInstance


class InstanceEditDialog(QDialog):
    def __init__(self, parent=None, instance: GameInstance = None):
        super().__init__(parent)
        self._instance = instance
        self._editing = instance is not None
        self.setWindowTitle("编辑实例" if self._editing else "添加实例")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)

        # Form
        form = QFormLayout()

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如: RimWorld 1.5")
        form.addRow("名称:", self.name_edit)

        # Path row with browse button
        path_row = QHBoxLayout()
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("选择 RimWorld 安装目录...")
        self.browse_btn = QPushButton("浏览...")
        self.browse_btn.clicked.connect(self._browse_path)
        path_row.addWidget(self.path_edit)
        path_row.addWidget(self.browse_btn)
        form.addRow("游戏路径:", path_row)

        # Instance type
        self.type_combo = QComboBox()
        self.type_combo.addItems(["local", "steam"])
        self.type_combo.currentTextChanged.connect(self._on_type_changed)
        form.addRow("类型:", self.type_combo)

        # Save data path (Local only — hidden for Steam)
        save_row = QHBoxLayout()
        self.save_path_edit = QLineEdit()
        self.save_path_edit.setPlaceholderText("留空自动生成隔离目录，或输入自定义路径...")
        self.save_browse_btn = QPushButton("浏览...")
        self.save_browse_btn.clicked.connect(self._browse_save_path)
        save_row.addWidget(self.save_path_edit)
        save_row.addWidget(self.save_browse_btn)
        self.save_path_label = QLabel("存档路径:")
        self.save_path_widgets = [self.save_path_label, self.save_path_edit, self.save_browse_btn]
        form.addRow(self.save_path_label, save_row)

        layout.addLayout(form)

        # Auto-detect hint
        self.hint_label = QLabel("")
        self.hint_label.setStyleSheet("color: #9c9c9d; font-size: 12px; background: transparent;")
        layout.addWidget(self.hint_label)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        self.ok_btn = QPushButton("确定")
        self.ok_btn.clicked.connect(self._on_ok)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.ok_btn)
        layout.addLayout(btn_row)

        # Populate if editing
        if self._editing:
            self.name_edit.setText(instance.name)
            self.path_edit.setText(instance.game_path)
            self.type_combo.setCurrentText(instance.instance_type)
            self.save_path_edit.setText(instance.save_data_path)

        self._auto_detect_steam()

    def _browse_path(self):
        path = QFileDialog.getExistingDirectory(self, "选择 RimWorld 安装目录")
        if path:
            self.path_edit.setText(path)
            self._detect_version(path)

    def _browse_save_path(self):
        path = QFileDialog.getExistingDirectory(self, "选择存档数据目录")
        if path:
            self.save_path_edit.setText(path)

    def _detect_version(self, path: str):
        from src.services.instance_service import detect_game_version
        version = detect_game_version(path)
        if version:
            self.hint_label.setText(f"检测到版本: {version}")

    def _auto_detect_steam(self):
        """Pre-fill fields if Steam RimWorld is found."""
        steam_path = get_steam_rimworld_path()
        if steam_path:
            self.hint_label.setText(f"发现 Steam 版 RimWorld: {steam_path}")
        workshop = get_workshop_path()
        if workshop:
            self.hint_label.setText(
                self.hint_label.text() + f"\n创意工坊 Mod: {workshop}"
            )

    def _on_type_changed(self, text: str):
        is_steam = (text == "steam")
        for w in self.save_path_widgets:
            w.setVisible(not is_steam)
        if is_steam:
            self.save_path_edit.clear()
            steam_path = get_steam_rimworld_path()
            if steam_path and not self.path_edit.text():
                self.path_edit.setText(steam_path)
                self._detect_version(steam_path)

    def _on_ok(self):
        name = self.name_edit.text().strip()
        path = self.path_edit.text().strip()
        if not name or not path:
            QMessageBox.warning(self, "输入不完整", "名称和游戏路径为必填项。")
            return
        if not os.path.isdir(path):
            QMessageBox.warning(self, "路径无效", f"目录不存在:\n{path}")
            return

        inst_type = self.type_combo.currentText()
        if inst_type == "steam":
            save_path = ""
        else:
            save_path = self.save_path_edit.text().strip()

        if self._editing:
            self._instance.name = name
            self._instance.game_path = path
            self._instance.instance_type = inst_type
            self._instance.save_data_path = save_path
            update_instance(self._instance)
        else:
            create_instance(
                name=name,
                game_path=path,
                instance_type=inst_type,
                save_data_path=save_path,
            )
        self.accept()
