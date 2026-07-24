from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QMessageBox, QLabel
from PyQt6.QtCore import Qt
from database.db_manager import DBManager

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(_("Login"))
        self.setFixedSize(380, 260)
        self.db = DBManager()
        self.user_role = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(15)
        
        title = QLabel(_("Library Management System"))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1a73e8; margin-bottom: 5px;")
        layout.addWidget(title)
        
        subtitle = QLabel(_("Please sign in to continue"))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 13px; color: #6c757d; margin-bottom: 15px;")
        layout.addWidget(subtitle)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(_("Username"))
        self.username_input.setMinimumHeight(35)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(_("Password"))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(35)
        
        form_layout.addRow(self.username_input)
        form_layout.addRow(self.password_input)
        
        layout.addLayout(form_layout)
        
        self.login_btn = QPushButton(_("Login"))
        self.login_btn.setMinimumHeight(40)
        self.login_btn.setStyleSheet("font-size: 14px;")
        self.login_btn.clicked.connect(self.check_login)
        layout.addWidget(self.login_btn)
        
    def check_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        success, role = self.db.authenticate(username, password)
        if success:
            self.user_role = role
            self.accept()
        else:
            QMessageBox.warning(self, _("Error"), _("Invalid username or password!"))
