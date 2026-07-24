from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, 
    QTableWidgetItem, QLineEdit, QFormLayout, QDialog, QMessageBox, 
    QHeaderView, QFileDialog, QGroupBox, QMenu
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from database.db_manager import DBManager
from utils.excel_importer import import_students_from_excel

class MembersTab(QWidget):
    def __init__(self, user_role="Kütüphaneci"):
        super().__init__()
        self.db = DBManager()
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        top_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(_("Search by Member Name, Surname or School No..."))
        self.search_input.textChanged.connect(self.load_members)
        top_layout.addWidget(self.search_input)
        
        self.add_btn = QPushButton(_("Add New Member"))
        self.add_btn.clicked.connect(self.show_add_member_dialog)
        top_layout.addWidget(self.add_btn)
        
        self.details_btn = QPushButton(_("Manage Member Details"))
        self.details_btn.clicked.connect(self.show_member_details)
        top_layout.addWidget(self.details_btn)
        
        self.import_btn = QPushButton(_("Import from Excel (e-School)"))
        self.import_btn.clicked.connect(self.import_from_excel)
        top_layout.addWidget(self.import_btn)
        
        self.delete_btn = QPushButton(_("Delete Selected Member(s)"))
        self.delete_btn.clicked.connect(self.delete_selected_members)
        top_layout.addWidget(self.delete_btn)
        
        if self.user_role != "Kütüphaneci":
            self.add_btn.setEnabled(False)
            self.import_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
        
        layout.addLayout(top_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", _("First Name"), _("Last Name"), _("Class"), _("School No"), _("Phone")])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemDoubleClicked.connect(self.show_member_details)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_members()

    def load_members(self):
        query = self.search_input.text()
        members = self.db.get_all_members(query)
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for row_idx, member in enumerate(members):
            self.table.insertRow(row_idx)
            # member: (id, first_name, last_name, class_name, school_no, phone, registered_date)
            for col_idx in range(6):
                val = member[col_idx]
                item = QTableWidgetItem(str(val) if val is not None else "")
                if isinstance(val, int):
                    item.setData(Qt.ItemDataRole.DisplayRole, val)
                self.table.setItem(row_idx, col_idx, item)
        self.table.setSortingEnabled(True)

    def delete_selected_members(self):
        selected_rows = list(set([item.row() for item in self.table.selectedItems()]))
        if not selected_rows:
            QMessageBox.warning(self, _("Warning"), _("Please select a member to delete."))
            return
            
        reply = QMessageBox.question(self, _("Confirm"), 
                                     _("Are you sure you want to delete {0} selected member(s)?").format(len(selected_rows)),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in selected_rows:
                member_id = self.table.item(row, 0).text()
                self.db.delete_member(member_id)
            self.load_members()

    def show_member_details(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, _("Warning"), _("Please select a member to view details."))
            return
            
        member_id = self.table.item(selected, 0).text()
        first_name = self.table.item(selected, 1).text()
        last_name = self.table.item(selected, 2).text()
        class_name = self.table.item(selected, 3).text()
        school_no = self.table.item(selected, 4).text()
        phone = self.table.item(selected, 5).text()
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{_('Member Profile')} - {first_name} {last_name}")
        dialog.resize(800, 600)
        
        layout = QVBoxLayout(dialog)
        
        # --- Edit Info Group ---
        info_group = QGroupBox(_("Personal Information"))
        info_layout = QFormLayout(info_group)
        
        fn_input = QLineEdit(first_name)
        ln_input = QLineEdit(last_name)
        cl_input = QLineEdit(class_name)
        no_input = QLineEdit(school_no)
        ph_input = QLineEdit(phone)
        
        info_layout.addRow(_("Name:"), fn_input)
        info_layout.addRow(_("Surname:"), ln_input)
        info_layout.addRow("Sınıf:", cl_input)
        info_layout.addRow(_("School No:"), no_input)
        info_layout.addRow(_("Phone:"), ph_input)
        
        update_btn = QPushButton(_("Update Member"))
        info_layout.addRow(update_btn)
        
        layout.addWidget(info_group)
        
        def do_update():
            success, msg = self.db.update_member(member_id, fn_input.text(), ln_input.text(), cl_input.text(), no_input.text(), ph_input.text())
            if success:
                QMessageBox.information(dialog, _("Success"), msg)
                self.load_members()
                dialog.setWindowTitle(f"{_('Member Profile')} - {fn_input.text()} {ln_input.text()}")
            else:
                QMessageBox.critical(dialog, _("Error"), msg)
                
        update_btn.clicked.connect(do_update)
        
        # --- Transaction History Group ---
        hist_group = QGroupBox(_("Transaction History"))
        hist_layout = QVBoxLayout(hist_group)
        
        hist_table = QTableWidget()
        hist_table.setColumnCount(6)
        hist_table.setHorizontalHeaderLabels([_("Title"), _("Barcode"), _("Borrow Date"), _("Due Date"), _("Return Date"), _("Status")])
        hist_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        hist_table.horizontalHeader().setStretchLastSection(True)
        hist_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        hist_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        hist_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        hist_layout.addWidget(hist_table)
        
        def load_history():
            records = self.db.get_member_transactions(member_id)
            hist_table.setRowCount(0)
            for r_idx, rec in enumerate(records):
                hist_table.insertRow(r_idx)
                # rec: t.id=0, b.title=1, b.barcode=2, t.borrow_date=3, t.due_date=4, t.return_date=5, t.status=6
                for c_idx in range(6):
                    val = rec[c_idx + 1]
                    if c_idx == 5 and val:
                        val = _(val)
                    hist_table.setItem(r_idx, c_idx, QTableWidgetItem(str(val) if val else ""))
                    
                # Highlight active ones
                if rec[6] == "Active":
                    for c_idx in range(6):
                        hist_table.item(r_idx, c_idx).setBackground(QColor("#fff3cd"))
        
        load_history()
        
        # Context menu for quick return
        hist_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        
        def show_hist_menu(pos):
            h_selected = hist_table.currentRow()
            if h_selected < 0: return
            
            # Check status (index 5 in table)
            status = hist_table.item(h_selected, 5).text()
            if status == "Returned": return
            
            menu = QMenu(dialog)
            ret_action = menu.addAction(_("Return Book"))
            action = menu.exec(hist_table.viewport().mapToGlobal(pos))
            if action == ret_action:
                barcode = hist_table.item(h_selected, 1).text()
                success, msg = self.db.return_book(barcode)
                if success:
                    QMessageBox.information(dialog, _("Success"), msg)
                    load_history()
                    self.load_members() # In case we need it
                    main_w = self.window()
                    if hasattr(main_w, 'books_tab'):
                        main_w.books_tab.load_books()
                    if hasattr(main_w, 'transactions_tab'):
                        main_w.transactions_tab.load_transactions()
                else:
                    QMessageBox.critical(dialog, _("Error"), msg)
                    
        hist_table.customContextMenuRequested.connect(show_hist_menu)
        
        layout.addWidget(hist_group)
        
        dialog.exec()

    def import_from_excel(self):
        file_name, _ = QFileDialog.getOpenFileName(self, _("Select Excel File"), "", _("Excel Files (*.xlsx *.xls)"))
        if file_name:
            success, result = import_students_from_excel(file_name)
            if success:
                added = 0
                for st in result:
                    res, _ = self.db.add_member(
                        st["first_name"], st["last_name"], st["class_name"], st["school_no"], st["phone"]
                    )
                    if res: added += 1
                QMessageBox.information(self, _("Success"), f"{added} adet öğrenci başarıyla eklendi.")
                self.load_members()
            else:
                QMessageBox.critical(self, _("Error"), f"{_('Excel read error:')}\n{result}")

    def show_add_member_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(_("Add New Member"))
        layout = QFormLayout(dialog)
        
        first_input = QLineEdit()
        last_input = QLineEdit()
        class_input = QLineEdit()
        no_input = QLineEdit()
        phone_input = QLineEdit()
        
        layout.addRow(_("Name:"), first_input)
        layout.addRow(_("Surname:"), last_input)
        layout.addRow("Sınıf:", class_input)
        layout.addRow(_("School No:"), no_input)
        layout.addRow(_("Phone:"), phone_input)
        
        save_btn = QPushButton(_("Save"))
        layout.addRow(save_btn)
        
        def save_member():
            success, msg = self.db.add_member(
                first_input.text(), last_input.text(), class_input.text(), no_input.text(), phone_input.text()
            )
            if success:
                QMessageBox.information(dialog, _("Success"), _("Member added."))
                dialog.accept()
                self.load_members()
            else:
                QMessageBox.critical(dialog, _("Error"), msg)
                
        save_btn.clicked.connect(save_member)
        dialog.exec()
