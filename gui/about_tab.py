from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap

class AboutTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon / Logo placeholder
        logo_label = QLabel("📚")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("font-size: 80px; margin-bottom: 20px;")
        layout.addWidget(logo_label)
        
        title = QLabel(_("Pardus School Library Management System"))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a73e8; margin-bottom: 10px;")
        layout.addWidget(title)
        
        version = QLabel(_("Version: 2.0 (Professional Edition)"))
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("font-size: 14px; color: #6c757d; margin-bottom: 20px;")
        layout.addWidget(version)
        
        desc = QLabel(_("This application is developed to efficiently manage library resources,\nbook tracking, and student borrow transactions in educational institutions."))
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("font-size: 15px; color: #343a40; margin-bottom: 20px;")
        layout.addWidget(desc)
        
        dev_info = QLabel(_("Developed by Efrail DÖKME.\nefraildokmeegitim@gmail.com"))
        dev_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dev_info.setStyleSheet("font-size: 14px; font-weight: bold; color: #1a73e8; margin-bottom: 40px;")
        layout.addWidget(dev_info)
        
        footer = QLabel(_("Powered by PyQt6 & SQLite"))
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("font-size: 12px; color: #adb5bd;")
        layout.addWidget(footer)
