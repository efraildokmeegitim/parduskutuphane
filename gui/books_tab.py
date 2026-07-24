from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, 
    QTableWidgetItem, QLineEdit, QFormLayout, QDialog, QMessageBox, 
    QHeaderView, QComboBox, QLabel, QSpinBox, QMenu
)
from PyQt6.QtCore import Qt
from database.db_manager import DBManager
from utils.isbn_fetcher import fetch_book_by_isbn
from utils.barcode_gen import generate_barcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import os

class BooksTab(QWidget):
    def __init__(self, user_role="Kütüphaneci"):
        super().__init__()
        self.db = DBManager()
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Arama ve Butonlar
        top_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(_("Search by Title, Author, ISBN or Barcode..."))
        self.search_input.textChanged.connect(self.load_books)
        top_layout.addWidget(self.search_input)
        
        self.cat_filter = QComboBox()
        self.cat_filter.addItem(_("All Categories"))
        self.cat_filter.addItems(self.db.get_all_categories())
        self.cat_filter.currentTextChanged.connect(self.load_books)
        top_layout.addWidget(self.cat_filter)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems([_("All Statuses"), _("Available"), _("Borrowed")])
        self.status_filter.currentTextChanged.connect(self.load_books)
        top_layout.addWidget(self.status_filter)
        
        self.add_btn = QPushButton(_("Add New Book"))
        self.add_btn.clicked.connect(self.show_add_book_dialog)
        top_layout.addWidget(self.add_btn)
        
        self.details_btn = QPushButton(_("Manage Details / Copies"))
        self.details_btn.clicked.connect(self.show_book_details)
        top_layout.addWidget(self.details_btn)
        
        self.delete_books_btn = QPushButton(_("Delete Selected Book(s)"))
        self.delete_books_btn.clicked.connect(self.delete_selected_books)
        top_layout.addWidget(self.delete_books_btn)
        
        if self.user_role != "Kütüphaneci":
            self.add_btn.setEnabled(False)
            self.delete_books_btn.setEnabled(False)
        
        layout.addLayout(top_layout)
        
        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([_("Title"), _("Author"), _("Publisher"), "ISBN", _("Category"), _("Shelf"), _("Total"), _("Available"), _("With User")])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemDoubleClicked.connect(self.show_book_details)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_books()

    def refresh_filters(self):
        current_cat = self.cat_filter.currentText()
        self.cat_filter.blockSignals(True)
        self.cat_filter.clear()
        self.cat_filter.addItem(_("All Categories"))
        self.cat_filter.addItems(self.db.get_all_categories())
        index = self.cat_filter.findText(current_cat)
        if index >= 0:
            self.cat_filter.setCurrentIndex(index)
        self.cat_filter.blockSignals(False)
        self.load_books()

    def load_books(self):
        query = self.search_input.text()
        
        cat = self.cat_filter.currentText()
        if cat == _("All Categories"):
            cat = "All Categories"
            
        stat = self.status_filter.currentText()
        if stat == _("All Statuses"):
            stat = "All Statuses"
        elif stat == _("Available"):
            stat = "Available"
        elif stat == _("Borrowed"):
            stat = "Borrowed"
        
        grouped_books = self.db.get_grouped_books(query, cat, stat)
                
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        for row_idx, book in enumerate(grouped_books):
            self.table.insertRow(row_idx)
            # book: (title, author, publisher, isbn, category, shelf, total_copies, available, borrowed)
            for col_idx in range(9):
                val = book[col_idx]
                item = QTableWidgetItem(str(val) if val is not None else "")
                if isinstance(val, int):
                    item.setData(Qt.ItemDataRole.DisplayRole, val)
                self.table.setItem(row_idx, col_idx, item)
        self.table.setSortingEnabled(True)
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def show_context_menu(self, pos):
        selected = self.table.currentRow()
        if selected < 0:
            return
            
        menu = QMenu(self)
        borrow_action = menu.addAction(_("Borrow This Book"))
        
        action = menu.exec(self.table.viewport().mapToGlobal(pos))
        if action == borrow_action:
            isbn = self.table.item(selected, 3).text()
            self.quick_borrow(isbn)

    def quick_borrow(self, isbn):
        # Müsait bir kopya bul (barkodu al)
        copies = self.db.get_copies_by_isbn(isbn)
        available_barcode = None
        for copy in copies:
            if copy[2] == "Available":
                available_barcode = copy[1]
                break
                
        if not available_barcode:
            QMessageBox.warning(self, _("Warning"), _("No available copies for this book."))
            return
            
        # MainWindow hiyerarşisi üzerinden transactions sekmesine ulaş ve show_borrow_dialog çağır
        main_window = self.window()
        if hasattr(main_window, 'transactions_tab'):
            main_window.transactions_tab.show_borrow_dialog(prefill_barcode=available_barcode)
        else:
            QMessageBox.critical(self, _("Error"), _("Could not find transactions module."))

    def delete_selected_books(self):
        selected_rows = list(set([item.row() for item in self.table.selectedItems()]))
        if not selected_rows:
            QMessageBox.warning(self, _("Warning"), _("Please select a book to delete."))
            return
            
        reply = QMessageBox.question(self, _("Confirm"), 
                                     _("Are you sure you want to delete {0} selected book(s) and ALL their copies?").format(len(selected_rows)),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            for row in selected_rows:
                # ISBN is in column index 3
                isbn = self.table.item(row, 3).text()
                if isbn:
                    self.db.delete_books_by_isbn(isbn)
            self.load_books()

    def show_add_book_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(_("Add New Book"))
        layout = QFormLayout(dialog)
        
        self.isbn_input = QLineEdit()
        fetch_btn = QPushButton(_("Fetch Info from ISBN"))
        isbn_layout = QHBoxLayout()
        isbn_layout.addWidget(self.isbn_input)
        isbn_layout.addWidget(fetch_btn)
        
        self.title_input = QLineEdit()
        self.author_input = QLineEdit()
        self.pub_input = QLineEdit()
        
        self.cat_input = QComboBox()
        self.cat_input.addItems(self.db.get_all_categories())
        
        self.shelf_input = QComboBox()
        self.shelf_input.addItems(self.db.get_all_shelves())
        
        self.qty_input = QSpinBox()
        self.qty_input.setMinimum(1)
        self.qty_input.setMaximum(100)
        self.qty_input.setValue(1)
        
        barcode_input = QLineEdit()
        
        layout.addRow("ISBN:", isbn_layout)
        layout.addRow(_("Book Name:"), self.title_input)
        layout.addRow(_("Author:"), self.author_input)
        layout.addRow(_("Publisher:"), self.pub_input)
        layout.addRow(_("Category:"), self.cat_input)
        layout.addRow(_("Shelf/Cabinet:"), self.shelf_input)
        layout.addRow(_("Barcode (Optional):"), barcode_input)
        layout.addRow(_("Quantity (Copies):"), self.qty_input)
        
        def fetch_info():
            isbn = self.isbn_input.text().strip()
            if isbn:
                info = fetch_book_by_isbn(isbn)
                if info:
                    self.title_input.setText(info.get("title", ""))
                    self.author_input.setText(info.get("authors", ""))
                    self.pub_input.setText(info.get("publishers", ""))
                else:
                    QMessageBox.information(dialog, _("Info"), _("Book not found."))
        
        fetch_btn.clicked.connect(fetch_info)
        
        save_btn = QPushButton(_("Save"))
        layout.addRow(save_btn)
        
        def save_book():
            title = self.title_input.text()
            author = self.author_input.text()
            pub = self.pub_input.text()
            isbn = self.isbn_input.text()
            cat = self.cat_input.currentText()
            shelf = self.shelf_input.currentText()
            qty = self.qty_input.value()
            bc_base = barcode_input.text().strip()
            
            import time
            base_time = int(time.time())
            
            success_count = 0
            for i in range(qty):
                if not bc_base:
                    bc = f"BK{base_time + i}"
                else:
                    if qty > 1:
                        bc = f"{bc_base}-{i+1}"
                    else:
                        bc = bc_base
                
                success, msg = self.db.add_book(
                    title_input.text(), author_input.text(), publisher_input.text(),
                    isbn_input.text(), category_input.text(), shelf_input.text(), bc
                )
                if success:
                    generate_barcode(bc)
                    success_count += 1
                else:
                    QMessageBox.critical(dialog, _("Error"), _("Copy {num} could not be added: {msg}").format(num=i+1, msg=msg))
                    
            if success_count > 0:
                QMessageBox.information(dialog, _("Success"), f"{success_count} adet kitap başarıyla eklendi.")
                dialog.accept()
                self.load_books()
                
        save_btn.clicked.connect(save_book)
        dialog.exec()

    def show_book_details(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, _("Warning"), _("Please select a book to view details."))
            return
            
        title = self.table.item(selected, 0).text()
        author = self.table.item(selected, 1).text()
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"{_('Copy Details')} - {title}")
        dialog.resize(800, 400)
        
        layout = QVBoxLayout(dialog)
        
        copy_table = QTableWidget()
        copy_table.setColumnCount(6)
        copy_table.setHorizontalHeaderLabels([_("Copy ID"), _("Barcode"), _("Status"), _("Student"), _("Borrow Date"), _("Due Date")])
        copy_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        copy_table.horizontalHeader().setStretchLastSection(True)
        copy_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        copy_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(copy_table)
        
        def load_copies():
            copies = self.db.get_book_copies(title, author)
            copy_table.setRowCount(0)
            for r_idx, c_data in enumerate(copies):
                copy_table.insertRow(r_idx)
                for c_idx in range(6):
                    copy_table.setItem(r_idx, c_idx, QTableWidgetItem(str(c_data[c_idx])))
        
        load_copies()
        
        btn_layout = QHBoxLayout()
        del_btn = QPushButton(_("Delete Selected Copy"))
        print_btn = QPushButton(_("Print Selected Barcode (PDF)"))
        
        if self.user_role != "Kütüphaneci":
            del_btn.setEnabled(False)
            
        btn_layout.addWidget(del_btn)
        btn_layout.addWidget(print_btn)
        layout.addLayout(btn_layout)
        
        def delete_copy():
            c_row = copy_table.currentRow()
            if c_row >= 0:
                book_id = copy_table.item(c_row, 0).text()
                bc = copy_table.item(c_row, 1).text()
                reply = QMessageBox.question(dialog, _("Confirm"), _("Are you sure you want to delete the copy with barcode {bc}?").format(bc=bc),
                                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.Yes:
                    self.db.delete_book(book_id)
                    load_copies()
                    self.load_books() # Arkaplandaki ana tabloyu güncelle
            else:
                QMessageBox.warning(dialog, _("Warning"), _("Please select a copy to delete."))
                
        def print_bc():
            c_rows = copy_table.selectionModel().selectedRows()
            if not c_rows:
                QMessageBox.warning(dialog, _("Warning"), _("Please select copies to print."))
                return
            
            if not os.path.exists("exports"):
                os.makedirs("exports")
                
            pdf_path = os.path.join("exports", "barkodlar.pdf")
            c = canvas.Canvas(pdf_path, pagesize=A4)
            width, height = A4
            
            x, y = 50, height - 100
            for idx in c_rows:
                barcode_txt = copy_table.item(idx.row(), 1).text()
                img_path = os.path.join("barcodes", f"{barcode_txt}.png")
                if os.path.exists(img_path):
                    c.drawString(x, y + 45, title[:20])
                    c.drawImage(img_path, x, y, width=150, height=40)
                    y -= 100
                    if y < 100:
                        c.showPage()
                        y = height - 100
                        
            c.save()
            QMessageBox.information(dialog, _("Success"), f"{_('Barcodes generated:')}\n{pdf_path}")
            
        del_btn.clicked.connect(delete_copy)
        print_btn.clicked.connect(print_bc)
        
        dialog.exec()
