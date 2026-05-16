"""Mod detail panel — QTabWidget: info tab + dependency tree tab."""
import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QLabel,
    QPushButton, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QFormLayout, QFrame, QScrollArea,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap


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
                border-radius: 12px;
                background-color: #111111;
            }
            QTabBar::tab {
                background: #151515;
                color: #9c9c9d;
                padding: 8px 20px;
                border: none;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                background: #111111;
                color: #ffffff;
            }
        """)

        # === Tab 1: Info (scrollable) ===
        self.info_tab = QWidget()
        tab_layout = QVBoxLayout(self.info_tab)
        tab_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(
            "QScrollArea { border: none; background: transparent; }")

        info_content = QWidget()
        info_layout = QVBoxLayout(info_content)
        info_layout.setContentsMargins(12, 12, 12, 12)
        info_layout.setSpacing(8)

        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumHeight(120)
        self.preview_label.setMaximumHeight(200)
        self.preview_label.setScaledContents(False)
        self.preview_label.setStyleSheet(
            "background-color: #0d0d0d; border: 1px solid #242728; "
            "border-radius: 8px;")
        self.preview_label.setVisible(False)
        info_layout.addWidget(self.preview_label)

        self.form_layout = QFormLayout()
        self.form_layout.setSpacing(10)
        self.form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignTop)

        self.lbl_name = QLabel("—")
        self.lbl_pid = QLabel("—")
        self.lbl_author = QLabel("—")
        self.lbl_version = QLabel("—")
        self.lbl_source = QLabel("—")
        self.lbl_path = QLabel("—")
        self.lbl_path.setWordWrap(True)

        ls = "font-size: 15px; color: #cdcdcd; background: transparent;"
        self.lbl_name.setStyleSheet(ls)
        self.lbl_pid.setStyleSheet("font-size: 13px; color: #9c9c9d; background: transparent;")
        self.lbl_author.setStyleSheet(ls)
        self.lbl_version.setStyleSheet(ls)
        self.lbl_source.setStyleSheet(ls)
        self.lbl_path.setStyleSheet("font-size: 13px; background: transparent;")

        self.form_layout.addRow("名称", self.lbl_name)
        self.form_layout.addRow("ID", self.lbl_pid)
        self.form_layout.addRow("作者", self.lbl_author)
        self.form_layout.addRow("版本", self.lbl_version)
        self.form_layout.addRow("来源", self.lbl_source)
        self.form_layout.addRow("路径", self.lbl_path)

        info_layout.addLayout(self.form_layout)

        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet(
            "font-size: 13px; color: #9c9c9d; background: transparent; "
            "padding: 4px 0;")
        self.desc_label.setVisible(False)
        info_layout.addWidget(self.desc_label)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #242728; max-height: 1px;")
        info_layout.addWidget(sep)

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
        info_layout.addStretch()

        scroll.setWidget(info_content)
        tab_layout.addWidget(scroll)

        self.tabs.addTab(self.info_tab, "详情")

        # === Tab 2: Dependency Tree ===
        self.dep_tab = QWidget()
        dep_layout = QVBoxLayout(self.dep_tab)
        dep_layout.setContentsMargins(8, 8, 8, 8)
        dep_layout.setSpacing(4)

        dep_header = QHBoxLayout()
        dep_header.setContentsMargins(0, 0, 0, 4)
        dep_label = QLabel("依赖关系")
        dep_label.setStyleSheet("font-size: 12px; color: #9c9c9d; background: transparent;")
        dep_header.addWidget(dep_label)
        dep_header.addStretch()
        self.expand_btn = QPushButton("展开")
        self.expand_btn.setFixedWidth(80)
        self.expand_btn.clicked.connect(self._on_toggle_expand)
        dep_header.addWidget(self.expand_btn)
        dep_layout.addLayout(dep_header)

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

        self.lbl_name.setText(mod.name)
        self.lbl_pid.setText(mod.package_id)
        self.lbl_author.setText(mod.author or "未知")
        self.lbl_version.setText(mod.mod_version or "—")
        self.lbl_source.setText(source_icon.get(mod.source, mod.source))
        self.lbl_path.setText(mod.source_path)

        self.open_folder_btn.setVisible(True)
        self.steam_btn.setVisible(bool(mod.steam_workshop_id))

        # Preview image
        preview_path = os.path.join(mod.source_path, "About", "Preview.png")
        if os.path.isfile(preview_path):
            pixmap = QPixmap(preview_path)
            if not pixmap.isNull():
                scaled = pixmap.scaledToWidth(360, Qt.SmoothTransformation)
                self.preview_label.setPixmap(scaled)
                self.preview_label.setVisible(True)
            else:
                self.preview_label.setVisible(False)
        else:
            self.preview_label.setVisible(False)

        # Description
        if mod.description:
            self.desc_label.setText(mod.description)
            self.desc_label.setVisible(True)
        else:
            self.desc_label.setVisible(False)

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

    def _on_toggle_expand(self):
        all_expanded = all(
            self.dep_tree.topLevelItem(i).isExpanded()
            for i in range(self.dep_tree.topLevelItemCount())
        )
        for i in range(self.dep_tree.topLevelItemCount()):
            self.dep_tree.topLevelItem(i).setExpanded(not all_expanded)
        self.expand_btn.setText("折叠" if not all_expanded else "展开")

    def clear(self):
        self._current_mod = None
        self.lbl_name.setText("—")
        self.lbl_pid.setText("—")
        self.lbl_author.setText("—")
        self.lbl_version.setText("—")
        self.lbl_source.setText("—")
        self.lbl_path.setText("—")
        self.open_folder_btn.setVisible(False)
        self.steam_btn.setVisible(False)
        self.preview_label.setVisible(False)
        self.desc_label.setVisible(False)
        self.dep_tree.clear()

    def _on_open_folder(self):
        if self._current_mod and os.path.isdir(self._current_mod.source_path):
            os.startfile(self._current_mod.source_path)

    def _on_steam_page(self):
        if self._current_mod and self._current_mod.steam_workshop_id:
            webbrowser.open(
                "https://steamcommunity.com/sharedfiles/filedetails/"
                f"?id={self._current_mod.steam_workshop_id}")
