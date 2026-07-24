from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QPushButton, QLineEdit, QMessageBox, QTabWidget, QLabel, QInputDialog)
from database.db_manager import DBManager

class DefinitionsTab(QWidget):
    def __init__(self, user_role):
        super().__init__()
        self.db = DBManager()
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        self.tabs = QTabWidget()
        
        # Category Tab
        self.cat_tab = QWidget()
        self.init_cat_tab()
        self.tabs.addTab(self.cat_tab, _("Category Definitions"))
        
        # Shelf Tab
        self.shelf_tab = QWidget()
        self.init_shelf_tab()
        self.tabs.addTab(self.shelf_tab, _("Shelf Definitions"))
        
        layout.addWidget(self.tabs)
        
        if self.user_role != "Kütüphaneci":
            self.tabs.setEnabled(False)

    def init_cat_tab(self):
        layout = QVBoxLayout(self.cat_tab)
        
        self.cat_list = QListWidget()
        layout.addWidget(self.cat_list)
        
        input_layout = QHBoxLayout()
        self.cat_input = QLineEdit()
        self.cat_input.setPlaceholderText(_("New Category Name..."))
        
        self.add_cat_btn = QPushButton(_("Add Category"))
        self.add_cat_btn.clicked.connect(self.add_category)
        
        self.edit_cat_btn = QPushButton(_("Edit Selected"))
        self.edit_cat_btn.clicked.connect(self.edit_category)
        
        self.del_cat_btn = QPushButton(_("Delete Selected"))
        self.del_cat_btn.clicked.connect(self.delete_category)
        
        input_layout.addWidget(self.cat_input)
        input_layout.addWidget(self.add_cat_btn)
        input_layout.addWidget(self.edit_cat_btn)
        input_layout.addWidget(self.del_cat_btn)
        
        layout.addLayout(input_layout)
        self.load_categories()

    def init_shelf_tab(self):
        layout = QVBoxLayout(self.shelf_tab)
        
        self.shelf_list = QListWidget()
        layout.addWidget(self.shelf_list)
        
        input_layout = QHBoxLayout()
        self.shelf_input = QLineEdit()
        self.shelf_input.setPlaceholderText(_("New Shelf Name (e.g. A-1)..."))
        
        self.add_shelf_btn = QPushButton(_("Add Shelf"))
        self.add_shelf_btn.clicked.connect(self.add_shelf)
        
        self.edit_shelf_btn = QPushButton(_("Edit Selected"))
        self.edit_shelf_btn.clicked.connect(self.edit_shelf)
        
        self.del_shelf_btn = QPushButton(_("Delete Selected"))
        self.del_shelf_btn.clicked.connect(self.delete_shelf)
        
        input_layout.addWidget(self.shelf_input)
        input_layout.addWidget(self.add_shelf_btn)
        input_layout.addWidget(self.edit_shelf_btn)
        input_layout.addWidget(self.del_shelf_btn)
        
        layout.addLayout(input_layout)
        self.load_shelves()

    def load_categories(self):
        self.cat_list.clear()
        cats = self.db.get_all_categories()
        self.cat_list.addItems(cats)

    def add_category(self):
        cat = self.cat_input.text().strip()
        if not cat:
            return
        if self.db.add_category(cat):
            self.cat_input.clear()
            self.load_categories()
        else:
            QMessageBox.warning(self, _("Warning"), _("This category already exists."))

    def edit_category(self):
        selected = self.cat_list.currentItem()
        if selected:
            old_name = selected.text()
            new_name, ok = QInputDialog.getText(self, _("Edit Category"), _("New Name:"), QLineEdit.EchoMode.Normal, old_name)
            if ok and new_name.strip() and new_name.strip() != old_name:
                if self.db.update_category(old_name, new_name.strip()):
                    self.load_categories()
                else:
                    QMessageBox.warning(self, _("Warning"), _("This category already exists."))

    def delete_category(self):
        selected = self.cat_list.currentItem()
        if selected:
            name = selected.text()
            reply = QMessageBox.question(self, _("Confirm"), _("Are you sure you want to delete this category?"),
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.db.delete_category(name)
                self.load_categories()

    def load_shelves(self):
        self.shelf_list.clear()
        shelves = self.db.get_all_shelves()
        self.shelf_list.addItems(shelves)

    def add_shelf(self):
        shelf = self.shelf_input.text().strip()
        if not shelf:
            return
        if self.db.add_shelf(shelf):
            self.shelf_input.clear()
            self.load_shelves()
        else:
            QMessageBox.warning(self, _("Warning"), _("This shelf already exists."))

    def edit_shelf(self):
        selected = self.shelf_list.currentItem()
        if selected:
            old_name = selected.text()
            new_name, ok = QInputDialog.getText(self, _("Edit Shelf"), _("New Name:"), QLineEdit.EchoMode.Normal, old_name)
            if ok and new_name.strip() and new_name.strip() != old_name:
                if self.db.update_shelf(old_name, new_name.strip()):
                    self.load_shelves()
                else:
                    QMessageBox.warning(self, _("Warning"), _("This shelf already exists."))

    def delete_shelf(self):
        selected = self.shelf_list.currentItem()
        if selected:
            name = selected.text()
            reply = QMessageBox.question(self, _("Confirm"), _("Are you sure you want to delete this shelf?"),
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.db.delete_shelf(name)
                self.load_shelves()
