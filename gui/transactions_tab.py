from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, 
    QTableWidgetItem, QLineEdit, QFormLayout, QDialog, QMessageBox, QHeaderView,
    QCompleter, QMenu, QSpinBox, QLabel
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QBrush
from database.db_manager import DBManager
from datetime import datetime

class TransactionsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        top_layout = QHBoxLayout()
        
        borrow_btn = QPushButton(_("Borrow Book"))
        borrow_btn.clicked.connect(self.show_borrow_dialog)
        top_layout.addWidget(borrow_btn)
        
        return_btn = QPushButton(_("Return Book"))
        return_btn.clicked.connect(self.show_return_dialog)
        top_layout.addWidget(return_btn)
        
        refresh_btn = QPushButton(_("Refresh"))
        refresh_btn.clicked.connect(self.load_transactions)
        top_layout.addWidget(refresh_btn)
        
        layout.addLayout(top_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            _("Transaction ID"), _("Book Title"), _("Barcode"), _("Student First Name"), _("Student Last Name"), 
            _("School No"), _("Borrow Date"), _("Due Date"), _("Delay (Days)"), _("Penalty (₺)")
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_transactions()

    def load_transactions(self):
        transactions = self.db.get_active_transactions()
        
        penalty_enabled = self.db.get_setting("penalty_enabled") == "1"
        try:
            penalty_fee = float(self.db.get_setting("penalty_fee"))
        except:
            penalty_fee = 1.0
            
        today = datetime.now()
        
        self.table.setRowCount(0)
        for row_idx, tr in enumerate(transactions):
            self.table.insertRow(row_idx)
            
            # tr: (id, title, barcode, first_name, last_name, school_no, borrow_date, due_date)
            due_date_str = tr[7]
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            
            overdue_days = 0
            penalty = 0.0
            
            if today > due_date:
                overdue_days = (today - due_date).days
                if penalty_enabled:
                    penalty = overdue_days * penalty_fee
            
            # Populate columns 0 to 7
            for col_idx in range(8):
                item = QTableWidgetItem(str(tr[col_idx]))
                if overdue_days > 0:
                    item.setForeground(QBrush(QColor("#dc3545"))) # Kırmızı metin
                    item.setBackground(QBrush(QColor("#f8d7da"))) # Açık kırmızı arka plan
                self.table.setItem(row_idx, col_idx, item)
            
            # Column 8: Gecikme
            delay_item = QTableWidgetItem(str(overdue_days) if overdue_days > 0 else "0")
            if overdue_days > 0:
                delay_item.setForeground(QBrush(QColor("#dc3545")))
                delay_item.setBackground(QBrush(QColor("#f8d7da")))
            self.table.setItem(row_idx, 8, delay_item)
            
            # Column 9: Ceza
            penalty_item = QTableWidgetItem(f"{penalty:.2f}")
            if overdue_days > 0:
                penalty_item.setForeground(QBrush(QColor("#dc3545")))
                penalty_item.setBackground(QBrush(QColor("#f8d7da")))
            self.table.setItem(row_idx, 9, penalty_item)
            
        self.table.resizeColumnsToContents()

    def show_context_menu(self, pos):
        selected = self.table.currentRow()
        if selected < 0:
            return
            
        menu = QMenu(self)
        return_action = menu.addAction(_("Return Book"))
        
        action = menu.exec(self.table.viewport().mapToGlobal(pos))
        if action == return_action:
            barcode = self.table.item(selected, 2).text()
            self.quick_return(barcode)

    def quick_return(self, barcode):
        success, msg = self.db.return_book(barcode)
        if success:
            QMessageBox.information(self, _("Success"), msg)
            self.load_transactions()
            main_window = self.window()
            if hasattr(main_window, 'books_tab'):
                main_window.books_tab.load_books()
        else:
            QMessageBox.critical(self, _("Error"), msg)

    def show_borrow_dialog(self, prefill_barcode=""):
        dialog = QDialog(self)
        dialog.setWindowTitle(_("Borrow Book"))
        dialog.setMinimumWidth(400)
        layout = QFormLayout(dialog)
        
        barcode_input = QLineEdit()
        barcode_input.setPlaceholderText(_("Scan or type barcode..."))
        if prefill_barcode:
            barcode_input.setText(prefill_barcode)
        
        books = self.db.get_all_books()
        # Sadece müsait olan kitapları (status="Available") öneriye ekle. 
        # get_all_books'da status 9. indiste (0'dan başlayarak: id=0, title=1, author=2, publisher=3, isbn=4, category=5, shelf=6, barcode=7, added_date=8, status=9)
        book_list = [f"{b[7]} - {b[1]}" for b in books if b[9] == "Available"]
        completer_books = QCompleter(book_list)
        completer_books.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer_books.setFilterMode(Qt.MatchFlag.MatchContains)
        barcode_input.setCompleter(completer_books)

        school_no_input = QLineEdit()
        school_no_input.setPlaceholderText(_("Type school number or name..."))
        
        members = self.db.get_all_members()
        # members: (id=0, first_name=1, last_name=2, class_name=3, school_no=4, phone=5, registered_date=6)
        member_list = [f"{m[4]} - {m[1]} {m[2]}" for m in members]
        completer_members = QCompleter(member_list)
        completer_members.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer_members.setFilterMode(Qt.MatchFlag.MatchContains)
        school_no_input.setCompleter(completer_members)
        
        days_input = QSpinBox()
        days_input.setRange(1, 365)
        days_input.setValue(15)
        
        layout.addRow(_("Book Barcode / Title:"), barcode_input)
        layout.addRow(_("Student School No / Name:"), school_no_input)
        layout.addRow(_("Duration (Days):"), days_input)
        
        save_btn = QPushButton(_("Borrow"))
        save_btn.setMinimumHeight(40)
        save_btn.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addRow(save_btn)
        
        def do_borrow():
            # Completer'dan gelen "123 - Vefasız" formatındaki metinden ilk kısmı (barkod/numara) al
            bc = barcode_input.text().split(' - ')[0].strip() if ' - ' in barcode_input.text() else barcode_input.text().strip()
            sn = school_no_input.text().split(' - ')[0].strip() if ' - ' in school_no_input.text() else school_no_input.text().strip()
            
            success, msg = self.db.borrow_book(bc, sn, days_input.value())
            if success:
                QMessageBox.information(dialog, _("Success"), msg)
                dialog.accept()
                self.load_transactions()
                main_window = dialog.window()
                if hasattr(main_window, 'books_tab'):
                    main_window.books_tab.load_books()
            else:
                QMessageBox.critical(dialog, _("Error"), msg)
                
        save_btn.clicked.connect(do_borrow)
        dialog.exec()

    def show_return_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(_("Return Book"))
        dialog.setMinimumWidth(400)
        layout = QVBoxLayout(dialog)
        
        info_label = QLabel(_("Please scan the book barcodes one by one.\nThe process will happen automatically."))
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("color: #6c757d; font-size: 13px; margin-bottom: 10px;")
        layout.addWidget(info_label)
        
        form_layout = QHBoxLayout()
        barcode_input = QLineEdit()
        barcode_input.setPlaceholderText(_("Scan Barcode..."))
        barcode_input.setMinimumHeight(40)
        
        return_btn = QPushButton(_("Return"))
        return_btn.setMinimumHeight(40)
        
        form_layout.addWidget(barcode_input)
        form_layout.addWidget(return_btn)
        layout.addLayout(form_layout)
        
        status_label = QLabel("")
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(status_label)
        
        def reset_status():
            status_label.setText("")
            
        def do_return():
            bc = barcode_input.text().strip()
            if not bc:
                return
                
            success, msg = self.db.return_book(bc)
            if success:
                status_label.setStyleSheet("color: #198754; font-size: 14px; font-weight: bold; margin-top: 10px;")
                status_label.setText(f"✓ {bc}: {msg}")
                self.load_transactions()
                main_window = dialog.window()
                if hasattr(main_window, 'books_tab'):
                    main_window.books_tab.load_books()
            else:
                status_label.setStyleSheet("color: #dc3545; font-size: 14px; font-weight: bold; margin-top: 10px;")
                status_label.setText(f"✗ {bc}: {msg}")
            
            barcode_input.clear()
            barcode_input.setFocus()
            
            # 3 saniye sonra mesajı temizle
            QTimer.singleShot(3000, reset_status)
                
        return_btn.clicked.connect(do_return)
        barcode_input.returnPressed.connect(do_return) # Enter'a basınca otomatik iade (Barkod okuyucu)
        
        dialog.exec()
