"""Mod detail panel — QTabWidget: info tab + dependency tree tab."""
import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QLabel,
    QPushButton, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
)
from PySide6.QtCore import Qt, Signal


class ModDetailPanel(QWidget):
    jump_to_mod = Signal(str)  # package_id to jump to

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #242728;
                border-radius: 10px;
                background-color: #0d0d0d;
            }
            QTabBar::tab {
                background: #101111;
                color: #9c9c9d;
                padding: 6px 16px;
                border: none;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background: #0d0d0d;
                color: #ffffff;
            }
        """)

        # === Tab 1: Info ===
        self.info_tab = QWidget()
        info_layout = QVBoxLayout(self.info_tab)
        info_layout.setContentsMargins(12, 12, 12, 12)
        info_layout.setSpacing(6)

        self.info_content = QLabel("未选中 Mod")
        self.info_content.setStyleSheet(
            "font-size: 13px; color: #9c9c9d; background: transparent;")
        self.info_content.setWordWrap(True)
        self.info_content.setAlignment(Qt.AlignTop)
        info_layout.addWidget(self.info_content)
        info_layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)
        self.open_folder_btn = QPushButton("打开文件夹")
        self.open_folder_btn.clicked.connect(self._on_open_folder)
        self.open_folder_btn.setVisible(False)
        self.steam_btn = QPushButton("Steam 页面")
        self.steam_btn.clicked.connect(self._on_steam_page)
        self.steam_btn.setVisible(False)
        btn_layout.addWidget(self.open_folder_btn)
        btn_layout.addWidget(self.steam_btn)
        btn_layout.addStretch()
        info_layout.addLayout(btn_layout)

        self.tabs.addTab(self.info_tab, "详情")

        # === Tab 2: Dependency Tree ===
        self.dep_tab = QWidget()
        dep_layout = QVBoxLayout(self.dep_tab)
        dep_layout.setContentsMargins(8, 8, 8, 8)
        dep_layout.setSpacing(4)

        self.dep_tree = QTreeWidget()
        self.dep_tree.setHeaderHidden(True)
        self.dep_tree.setIndentation(16)
        self.dep_tree.setAnimated(True)
        self.dep_tree.itemDoubleClicked.connect(self._on_dep_double_clicked)
        self.dep_tree.setStyleSheet("""
            QTreeWidget {
                background-color: #0d0d0d;
                border: none;
                color: #cdcdcd;
                font-size: 13px;
            }
            QTreeWidget::item {
                padding: 3px 4px;
            }
            QTreeWidget::item:hover {
                background-color: #121212;
            }
            QTreeWidget::branch {
                background: transparent;
            }
        """)
        dep_layout.addWidget(self.dep_tree)
        self.tabs.addTab(self.dep_tab, "依赖")

        layout.addWidget(self.tabs)
        self._current_mod = None
        self._all_mods: list = []

    def set_all_mods(self, mods: list):
        """Set the full mod list (for reverse dependency lookup)."""
        self._all_mods = mods

    def show_mod(self, mod):
        self._current_mod = mod
        source_icon = {"steam": "🛠 Steam", "local": "📁 本地",
                       "gamedata": "🎮 Core/DLC"}
        src = source_icon.get(mod.source, mod.source)
        deps = ", ".join(mod.dependencies) if mod.dependencies else "(无)"
        la = ", ".join(mod.load_after) if mod.load_after else "(无)"
        lb = ", ".join(mod.load_before) if mod.load_before else "(无)"

        text = (
            f"名称: {mod.name}\n"
            f"ID: {mod.package_id}\n"
            f"作者: {mod.author or '未知'}\n"
            f"版本: {mod.mod_version or '—'}\n"
            f"来源: {src}\n"
            f"路径: {mod.source_path}\n\n"
            f"依赖: {deps}\n"
            f"Load After: {la}\n"
            f"Load Before: {lb}\n"
        )
        if mod.incompatible_with:
            text += f"\n不兼容: {', '.join(mod.incompatible_with)}"

        self.info_content.setText(text)
        self.open_folder_btn.setVisible(True)
        self.steam_btn.setVisible(bool(mod.steam_workshop_id))

        # Build dependency tree
        self._build_dep_tree(mod)

    def _build_dep_tree(self, mod):
        self.dep_tree.clear()
        lookup = {m.package_id.lower(): m for m in self._all_mods}

        def _add_item(parent, pid, name, missing=False):
            item = QTreeWidgetItem(parent)
            text = f"{name} ({pid})" if missing else f"{name}"
            item.setText(0, text)
            item.setData(0, Qt.UserRole, pid)
            item.setToolTip(0, f"{pid}\n双击跳转到该 Mod")
            if missing:
                item.setForeground(0, Qt.gray)
            return item

        def _resolve_name(pid):
            m = lookup.get(pid.lower())
            return (m.name, m) if m else (f"<{pid}>", None)

        # Direct dependencies (dependencies + load_after)
        dep_pids = list(mod.dependencies)
        for la in mod.load_after:
            if la not in dep_pids:
                dep_pids.append(la)

        deps_root = QTreeWidgetItem(self.dep_tree)
        deps_root.setText(0, f"📦 直接依赖 ({len(dep_pids)})")
        deps_root.setExpanded(True)
        for pid in dep_pids:
            name, m = _resolve_name(pid)
            _add_item(deps_root, pid, name, missing=(m is None))

        # Reverse dependencies (other mods that depend on this mod)
        reverse = []
        target_pid = mod.package_id.lower()
        for other in self._all_mods:
            if other.package_id.lower() == target_pid:
                continue
            all_refs = [d.lower() for d in other.dependencies]
            all_refs += [la.lower() for la in other.load_after]
            if target_pid in all_refs:
                reverse.append(other)

        rev_root = QTreeWidgetItem(self.dep_tree)
        rev_root.setText(0, f"🔗 被依赖 ({len(reverse)})")
        rev_root.setExpanded(len(reverse) <= 10)
        for r in reverse:
            _add_item(rev_root, r.package_id, r.name)

        # Incompatible mods
        incompat = []
        for pid in mod.incompatible_with:
            name, m = _resolve_name(pid)
            incompat.append((pid, name, m))

        if incompat:
            inc_root = QTreeWidgetItem(self.dep_tree)
            inc_root.setText(0, f"⚠️ 不兼容 ({len(incompat)})")
            inc_root.setExpanded(True)
            for pid, name, m in incompat:
                item = _add_item(inc_root, pid, name, missing=(m is None))
                item.setForeground(0, Qt.red)

    def _on_dep_double_clicked(self, item, column):
        pid = item.data(0, Qt.UserRole)
        if pid:
            self.jump_to_mod.emit(pid)

    def clear(self):
        self._current_mod = None
        self.info_content.setText("未选中 Mod")
        self.open_folder_btn.setVisible(False)
        self.steam_btn.setVisible(False)
        self.dep_tree.clear()

    def _on_open_folder(self):
        if self._current_mod and os.path.isdir(self._current_mod.source_path):
            os.startfile(self._current_mod.source_path)

    def _on_steam_page(self):
        if self._current_mod and self._current_mod.steam_workshop_id:
            webbrowser.open(
                "https://steamcommunity.com/sharedfiles/filedetails/"
                f"?id={self._current_mod.steam_workshop_id}")
