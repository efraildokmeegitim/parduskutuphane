from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout,
    QTableWidget, QHeaderView, QTableWidgetItem
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from database.db_manager import DBManager

class DashboardTab(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Başlık
        title_label = QLabel(_("Library Statistics"))
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title_label)
        
        # İstatistik Kartları (Grid)
        grid_layout = QGridLayout()
        
        frame1, self.total_books_label = self.create_stat_card(_("Total Books"), "0")
        frame2, self.total_members_label = self.create_stat_card(_("Total Members"), "0")
        frame3, self.active_borrows_label = self.create_stat_card(_("Active Borrows"), "0")
        
        grid_layout.addWidget(frame1, 0, 0)
        grid_layout.addWidget(frame2, 0, 1)
        grid_layout.addWidget(frame3, 0, 2)
        
        layout.addLayout(grid_layout)
        
        # Overdue Books Table
        overdue_label = QLabel(_("Overdue Books"))
        overdue_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-top: 15px; margin-bottom: 10px; color: #dc3545;")
        layout.addWidget(overdue_label)
        
        self.overdue_table = QTableWidget()
        self.overdue_table.setColumnCount(6)
        self.overdue_table.setHorizontalHeaderLabels([_("Title"), _("Barcode"), _("First Name"), _("Last Name"), _("School No"), _("Due Date")])
        self.overdue_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.overdue_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.overdue_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.overdue_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.overdue_table.setStyleSheet("QTableWidget { border: 1px solid #dee2e6; border-radius: 8px; }")
        layout.addWidget(self.overdue_table)
        
        self.setLayout(layout)
        
        self.refresh_stats()

    def create_stat_card(self, title, initial_value):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                border-radius: 12px;
                padding: 25px;
                margin: 15px;
            }
            QFrame:hover {
                border: 1px solid #86b7fe;
                background-color: #f8f9fa;
            }
        """)
        vbox = QVBoxLayout()
        vbox.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 16px; color: #6c757d; font-weight: 500;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        val_lbl = QLabel(initial_value)
        val_lbl.setStyleSheet("font-size: 48px; font-weight: bold; color: #0d6efd;")
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        vbox.addWidget(title_lbl)
        vbox.addWidget(val_lbl)
        frame.setLayout(vbox)
        
        return frame, val_lbl

    def refresh_stats(self):
        stats = self.db.get_statistics()
        self.total_books_label.setText(str(stats["total_books"]))
        self.total_members_label.setText(str(stats["total_members"]))
        self.active_borrows_label.setText(str(stats["active_borrows"]))
        
        # Load overdue transactions
        overdue_records = self.db.get_overdue_transactions()
        self.overdue_table.setRowCount(0)
        for r_idx, rec in enumerate(overdue_records):
            self.overdue_table.insertRow(r_idx)
            for c_idx in range(6):
                val = rec[c_idx]
                item = QTableWidgetItem(str(val) if val else "")
                item.setBackground(QColor("#f8d7da"))
                item.setForeground(QColor("#842029"))
                self.overdue_table.setItem(r_idx, c_idx, item)
