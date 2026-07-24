import sqlite3
from database.db_manager import DBManager
import time
from datetime import datetime, timedelta

def run_seed():
    db = DBManager()
    
    # 1. Add some Members
    members = [
        ("Ahmet", "Yılmaz", "9A", "101", "555-0001"),
        ("Ayşe", "Kaya", "9B", "102", "555-0002"),
        ("Mehmet", "Demir", "10A", "103", "555-0003"),
        ("Fatma", "Şahin", "10C", "104", "555-0004"),
    ]
    for m in members:
        try:
            db.add_member(*m)
        except Exception as e:
            pass

    # 2. Add some Books (Multiple copies)
    books = [
        ("Harry Potter ve Felsefe Taşı", "J.K. Rowling", "YKY", "9789750802942", "Roman", "A1", 3, "HP1"),
        ("Sefiller", "Victor Hugo", "İş Bankası", "9789754589023", "Roman", "B2", 2, "SEF"),
        ("Nutuk", "Mustafa Kemal Atatürk", "İş Bankası", "9789944888349", "Tarih", "T1", 1, "NUTUK"),
        ("Suç ve Ceza", "Fyodor Dostoyevski", "İş Bankası", "9789754589000", "Roman", "C1", 2, "SUC"),
    ]
    
    for b in books:
        title, author, pub, isbn, cat, shelf, qty, base_bc = b
        for i in range(qty):
            bc = f"{base_bc}-{i+1}" if qty > 1 else base_bc
            try:
                db.add_book(title, author, pub, isbn, cat, shelf, bc)
            except Exception as e:
                pass
                
    # 3. Add some Transactions
    conn = sqlite3.connect(db.db_name)
    cursor = conn.cursor()
    
    today = datetime.now()
    overdue_date = today - timedelta(days=5) 
    borrowed_overdue = overdue_date - timedelta(days=14)
    
    normal_borrow = today - timedelta(days=2) 
    normal_due = normal_borrow + timedelta(days=14)
    
    past_borrow = today - timedelta(days=30)
    past_due = past_borrow + timedelta(days=14)
    past_return = past_borrow + timedelta(days=5)
    
    def get_ids(barcode, school_no):
        cursor.execute("SELECT id FROM books WHERE barcode=?", (barcode,))
        b_id = cursor.fetchone()
        cursor.execute("SELECT id FROM members WHERE school_no=?", (school_no,))
        m_id = cursor.fetchone()
        return (b_id[0] if b_id else None, m_id[0] if m_id else None)
        
    # Overdue
    b_id, m_id = get_ids("HP1-1", "101")
    if b_id and m_id:
        cursor.execute("""
            INSERT INTO transactions (book_id, member_id, borrow_date, due_date, return_date, status)
            VALUES (?, ?, ?, ?, NULL, 'Aktif')
        """, (b_id, m_id, borrowed_overdue.strftime("%Y-%m-%d"), overdue_date.strftime("%Y-%m-%d")))
        cursor.execute("UPDATE books SET status = 'Ödünçte' WHERE id = ?", (b_id,))
    
    # Normal
    b_id, m_id = get_ids("SEF-1", "102")
    if b_id and m_id:
        cursor.execute("""
            INSERT INTO transactions (book_id, member_id, borrow_date, due_date, return_date, status)
            VALUES (?, ?, ?, ?, NULL, 'Aktif')
        """, (b_id, m_id, normal_borrow.strftime("%Y-%m-%d"), normal_due.strftime("%Y-%m-%d")))
        cursor.execute("UPDATE books SET status = 'Ödünçte' WHERE id = ?", (b_id,))
    
    # Returned
    b_id, m_id = get_ids("NUTUK", "103")
    if b_id and m_id:
        cursor.execute("""
            INSERT INTO transactions (book_id, member_id, borrow_date, due_date, return_date, status)
            VALUES (?, ?, ?, ?, ?, 'İade Edildi')
        """, (b_id, m_id, past_borrow.strftime("%Y-%m-%d"), past_due.strftime("%Y-%m-%d"), past_return.strftime("%Y-%m-%d")))
    
    conn.commit()
    conn.close()
    
    print("Örnek veriler başarıyla eklendi!")

if __name__ == "__main__":
    run_seed()
