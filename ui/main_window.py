"""Main window with instance sidebar and mod content area."""
from PySide6.QtWidgets import (
    QMainWindow, QSplitter, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QLabel, QStackedWidget, QStatusBar,
    QFileDialog, QMessageBox,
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
        self.placeholder.setStyleSheet("color: #9c9c9d; font-size: 16px; background: transparent;")

        # Toolbar actions for mod view
        self.toolbar = QHBoxLayout()
        self.import_btn = QPushButton("导入")
        self.import_btn.setObjectName("outlineBtn")
        self.import_btn.clicked.connect(self._on_import_mods)
        self.import_btn.setVisible(False)
        self.export_btn = QPushButton("导出")
        self.export_btn.setObjectName("outlineBtn")
        self.export_btn.clicked.connect(self._on_export_mods)
        self.export_btn.setVisible(False)
        self.save_btn = QPushButton("保存 Mod 列表")
        self.save_btn.setObjectName("primaryBtn")
        self.save_btn.clicked.connect(self._on_save_mods)
        self.save_btn.setVisible(False)
        self.launch_btn = QPushButton("启动游戏")
        self.launch_btn.setObjectName("primaryBtn")
        self.launch_btn.clicked.connect(self._on_launch)
        self.launch_btn.setVisible(False)
        self.toolbar.addWidget(self.import_btn)
        self.toolbar.addWidget(self.export_btn)
        self.toolbar.addStretch()
        self.toolbar.addWidget(self.save_btn)
        self.toolbar.addWidget(self.launch_btn)

        self.mod_list_view = ModListView()
        self.mod_list_view.setVisible(False)

        right_layout.addLayout(self.toolbar)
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
        self.import_btn.setVisible(True)
        self.export_btn.setVisible(True)
        self.save_btn.setVisible(True)
        self.launch_btn.setVisible(True)
        self.mod_list_view.load_instance(inst)
        self.status_bar.showMessage(f"当前实例: {inst.name} [{inst.detected_version}]")

    def _on_save_mods(self):
        if not self._current_instance_id:
            return
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return
        from src.services.config_service import write_mods_config
        active = self.mod_list_view.get_active_order()
        write_mods_config(inst, active)
        self.status_bar.showMessage(f"Mod 列表已保存 ({len(active)} 个已启用)")

    def _on_launch(self):
        if not self._current_instance_id:
            return
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return

        # Save first
        from src.services.config_service import write_mods_config, ensure_save_data_dirs
        active = self.mod_list_view.get_active_order()
        write_mods_config(inst, active)
        ensure_save_data_dirs(inst)

        from src.services.launch_service import launch_game
        try:
            launch_game(inst)
            self.status_bar.showMessage(f"已启动: {inst.name}")
        except FileNotFoundError as e:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "启动失败", str(e))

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
        self.import_btn.setVisible(False)
        self.export_btn.setVisible(False)
        self.save_btn.setVisible(False)
        self.launch_btn.setVisible(False)

    def _on_export_mods(self):
        if not self._current_instance_id:
            return
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return

        path, _ = QFileDialog.getSaveFileName(
            self, "导出 Mod 列表", f"{inst.name}_ModsConfig.xml",
            "XML 文件 (*.xml)")
        if not path:
            return

        import xml.etree.ElementTree as ET
        active = self.mod_list_view.get_active_order()
        root = ET.Element("ModsConfigData")
        ver = ET.SubElement(root, "version")
        ver.text = inst.detected_version
        am = ET.SubElement(root, "activeMods")
        for pid in active:
            li = ET.SubElement(am, "li")
            li.text = pid.lower()
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=True)
        self.status_bar.showMessage(f"已导出到 {path}")

    def _on_import_mods(self):
        if not self._current_instance_id:
            return

        path, _ = QFileDialog.getOpenFileName(
            self, "导入 Mod 列表", "", "XML 文件 (*.xml)")
        if not path:
            return

        import xml.etree.ElementTree as ET
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            active = [li.text.strip() for li in root.findall(
                ".//activeMods/li") if li.text]
        except Exception as e:
            QMessageBox.warning(self, "导入失败", f"无法读取文件:\n{e}")
            return

        if not active:
            QMessageBox.warning(self, "导入失败", "文件中没有 activeMods 列表。")
            return

        all_mods = self.mod_list_view.all_mods()
        lookup = {m.package_id.lower(): m for m in all_mods}

        enabled = set()
        order = []
        skipped = []
        for pid in active:
            pid_lower = pid.lower()
            if pid_lower in lookup:
                enabled.add(pid_lower)
                order.append(pid_lower)
            else:
                skipped.append(pid)

        order_map = {p: i for i, p in enumerate(order)}
        all_mods.sort(key=lambda m: order_map.get(
            m.package_id.lower(), 9999))
        self.mod_list_view._model.set_data(all_mods, enabled)

        msg = f"已导入 {len(enabled)} 个 Mod"
        if skipped:
            msg += f"，{len(skipped)} 个未找到"
        self.status_bar.showMessage(msg)
