"""Main window — left panel (instance + detail) + right dual mod lists."""
import os

from PySide6.QtWidgets import (
    QMainWindow, QSplitter, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStatusBar, QFileDialog, QMessageBox,
    QListWidgetItem,
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor

from ui.instance_panel import InstancePanel
from ui.mod_lists import EnabledList, DisabledList
from ui.mod_detail_panel import ModDetailPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RimHululu")
        self.setMinimumSize(1100, 700)
        self._instances = {}
        self._current_instance_id = ""
        self._all_mods: list = []

        # ---- Central layout: left panel | right dual lists ----
        splitter = QSplitter(Qt.Horizontal)

        # LEFT PANEL: instance selector + mod detail
        self.left_panel = QWidget()
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(8, 8, 4, 8)
        left_layout.setSpacing(8)

        self.instance_panel = InstancePanel()
        self.instance_panel.instance_changed.connect(self._on_instance_changed)
        self.instance_panel.add_clicked.connect(self._on_add_instance)
        self.instance_panel.delete_clicked.connect(self._on_delete_instance)
        self.instance_panel.launch_clicked.connect(self._on_launch)
        self.instance_panel.save_clicked.connect(self._on_save)
        self.instance_panel.import_clicked.connect(self._on_import_mods)
        self.instance_panel.export_clicked.connect(self._on_export_mods)
        left_layout.addWidget(self.instance_panel)

        self.detail_panel = ModDetailPanel()
        self.detail_panel.jump_to_mod.connect(self._on_jump_to_mod)
        left_layout.addWidget(self.detail_panel, 1)

        # RIGHT PANEL: enabled + disabled mod lists (resizable splitter)
        self.right_splitter = QSplitter(Qt.Horizontal)

        self.enabled_list = EnabledList()
        self.enabled_list.list_widget.mods_dropped.connect(
            lambda src, pids, row: self._handle_drop("enabled", src, pids, row))
        self.enabled_list.mod_selected.connect(self._on_mod_selected)
        self.right_splitter.addWidget(self.enabled_list)

        self.disabled_list = DisabledList()
        self.disabled_list.list_widget.mods_dropped.connect(
            lambda src, pids, row: self._handle_drop("disabled", src, pids, row))
        self.disabled_list.mod_selected.connect(self._on_mod_selected)
        self.right_splitter.addWidget(self.disabled_list)

        self.right_splitter.setStretchFactor(0, 1)
        self.right_splitter.setStretchFactor(1, 1)

        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_splitter)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setSizes([280, 820])
        self.setCentralWidget(splitter)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

        self._refresh_instances()

    # === Instance lifecycle ===

    def _refresh_instances(self):
        from src.services.instance_service import get_all_instances
        instances = get_all_instances()
        self._instances = {inst.id: inst for inst in instances}
        self.instance_panel.set_instances(instances)
        if self._current_instance_id and self._current_instance_id not in self._instances:
            self._current_instance_id = ""
            self._clear_mods()

    def _on_instance_changed(self, instance_id: str):
        if instance_id == self._current_instance_id:
            return
        self._current_instance_id = instance_id
        inst = self._instances.get(instance_id)
        if not inst:
            return
        self.status_bar.showMessage(f"当前实例: {inst.name} [{inst.detected_version}]")
        self._load_mods(inst)

    def _on_add_instance(self):
        from ui.instance_edit_dialog import InstanceEditDialog
        dialog = InstanceEditDialog(self)
        if dialog.exec():
            self._refresh_instances()

    def _on_delete_instance(self):
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return
        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除实例 \"{inst.name}\" 吗？",
            QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        from src.services.instance_service import delete_instance
        delete_instance(inst.id)
        self._current_instance_id = ""
        self._refresh_instances()
        self._clear_mods()

    # === Mod loading ===

    def _load_mods(self, inst):
        from ui.mod_list_view import ScanWorker
        self.enabled_list.set_loading()
        self.disabled_list.set_loading()
        self._all_mods = []

        self._worker = ScanWorker(inst)
        self._worker.finished_scan.connect(self._on_scan_done)
        self._worker.start()

    def _on_scan_done(self, mods):
        from src.services.config_service import read_mods_config
        self._all_mods = mods

        existing = read_mods_config(
            self._instances[self._current_instance_id])
        if existing and existing.active_mods:
            enabled_set = {p.lower() for p in existing.active_mods}
            order_map = {p.lower(): i for i, p in enumerate(existing.active_mods)}
            mods.sort(key=lambda m: order_map.get(m.package_id.lower(), 9999))
        else:
            enabled_set = {m.package_id for m in mods if m.source == "gamedata"}

        enabled = [m for m in mods if m.package_id.lower() in enabled_set]
        disabled = [m for m in mods if m.package_id.lower() not in enabled_set]

        self.enabled_list.set_mods(enabled)
        self.disabled_list.set_mods(disabled)
        self.detail_panel.set_all_mods(mods)
        self.detail_panel.clear()

        gd = sum(1 for m in mods if m.source == "gamedata")
        stm = sum(1 for m in mods if m.source == "steam")
        self.status_bar.showMessage(
            f"共 {len(mods)} 个 Mod | Core/DLC: {gd} | Steam: {stm} | "
            f"已启用: {len(enabled)}"
        )

    def _on_enabled_changed(self):
        self.status_bar.showMessage("Mod 列表已修改 — 点击保存以写入配置")

    def _handle_drop(self, target: str, source: str, pids: list, row: int):
        """Move mods between enabled/disabled lists, inserting at drop position."""
        if target == source:
            return
        if target == "enabled":
            src_list = self.disabled_list.list_widget
            dst_list = self.enabled_list.list_widget
        else:
            src_list = self.enabled_list.list_widget
            dst_list = self.disabled_list.list_widget

        moved = []
        for pid in pids:
            mod = src_list.remove_mod_by_pid(pid)
            if mod:
                moved.append(mod)

        for i, mod in enumerate(moved):
            dst_list._mods.insert(min(row + i, len(dst_list._mods)), mod)
            item = QListWidgetItem(mod.name)
            item.setData(Qt.UserRole, mod.package_id)
            item.setSizeHint(QSize(0, 28))
            if mod.is_dlc:
                item.setForeground(QColor("#ffc533"))
            elif mod.source == "gamedata":
                item.setForeground(QColor("#6a6b6c"))
            dst_list.insertItem(min(row + i, dst_list.count()), item)

        self.enabled_list.header.setText(
            f"已启用 ({len(self.enabled_list.get_mods())})")
        self.disabled_list.header.setText(
            f"未启用 ({len(self.disabled_list.get_mods())})")
        self.status_bar.showMessage(
            f"{'启用' if target == 'enabled' else '禁用'}了 {len(moved)} 个 Mod — 点击保存以写入配置"
        )

    def _on_mod_selected(self, mod):
        self.detail_panel.show_mod(mod)

    def _on_jump_to_mod(self, package_id: str):
        """Select and scroll to a mod in either list by package_id."""
        pid_lower = package_id.lower()

        # Search enabled list
        for i in range(self.enabled_list.list_widget.count()):
            item = self.enabled_list.list_widget.item(i)
            if item.data(Qt.UserRole).lower() == pid_lower:
                self.enabled_list.list_widget.setCurrentItem(item)
                self.enabled_list.list_widget.scrollToItem(item)
                return

        # Search disabled list
        for i in range(self.disabled_list.list_widget.count()):
            item = self.disabled_list.list_widget.item(i)
            if item.data(Qt.UserRole).lower() == pid_lower:
                self.disabled_list.list_widget.setCurrentItem(item)
                self.disabled_list.list_widget.scrollToItem(item)
                return

    def _clear_mods(self):
        self.enabled_list.clear()
        self.disabled_list.clear()
        self.detail_panel.clear()

    # === Save / Launch ===

    def _on_save(self):
        if not self._current_instance_id:
            return
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return
        self._save_config(inst)

    def _on_launch(self):
        if not self._current_instance_id:
            return
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return
        self._save_config(inst)

        from src.services.config_service import ensure_save_data_dirs
        ensure_save_data_dirs(inst)

        from src.services.launch_service import launch_game
        try:
            launch_game(inst)
            self.status_bar.showMessage(f"已启动: {inst.name}")
        except FileNotFoundError as e:
            QMessageBox.critical(self, "启动失败", str(e))

    def _save_config(self, inst):
        from src.services.config_service import write_mods_config
        active = [m.package_id for m in self.enabled_list.get_mods()]
        write_mods_config(inst, active)
        self.status_bar.showMessage(
            f"已保存 — {len(active)} 个 Mod 写入 ModsConfig.xml"
        )

    # === Import / Export ===

    def _on_export_mods(self):
        inst = self._instances.get(self._current_instance_id)
        if not inst:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出 Mod 列表", f"{inst.name}_ModsConfig.xml", "XML (*.xml)")
        if not path:
            return
        import xml.etree.ElementTree as ET
        root = ET.Element("ModsConfigData")
        ver = ET.SubElement(root, "version")
        ver.text = inst.detected_version
        am = ET.SubElement(root, "activeMods")
        for m in self.enabled_list.get_mods():
            li = ET.SubElement(am, "li")
            li.text = m.package_id.lower()
        ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
        self.status_bar.showMessage(f"已导出到 {path}")

    def _on_import_mods(self):
        if not self._current_instance_id:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "导入 Mod 列表", "", "XML (*.xml)")
        if not path:
            return
        import xml.etree.ElementTree as ET
        try:
            tree = ET.parse(path)
            active = [li.text.strip().lower() for li in
                      tree.getroot().findall(".//activeMods/li") if li.text]
        except Exception as e:
            QMessageBox.warning(self, "导入失败", str(e))
            return
        if not active:
            QMessageBox.warning(self, "导入失败", "文件中没有 activeMods 列表。")
            return

        lookup = {m.package_id.lower(): m for m in self._all_mods}
        order_map = {p: i for i, p in enumerate(active)}
        enabled, disabled, skipped = [], [], []
        for m in self._all_mods:
            if m.package_id.lower() in order_map:
                enabled.append(m)
            else:
                disabled.append(m)
        enabled.sort(key=lambda m: order_map[m.package_id.lower()])
        for pid in active:
            if pid not in lookup:
                skipped.append(pid)

        self.enabled_list.set_mods(enabled)
        self.disabled_list.set_mods(disabled)
        msg = f"已导入 {len(enabled)} 个 Mod"
        if skipped:
            msg += f"，{len(skipped)} 个未找到"
        self.status_bar.showMessage(msg)
