import sys
import os
import json
import gettext

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

# Dil ayarını yükle ve gettext'i yapılandır
from pathlib import Path
USER_DATA_DIR = os.path.join(Path.home(), ".local", "share", "PardusKutuphane")
os.makedirs(USER_DATA_DIR, exist_ok=True)
CONFIG_FILE = os.path.join(USER_DATA_DIR, "config.json")

def load_language():
    lang = "tr"
    # Eğer kullanıcı dizininde config yoksa ve eski klasörde varsa kopyala
    old_config = os.path.abspath("config.json")
    if not os.path.exists(CONFIG_FILE) and os.path.exists(old_config):
        import shutil
        try:
            shutil.copy2(old_config, CONFIG_FILE)
        except Exception:
            pass

    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                lang = json.load(f).get("language", "tr")
        except:
            pass
    return lang

lang = load_language()
localedir = resource_path('locales')
translate = gettext.translation('parduskutuphane', localedir, languages=[lang], fallback=True)
translate.install() # Bu komut _() fonksiyonunu global (builtins) yapar

from PyQt6.QtWidgets import QApplication, QDialog, QMainWindow
from PyQt6.QtGui import QFont, QIcon
from gui.main_window import MainWindow
from gui.login_dialog import LoginDialog

LIGHT_THEME = """
QMainWindow {
    background-color: #f4f6f9;
}
#Sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e0e4e8;
    outline: none;
    font-size: 15px;
}
#Sidebar::item {
    padding: 15px 20px;
    border-bottom: 1px solid #f0f2f5;
    color: #495057;
}
#Sidebar::item:selected {
    background-color: #e8f0fe;
    color: #1a73e8;
    font-weight: bold;
    border-left: 4px solid #1a73e8;
}
#Sidebar::item:hover:!selected {
    background-color: #f8f9fa;
}
#ContentArea {
    background-color: #f4f6f9;
}
QLabel, QCheckBox, QRadioButton, QGroupBox {
    color: #343a40;
}
QTabWidget::pane {
    border: 1px solid #dee2e6;
    background: #ffffff;
    border-radius: 8px;
}
QTabBar::tab {
    background: #e9ecef;
    border: 1px solid #dee2e6;
    padding: 8px 16px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 500;
    color: #495057;
}
QTabBar::tab:selected {
    background: #ffffff;
    border-bottom-color: #ffffff;
    color: #1a73e8;
    font-weight: bold;
}
QPushButton {
    background-color: #1a73e8;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 5px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #1557b0;
}
QPushButton:disabled {
    background-color: #a0c1f0;
}
QLineEdit, QSpinBox, QComboBox, QDoubleSpinBox {
    border: 1px solid #ced4da;
    border-radius: 5px;
    padding: 6px;
    background: #ffffff;
    color: #343a40;
    selection-background-color: #1a73e8;
    selection-color: #ffffff;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #1a73e8;
}
QTableWidget {
    background-color: #ffffff;
    color: #343a40;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    gridline-color: #e9ecef;
    selection-background-color: #e8f0fe;
    selection-color: #1a73e8;
    font-size: 13px;
    alternate-background-color: #f8f9fa;
}
QHeaderView::section {
    background-color: #f1f3f5;
    color: #495057;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #dee2e6;
    font-weight: bold;
}
QHeaderView::section:vertical {
    border: none;
    border-right: 2px solid #dee2e6;
}
QTableView::item {
    padding: 4px;
}
QDialog {
    background-color: #f4f6f9;
}
QListView {
    background-color: #ffffff;
    color: #343a40;
    border: 1px solid #ced4da;
    border-radius: 4px;
}
QListView::item {
    padding: 5px;
}
QListView::item:hover, QListView::item:selected {
    background-color: #e8f0fe;
    color: #1a73e8;
}
QCheckBox {
    spacing: 8px;
    color: #343a40;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #ced4da;
    border-radius: 4px;
    background-color: #ffffff;
}
QCheckBox::indicator:hover {
    border: 1px solid #86b7fe;
}
QCheckBox::indicator:checked {
    background-color: #0d6efd;
    border: 1px solid #0d6efd;
}
"""

def main():
    import os
    app = QApplication(sys.argv)
    
    # Pardus'a uygun modern bir font ayarlaması
    font = QFont("Ubuntu", 11)
    app.setFont(font)
    
    # Modern stil
    app.setStyle("Fusion")
    app.setStyleSheet(LIGHT_THEME)
    
    icon_path = resource_path(os.path.join("assets", "app_icon_v2.png"))
    app.setWindowIcon(QIcon(icon_path))
    app.setDesktopFileName("parduskutuphane.desktop")

    login = LoginDialog()
    if login.exec() == QDialog.DialogCode.Accepted:
        window = MainWindow(login.user_role)
        window.setWindowIcon(QIcon(icon_path))
        window.showMaximized()
        sys.exit(app.exec())
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
