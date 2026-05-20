"""
Kemosabe X5 — koyu otomotiv stil paleti.
"""

# Renkler: BMW M aksanı + otomotiv koyu
COLORS = {
    "bg_deepest": "#0a0d10",
    "bg_panel": "#13181c",
    "bg_card": "#1a2026",
    "bg_hover": "#232b32",
    "border": "#2a333a",
    "border_strong": "#3a4651",
    "text": "#e8eef2",
    "text_dim": "#a3afba",
    "text_muted": "#6b7882",
    "accent": "#d4861f",       # Amber - ana vurgu
    "accent_hover": "#e8972a",
    "accent_glow": "#ffb84d",
    "success": "#3ca56a",
    "warning": "#e0a420",
    "danger": "#d44848",
    "info": "#3a8ec4",
    "mblue": "#1c69d4",        # BMW M mavi
    "mred": "#e22718",         # BMW M kırmızı
}

QSS = f"""
QMainWindow, QDialog {{
    background-color: {COLORS['bg_deepest']};
    color: {COLORS['text']};
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 10pt;
}}

QWidget {{
    background-color: transparent;
    color: {COLORS['text']};
}}

QLabel {{
    color: {COLORS['text']};
}}
QLabel#title {{
    color: {COLORS['accent']};
    font-size: 22pt;
    font-weight: 700;
    letter-spacing: 2px;
}}
QLabel#subtitle {{
    color: {COLORS['text_dim']};
    font-size: 10pt;
    letter-spacing: 4px;
    text-transform: uppercase;
}}
QLabel#section {{
    color: {COLORS['accent']};
    font-size: 11pt;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 8px 0;
    border-bottom: 1px solid {COLORS['border']};
}}
QLabel#status_ok {{
    color: {COLORS['success']};
    font-weight: 600;
}}
QLabel#status_err {{
    color: {COLORS['danger']};
    font-weight: 600;
}}

QPushButton {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border_strong']};
    padding: 10px 20px;
    border-radius: 2px;
    font-weight: 500;
    letter-spacing: 0.5px;
}}
QPushButton:hover {{
    background-color: {COLORS['bg_hover']};
    border-color: {COLORS['accent']};
    color: {COLORS['accent']};
}}
QPushButton:pressed {{
    background-color: {COLORS['accent']};
    color: {COLORS['bg_deepest']};
}}
QPushButton:disabled {{
    background-color: {COLORS['bg_panel']};
    color: {COLORS['text_muted']};
    border-color: {COLORS['border']};
}}
QPushButton#primary {{
    background-color: {COLORS['accent']};
    color: {COLORS['bg_deepest']};
    border: none;
    font-weight: 700;
}}
QPushButton#primary:hover {{
    background-color: {COLORS['accent_hover']};
}}
QPushButton#danger {{
    border-color: {COLORS['danger']};
    color: {COLORS['danger']};
}}
QPushButton#danger:hover {{
    background-color: {COLORS['danger']};
    color: {COLORS['text']};
}}

QListWidget, QTreeWidget, QTableWidget, QTableView {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    color: {COLORS['text']};
    selection-background-color: {COLORS['accent']};
    selection-color: {COLORS['bg_deepest']};
    gridline-color: {COLORS['border']};
    alternate-background-color: {COLORS['bg_card']};
}}
QListWidget::item, QTreeWidget::item {{
    padding: 8px;
    border-bottom: 1px solid {COLORS['border']};
}}
QListWidget::item:hover {{
    background-color: {COLORS['bg_hover']};
}}
QListWidget::item:selected, QTreeWidget::item:selected {{
    background-color: {COLORS['accent']};
    color: {COLORS['bg_deepest']};
}}

QHeaderView::section {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['accent']};
    padding: 8px;
    border: none;
    border-bottom: 2px solid {COLORS['accent']};
    font-weight: 600;
    letter-spacing: 0.5px;
}}

QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    background-color: {COLORS['bg_panel']};
    top: -1px;
}}
QTabBar::tab {{
    background-color: {COLORS['bg_deepest']};
    color: {COLORS['text_dim']};
    padding: 10px 22px;
    border: 1px solid {COLORS['border']};
    border-bottom: none;
    letter-spacing: 0.5px;
}}
QTabBar::tab:selected {{
    background-color: {COLORS['bg_panel']};
    color: {COLORS['accent']};
    border-top: 2px solid {COLORS['accent']};
    font-weight: 600;
}}
QTabBar::tab:hover:!selected {{
    color: {COLORS['text']};
    background-color: {COLORS['bg_card']};
}}

QComboBox, QLineEdit, QSpinBox {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border_strong']};
    padding: 8px;
    color: {COLORS['text']};
    border-radius: 2px;
}}
QComboBox:focus, QLineEdit:focus {{
    border-color: {COLORS['accent']};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['accent']};
    selection-background-color: {COLORS['accent']};
    selection-color: {COLORS['bg_deepest']};
}}

QGroupBox {{
    border: 1px solid {COLORS['border']};
    border-radius: 2px;
    margin-top: 14px;
    padding-top: 14px;
    color: {COLORS['accent']};
    font-weight: 600;
    letter-spacing: 1px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 8px;
}}

QStatusBar {{
    background-color: {COLORS['bg_deepest']};
    color: {COLORS['text_dim']};
    border-top: 1px solid {COLORS['border']};
}}
QStatusBar QLabel {{
    padding: 4px 12px;
}}

QScrollBar:vertical {{
    background-color: {COLORS['bg_panel']};
    width: 10px;
    border: none;
}}
QScrollBar::handle:vertical {{
    background-color: {COLORS['border_strong']};
    min-height: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['accent']};
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    height: 0;
}}

QTextEdit, QPlainTextEdit {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    color: {COLORS['text']};
    font-family: "Consolas", "Courier New", monospace;
    font-size: 9pt;
}}

QProgressBar {{
    background-color: {COLORS['bg_panel']};
    border: 1px solid {COLORS['border']};
    text-align: center;
    color: {COLORS['text']};
}}
QProgressBar::chunk {{
    background-color: {COLORS['accent']};
}}

QMessageBox {{
    background-color: {COLORS['bg_panel']};
}}
"""
