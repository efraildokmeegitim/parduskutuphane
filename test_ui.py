import sys
from PyQt6.QtWidgets import QApplication
from gui.main_window import MainWindow

app = QApplication(sys.argv)
window = MainWindow()
books_count = window.books_tab.table.rowCount()
members_count = window.members_tab.table.rowCount()
transactions_count = window.transactions_tab.table.rowCount()

print(f"UI Books Row Count: {books_count}")
print(f"UI Members Row Count: {members_count}")
print(f"UI Transactions Row Count: {transactions_count}")

app.quit()
