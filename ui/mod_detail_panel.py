"""Mod detail panel — QTabWidget with info + dependency placeholder."""
import os
import webbrowser

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QLabel,
    QPushButton, QScrollArea, QFrame, QHBoxLayout,
)
from PySide6.QtCore import Qt


class ModDetailPanel(QWidget):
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

        # Tab 1: Info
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

        # Action buttons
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

        # Tab 2: Dependencies (placeholder)
        self.dep_tab = QWidget()
        dep_layout = QVBoxLayout(self.dep_tab)
        dep_layout.setContentsMargins(12, 12, 12, 12)
        dep_label = QLabel("依赖关系图\n\n后续版本将在此展示\nMod 之间的依赖与被依赖关系")
        dep_label.setAlignment(Qt.AlignCenter)
        dep_label.setStyleSheet("color: #6a6b6c; font-size: 13px; background: transparent;")
        dep_layout.addWidget(dep_label)
        self.tabs.addTab(self.dep_tab, "依赖")

        layout.addWidget(self.tabs)
        self._current_mod = None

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

    def clear(self):
        self._current_mod = None
        self.info_content.setText("未选中 Mod")
        self.open_folder_btn.setVisible(False)
        self.steam_btn.setVisible(False)

    def _on_open_folder(self):
        if self._current_mod and os.path.isdir(self._current_mod.source_path):
            os.startfile(self._current_mod.source_path)

    def _on_steam_page(self):
        if self._current_mod and self._current_mod.steam_workshop_id:
            webbrowser.open(
                "https://steamcommunity.com/sharedfiles/filedetails/"
                f"?id={self._current_mod.steam_workshop_id}")
