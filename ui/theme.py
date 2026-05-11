"""Raycast dark-canvas theme from DESIGN.md — generates Qt stylesheet.

Single dark mode. Elevation via surface-color ladder, no drop shadows.
White primary CTA pill. Inter font. Hairline 1px borders on all cards.
"""

# DESIGN.md Raycast colors
C = {
    "canvas": "#07080a",
    "surface": "#111111",
    "surface_elevated": "#151515",
    "surface_card": "#1a1a1a",
    "hairline": "#242728",
    "hairline_soft": "rgba(255,255,255,0.08)",
    "hairline_strong": "rgba(255,255,255,0.16)",
    "primary": "#ffffff",
    "primary_pressed": "#e8e8e8",
    "on_primary": "#000000",
    "ink": "#f4f4f6",
    "body": "#cdcdcd",
    "mute": "#9c9c9d",
    "ash": "#6a6b6c",
    "stone": "#434345",
    "on_dark": "#ffffff",
    "on_dark_mute": "rgba(255,255,255,0.72)",
    "accent_blue": "#57c1ff",
    "accent_red": "#ff6161",
    "accent_green": "#59d499",
}

FONT = '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif'


def raycast_stylesheet() -> str:
    """Raycast dark-theme Qt stylesheet."""
    return f"""
    QMainWindow {{
        background-color: {C['canvas']};
    }}
    QWidget {{
        background-color: {C['canvas']};
        font-family: {FONT};
        font-size: 18px;
        color: {C['body']};
    }}

    /* ---- SIDEBAR CARD ---- */
    QListWidget {{
        background-color: {C['surface']};
        border: 1px solid {C['hairline']};
        border-radius: 12px;
        padding: 8px;
        outline: none;
        font-size: 15px;
        color: {C['body']};
    }}
    QListWidget::item {{
        padding: 14px 12px;
        border-radius: 8px;
        margin: 2px 0;
    }}
    QListWidget::item:selected {{
        background-color: {C['surface_elevated']};
        color: {C['on_dark']};
    }}
    QListWidget::item:hover:!selected {{
        background-color: {C['surface_card']};
    }}

    /* ---- TABLE CARD ---- */
    QTableView {{
        background-color: {C['surface']};
        border: 1px solid {C['hairline']};
        border-radius: 12px;
        gridline-color: {C['hairline']};
        outline: none;
        font-size: 15px;
        color: {C['body']};
    }}
    QTableView::item {{
        padding: 6px 12px;
        border-bottom: 1px solid {C['hairline']};
    }}
    QTableView::item:selected {{
        background-color: {C['surface_elevated']};
        color: {C['on_dark']};
    }}
    QHeaderView::section {{
        background-color: {C['canvas']};
        color: {C['mute']};
        border: none;
        border-bottom: 1px solid {C['hairline_strong']};
        padding: 10px 12px;
        font-size: 13px;
        font-weight: 500;
    }}

    /* ---- BUTTONS ---- */

    /* Default: tertiary surface button */
    QPushButton {{
        background-color: {C['surface_elevated']};
        color: {C['on_dark']};
        border: 1px solid {C['hairline']};
        border-radius: 10px;
        padding: 10px 18px;
        font-size: 15px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: {C['surface_card']};
    }}
    QPushButton:pressed {{
        background-color: {C['surface_elevated']};
    }}
    QPushButton:disabled {{
        color: {C['ash']};
    }}

    /* Primary: white pill */
    QPushButton#primaryBtn {{
        background-color: {C['primary']};
        color: {C['on_primary']};
        border: none;
        border-radius: 10px;
        padding: 10px 18px;
        font-size: 15px;
        font-weight: 500;
    }}
    QPushButton#primaryBtn:hover {{
        background-color: {C['primary_pressed']};
    }}

    /* Secondary: transparent outline */
    QPushButton#outlineBtn {{
        background-color: transparent;
        color: {C['on_dark']};
        border: 1px solid {C['hairline_strong']};
        border-radius: 10px;
        padding: 8px 16px;
        font-size: 15px;
        font-weight: 500;
    }}
    QPushButton#outlineBtn:hover {{
        background-color: {C['hairline_soft']};
    }}

    /* ---- LABELS ---- */
    QLabel {{
        background-color: transparent;
        color: {C['body']};
    }}

    /* ---- STATUS BAR ---- */
    QStatusBar {{
        background-color: {C['canvas']};
        color: {C['ash']};
        border-top: 1px solid {C['hairline']};
        font-size: 13px;
        padding: 6px 14px;
    }}

    /* ---- DIALOG ---- */
    QDialog {{
        background-color: {C['canvas']};
    }}
    QLineEdit, QComboBox {{
        background-color: {C['surface_elevated']};
        color: {C['on_dark']};
        border: 1px solid {C['hairline']};
        border-radius: 10px;
        padding: 10px 14px;
        font-size: 15px;
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {C['hairline_strong']};
    }}
    QComboBox::drop-down {{
        border: none;
        padding-right: 8px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {C['surface_elevated']};
        border: 1px solid {C['hairline']};
        selection-background-color: {C['surface_card']};
    }}

    /* ---- MENU ---- */
    QMenu {{
        background-color: {C['surface_elevated']};
        border: 1px solid {C['hairline']};
        border-radius: 8px;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 28px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: {C['surface_card']};
    }}

    /* ---- CHROME ---- */
    QSplitter::handle {{
        background-color: {C['canvas']};
        width: 6px;
        margin: 0 2px;
    }}

    QScrollBar:vertical {{
        background-color: {C['canvas']};
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: {C['stone']};
        border-radius: 5px;
        min-height: 30px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QScrollBar:horizontal {{
        background-color: {C['canvas']};
        height: 10px;
    }}
    QScrollBar::handle:horizontal {{
        background-color: {C['stone']};
        border-radius: 5px;
        min-width: 30px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0;
    }}

    QToolTip {{
        background-color: {C['surface_elevated']};
        color: {C['on_dark']};
        border: 1px solid {C['hairline']};
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 13px;
    }}
    """
