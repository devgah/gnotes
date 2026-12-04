from __future__ import annotations

from PyQt6.QtGui import QFont, QFontDatabase
from PyQt6.QtWidgets import QApplication


QSS = """
* {
    font-family: "__MONO__";
    color: #b8ffd9;
}
QMainWindow, QDialog {
    background-color: #050805;
}
QWidget {
    background-color: #050805;
}
QFrame#Header {
    background-color: #06120b;
    border-bottom: 1px solid #00ff9c;
}
QFrame#SearchBar {
    background-color: #07140d;
    border-bottom: 1px solid #155b39;
}
QFrame#StatusBar {
    background-color: #04110a;
    border-top: 1px solid #103d27;
}
QLabel#Brand {
    color: #00ff9c;
    font-size: 18px;
    font-weight: 700;
}
QLabel#SubBrand {
    color: #4f8f6c;
    font-size: 10px;
}
QLabel#State {
    color: #00ff9c;
    background-color: #071b10;
    border: 1px solid #00ff9c;
    padding: 5px 10px;
    font-size: 10px;
    font-weight: 700;
}
QLabel#State[encrypted="true"] {
    color: #ff8fa3;
    background-color: #1a0509;
    border-color: #ff4d6d;
}
QLabel#PathLabel {
    color: #4f9f75;
    font-size: 10px;
}
QLabel#Status {
    color: #4f7f64;
    font-size: 9px;
}
QLabel#Mode {
    color: #2f6b4c;
    font-size: 9px;
}
QPushButton {
    background-color: #07110b;
    color: #73ffb7;
    border: 1px solid #1d6b45;
    padding: 7px 10px;
    font-size: 10px;
    font-weight: 700;
}
QPushButton:hover {
    background-color: #0b2416;
    border-color: #00ff9c;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #00ff9c;
    border-color: #00ff9c;
    color: #001b0d;
}
QPushButton:disabled {
    background-color: #050805;
    color: #28543c;
    border-color: #103d27;
}
QPushButton#CryptButton {
    border-color: #00ff9c;
    color: #00ff9c;
}
QPushButton#CryptButton[encrypted="true"] {
    background-color: #1a0509;
    border-color: #ff4d6d;
    color: #ff8fa3;
}
QPushButton#ConfigButton {
    border-color: #103d27;
    color: #4f9f75;
}
QPushButton#ConfigButton:hover {
    border-color: #00ff9c;
    color: #b8ffd9;
}
QMenu {
    background-color: #06120b;
    border: 1px solid #1d6b45;
    padding: 4px;
}
QMenu::item {
    background-color: transparent;
    color: #73ffb7;
    padding: 7px 28px 7px 16px;
}
QMenu::item:selected {
    background-color: #0c5a36;
    color: #ffffff;
}
QMenu::item:disabled {
    color: #28543c;
}
QMenu::separator {
    height: 1px;
    background: #103d27;
    margin: 4px 8px;
}
QMenu::indicator {
    width: 12px;
    height: 12px;
}
QMenu::indicator:checked {
    background-color: #00ff9c;
    border: 1px solid #00ff9c;
}
QMenu::indicator:unchecked {
    background-color: #030604;
    border: 1px solid #1d6b45;
}
QPlainTextEdit#Editor {
    background-color: #030604;
    color: #b8ffd9;
    border: 1px solid #103d27;
    selection-background-color: #0c5a36;
    selection-color: #ffffff;
    font-size: 13px;
}
QLineEdit {
    background-color: #030604;
    color: #b8ffd9;
    border: 1px solid #1d6b45;
    padding: 6px 8px;
    selection-background-color: #0c5a36;
    selection-color: #ffffff;
}
QLineEdit:focus {
    border-color: #00ff9c;
}
QScrollBar:vertical {
    background: #030604;
    width: 11px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #155b39;
    min-height: 24px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #00ff9c;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: #030604;
}
QScrollBar:horizontal {
    background: #030604;
    height: 11px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #155b39;
    min-width: 24px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal:hover {
    background: #00ff9c;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: #030604;
}
QToolTip {
    background-color: #071b10;
    color: #b8ffd9;
    border: 1px solid #00ff9c;
    padding: 4px;
}
QMessageBox {
    background-color: #050805;
}
QMessageBox QLabel {
    color: #b8ffd9;
}
QFileDialog {
    background-color: #050805;
}
QFileDialog QListView, QFileDialog QTreeView {
    background-color: #030604;
    color: #b8ffd9;
    border: 1px solid #103d27;
    selection-background-color: #0c5a36;
    selection-color: #ffffff;
}
QFileDialog QHeaderView::section {
    background-color: #07110b;
    color: #73ffb7;
    border: 1px solid #103d27;
    padding: 3px;
}
QComboBox, QSpinBox {
    background-color: #030604;
    color: #b8ffd9;
    border: 1px solid #1d6b45;
    padding: 4px;
}
QComboBox QAbstractItemView {
    background-color: #030604;
    color: #b8ffd9;
    selection-background-color: #0c5a36;
}
"""


def pick_font() -> str:
    families = set(QFontDatabase.families())
    for name in (
        "JetBrainsMono Nerd Font Mono",
        "JetBrainsMono Nerd Font",
        "JetBrainsMonoNL Nerd Font Mono",
        "Hack Nerd Font",
        "Hack",
        "DejaVu Sans Mono",
        "monospace",
    ):
        if name in families:
            return name
    return "monospace"


def apply_theme(app: QApplication) -> None:
    font_name = pick_font()
    app.setStyle("Fusion")
    app.setFont(QFont(font_name, 10))
    app.setStyleSheet(QSS.replace("__MONO__", font_name))
