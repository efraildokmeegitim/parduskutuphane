from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QHBoxLayout, QMessageBox
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from database.db_manager import DBManager
import os
import openpyxl

class ReportsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DBManager()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Grafik Alanı
        self.figure, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # Butonlar
        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton(_("Refresh Chart"))
        refresh_btn.clicked.connect(self.plot_most_read)
        btn_layout.addWidget(refresh_btn)
        
        export_btn = QPushButton(_("Export Inventory to Excel"))
        export_btn.clicked.connect(self.export_to_excel)
        btn_layout.addWidget(export_btn)
        
        layout.addLayout(btn_layout)
        self.plot_most_read()

    def plot_most_read(self):
        self.ax.clear()
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            # En çok ödünç alınan 5 kitap
            cursor.execute('''
                SELECT b.title, COUNT(t.id) as borrow_count 
                FROM transactions t
                JOIN books b ON t.book_id = b.id
                GROUP BY b.id
                ORDER BY borrow_count DESC
                LIMIT 5
            ''')
            data = cursor.fetchall()
            
        if data:
            titles = [d[0][:15] + '...' if len(d[0])>15 else d[0] for d in data]
            counts = [d[1] for d in data]
            
            self.ax.bar(titles, counts, color='#0d6efd')
            self.ax.set_title('En Çok Okunan 5 Kitap')
            self.ax.set_ylabel('Ödünç Sayısı')
            self.ax.tick_params(axis='x', rotation=45)
            self.figure.tight_layout()
            self.canvas.draw()
        else:
            self.ax.text(0.5, 0.5, 'Henüz yeterli veri yok.', ha='center', va='center')
            self.canvas.draw()

    def export_to_excel(self):
        books = self.db.get_all_books()
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = _("Inventory")
        
        headers = ["ID", _("Title"), _("Author"), _("Publisher"), "ISBN", _("Category"), _("Shelf"), _("Barcode"), _("Acquisition Date"), _("Status")]
        ws.append(headers)
        
        for book in books:
            ws.append(book)
            
        if not os.path.exists("exports"):
            os.makedirs("exports")
        
        filepath = os.path.join("exports", "envanter.xlsx")
        wb.save(filepath)
        QMessageBox.information(self, _("Success"), f"Envanter dışa aktarıldı: {filepath}")
