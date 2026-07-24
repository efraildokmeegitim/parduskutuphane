from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QListWidget, QStackedWidget, QListWidgetItem
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon

from gui.dashboard_tab import DashboardTab
from gui.books_tab import BooksTab
from gui.members_tab import MembersTab
from gui.transactions_tab import TransactionsTab
from gui.settings_tab import SettingsTab
from gui.reports_tab import ReportsTab
from gui.definitions_tab import DefinitionsTab
from gui.about_tab import AboutTab

class MainWindow(QMainWindow):
    def __init__(self, user_role="Kütüphaneci"):
        super().__init__()
        self.user_role = user_role
        self.setWindowTitle(_("Pardus School Library Management System") + f" - ({user_role})")
        self.resize(1100, 750)
        self.init_ui()

    def init_ui(self):
        # Ana taşıyıcı
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sol Menü (Sidebar)
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(240)
        self.sidebar.setObjectName("Sidebar")
        
        # İçerik Alanı
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setObjectName("ContentArea")
        
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stacked_widget)
        
        # Sayfaları oluştur
        self.dashboard_tab = DashboardTab()
        self.books_tab = BooksTab(self.user_role)
        self.members_tab = MembersTab(self.user_role)
        self.transactions_tab = TransactionsTab()
        self.reports_tab = ReportsTab()
        self.definitions_tab = DefinitionsTab(self.user_role)
        self.settings_tab = SettingsTab(self.user_role)
        self.about_tab = AboutTab()
        
        # İkonları emoji olarak ekliyoruz ki ek bağımlılık olmadan modern görünsün
        self.add_menu_item(_("Dashboard"), self.dashboard_tab, "🏠")
        self.add_menu_item(_("Book Management"), self.books_tab, "📚")
        self.add_menu_item(_("Member Management"), self.members_tab, "👥")
        self.add_menu_item(_("Transactions"), self.transactions_tab, "🔄")
        self.add_menu_item(_("Reports"), self.reports_tab, "📊")
        self.add_menu_item(_("Definitions"), self.definitions_tab, "⚙️")
        self.add_menu_item(_("Settings"), self.settings_tab, "🔧")
        self.add_menu_item(_("About"), self.about_tab, "ℹ️")
        
        # Menü tıklama olayı
        self.sidebar.currentRowChanged.connect(self.on_menu_changed)
        self.sidebar.setCurrentRow(0)

    def add_menu_item(self, name, widget, icon_emoji=""):
        item = QListWidgetItem(f"{icon_emoji}   {name}")
        item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.sidebar.addItem(item)
        self.stacked_widget.addWidget(widget)

    def on_menu_changed(self, index):
        self.stacked_widget.setCurrentIndex(index)
        if index == 0:
            self.dashboard_tab.refresh_stats()
