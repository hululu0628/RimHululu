"""Apple-style theme from DESIGN.md — generates Qt stylesheet."""
import re


# Extracted from DESIGN.md
COLORS = {
    "primary": "#0066cc",
    "primary_focus": "#0071e3",
    "primary_on_dark": "#2997ff",
    "ink": "#1d1d1f",
    "body": "#1d1d1f",
    "body_on_dark": "#ffffff",
    "body_muted": "#cccccc",
    "canvas": "#ffffff",
    "canvas_parchment": "#f5f5f7",
    "surface_tile_1": "#272729",
    "surface_black": "#000000",
    "hairline": "#e0e0e0",
    "divider_soft": "#f0f0f0",
    "ink_muted_48": "#7a7a7a",
    "ink_muted_80": "#333333",
}

FONT_FAMILY = ('"SF Pro Text", "Inter", "Segoe UI", '
               'system-ui, -apple-system, sans-serif')
FONT_FAMILY_DISPLAY = ('"SF Pro Display", "Inter", "Segoe UI", '
                       'system-ui, -apple-system, sans-serif')


def light_stylesheet() -> str:
    """Generate Qt stylesheet for light theme matching DESIGN.md."""
    return f"""
    /* Global */
    QMainWindow {{
        background-color: {COLORS['canvas_parchment']};
    }}
    QWidget {{
        font-family: {FONT_FAMILY};
        font-size: 14px;
        color: {COLORS['ink']};
    }}

    /* Instance sidebar */
    QListWidget {{
        background-color: {COLORS['canvas']};
        border: none;
        border-radius: 11px;
        padding: 4px;
        outline: none;
    }}
    QListWidget::item {{
        padding: 12px;
        border-radius: 8px;
        margin: 2px 4px;
    }}
    QListWidget::item:selected {{
        background-color: {COLORS['divider_soft']};
        color: {COLORS['ink']};
    }}
    QListWidget::item:hover {{
        background-color: {COLORS['divider_soft']};
    }}

    /* Sidebar label */
    QLabel {{
        color: {COLORS['ink']};
    }}

    /* Primary action buttons (pill) */
    QPushButton {{
        background-color: {COLORS['primary']};
        color: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 8px 18px;
        font-size: 14px;
        font-weight: 400;
    }}
    QPushButton:hover {{
        background-color: {COLORS['primary_focus']};
    }}
    QPushButton:pressed {{
        background-color: {COLORS['primary']};
    }}

    /* Secondary buttons */
    QPushButton#scanBtn {{
        background-color: {COLORS['canvas']};
        color: {COLORS['primary']};
        border: 1px solid {COLORS['primary']};
        border-radius: 20px;
        padding: 8px 18px;
    }}
    QPushButton#scanBtn:hover {{
        background-color: {COLORS['divider_soft']};
    }}

    /* Table */
    QTableView {{
        background-color: {COLORS['canvas']};
        border: none;
        border-radius: 0px;
        gridline-color: {COLORS['divider_soft']};
        outline: none;
    }}
    QTableView::item {{
        padding: 6px 12px;
        border-bottom: 1px solid {COLORS['divider_soft']};
    }}
    QTableView::item:selected {{
        background-color: {COLORS['divider_soft']};
        color: {COLORS['ink']};
    }}
    QHeaderView::section {{
        background-color: {COLORS['canvas_parchment']};
        color: {COLORS['ink_muted_80']};
        border: none;
        border-bottom: 1px solid {COLORS['hairline']};
        padding: 8px 12px;
        font-size: 12px;
        font-weight: 600;
    }}

    /* Status bar */
    QStatusBar {{
        background-color: {COLORS['canvas_parchment']};
        color: {COLORS['ink_muted_48']};
        border-top: 1px solid {COLORS['hairline']};
        font-size: 12px;
        padding: 2px 8px;
    }}

    /* Dialogs */
    QDialog {{
        background-color: {COLORS['canvas_parchment']};
    }}
    QLineEdit, QComboBox {{
        background-color: {COLORS['canvas']};
        border: 1px solid {COLORS['hairline']};
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 14px;
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 2px solid {COLORS['primary_focus']};
    }}
    QComboBox::drop-down {{
        border: none;
        padding-right: 8px;
    }}

    /* Menu */
    QMenu {{
        background-color: {COLORS['canvas']};
        border: 1px solid {COLORS['hairline']};
        border-radius: 8px;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 24px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: {COLORS['divider_soft']};
    }}
    """


def dark_stylesheet() -> str:
    """Generate Qt stylesheet for dark theme."""
    return f"""
    QMainWindow {{
        background-color: #1c1c1e;
    }}
    QWidget {{
        font-family: {FONT_FAMILY};
        font-size: 14px;
        color: #ffffff;
    }}
    QListWidget {{
        background-color: {COLORS['surface_tile_1']};
        border: none;
        border-radius: 11px;
        padding: 4px;
        outline: none;
    }}
    QListWidget::item {{
        padding: 12px;
        border-radius: 8px;
        margin: 2px 4px;
        color: #ffffff;
    }}
    QListWidget::item:selected {{
        background-color: #3a3a3c;
    }}
    QListWidget::item:hover {{
        background-color: #3a3a3c;
    }}
    QPushButton {{
        background-color: {COLORS['primary']};
        color: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 8px 18px;
    }}
    QPushButton:hover {{
        background-color: {COLORS['primary_focus']};
    }}
    QTableView {{
        background-color: {COLORS['surface_tile_1']};
        border: none;
        gridline-color: #333333;
        outline: none;
        color: #ffffff;
    }}
    QTableView::item:selected {{
        background-color: #3a3a3c;
    }}
    QHeaderView::section {{
        background-color: #1c1c1e;
        color: {COLORS['body_muted']};
        border: none;
        border-bottom: 1px solid #333333;
        padding: 8px 12px;
    }}
    QStatusBar {{
        background-color: #1c1c1e;
        color: {COLORS['ink_muted_48']};
        border-top: 1px solid #333333;
    }}
    QDialog {{
        background-color: #1c1c1e;
    }}
    QLineEdit, QComboBox {{
        background-color: {COLORS['surface_tile_1']};
        border: 1px solid #333333;
        border-radius: 8px;
        padding: 8px 12px;
        color: #ffffff;
    }}
    QMenu {{
        background-color: #2c2c2e;
        border: 1px solid #333333;
        border-radius: 8px;
        padding: 4px;
    }}
    QMenu::item:selected {{
        background-color: #3a3a3c;
    }}
    """
