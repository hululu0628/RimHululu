"""Main window with instance sidebar and mod content area."""
from PySide6.QtWidgets import (
    QMainWindow, QSplitter, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QLabel, QStackedWidget, QStatusBar,
)
from PySide6.QtCore import Qt

from ui.instance_list import InstanceListWidget
from ui.mod_list_view import ModListView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RimHululu")
        self.setMinimumSize(1000, 650)
        self._instances = {}
        self._current_instance_id = ""

        # Central splitter: left sidebar | right content
        splitter = QSplitter(Qt.Horizontal)

        # Left: instance list panel
        self.left_panel = QWidget()
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(4, 4, 4, 4)

        self.instance_list = InstanceListWidget()
        self.instance_list.instance_selected.connect(self._on_instance_selected)
        self.instance_list.add_clicked.connect(self._on_add_instance)
        self.instance_list.delete_clicked.connect(self._on_delete_instance)
        left_layout.addWidget(self.instance_list)

        # Right: content area
        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(4, 4, 4, 4)

        # Placeholder when no instance selected
        self.placeholder = QLabel("选择一个实例或创建新实例")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet("color: #888; font-size: 16px;")

        self.mod_list_view = ModListView()
        self.mod_list_view.setVisible(False)

        right_layout.addWidget(self.placeholder)
        right_layout.addWidget(self.mod_list_view)

        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([250, 750])
        self.setCentralWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

        self._refresh_instances()

    def _refresh_instances(self):
        from src.services.instance_service import get_all_instances
        instances = get_all_instances()
        self._instances = {inst.id: inst for inst in instances}
        self.instance_list.set_instances(instances)
        if self._current_instance_id and self._current_instance_id not in self._instances:
            self._current_instance_id = ""
            self._show_placeholder()

    def _on_instance_selected(self, instance_id: str):
        self._current_instance_id = instance_id
        inst = self._instances.get(instance_id)
        if not inst:
            return
        self.placeholder.setVisible(False)
        self.mod_list_view.setVisible(True)
        self.mod_list_view.load_instance(inst)
        self.status_bar.showMessage(f"当前实例: {inst.name} [{inst.detected_version}]")

    def _on_add_instance(self):
        from ui.instance_edit_dialog import InstanceEditDialog
        dialog = InstanceEditDialog(self)
        if dialog.exec():
            self._refresh_instances()
            self.status_bar.showMessage("实例已创建")

    def _on_delete_instance(self, instance_id: str):
        from PySide6.QtWidgets import QMessageBox
        inst = self._instances.get(instance_id)
        if not inst:
            return
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除实例 \"{inst.name}\" 吗？\n此操作不可撤销。",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            from src.services.instance_service import delete_instance
            delete_instance(instance_id)
            self._refresh_instances()
            self.status_bar.showMessage("实例已删除")

    def _show_placeholder(self):
        self.placeholder.setVisible(True)
        self.mod_list_view.setVisible(False)
