import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class DBManager:
    def __init__(self, db_name="pardus_kutuphane.db"):
        import os
        import shutil
        from pathlib import Path
        
        data_dir = os.path.join(Path.home(), ".local", "share", "PardusKutuphane")
        os.makedirs(data_dir, exist_ok=True)
        self.db_name = os.path.join(data_dir, db_name)
        
        # Migrate existing db from current directory if needed
        old_db_path = os.path.abspath(db_name)
        if not os.path.exists(self.db_name) and os.path.exists(old_db_path):
            try:
                shutil.copy2(old_db_path, self.db_name)
            except Exception:
                pass
                
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Kitaplar Tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    publisher TEXT,
                    isbn TEXT,
                    category TEXT,
                    shelf TEXT,
                    barcode TEXT UNIQUE,
                    added_date TEXT,
                    status TEXT DEFAULT "Available"
                )
            ''')
            
            # Üyeler Tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    class_name TEXT,
                    school_no TEXT UNIQUE,
                    phone TEXT,
                    registered_date TEXT
                )
            ''')
            
            # Ödünç / İade İşlemleri Tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id INTEGER,
                    member_id INTEGER,
                    borrow_date TEXT,
                    due_date TEXT,
                    return_date TEXT,
                    status TEXT DEFAULT "Active",
                    FOREIGN KEY (book_id) REFERENCES books (id),
                    FOREIGN KEY (member_id) REFERENCES members (id)
                )
            ''')
            
            # Kullanıcılar (Giriş) Tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL
                )
            ''')
            
            # Ayarlar Tablosu
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS shelves (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            ''')
            
            # Kategorileri ve rafları mevcut kitaplardan çekerek başlangıç verilerini doldur
            cursor.execute('''
                INSERT OR IGNORE INTO categories (name) 
                SELECT DISTINCT category FROM books WHERE category IS NOT NULL AND category != ''
            ''')
            cursor.execute('''
                INSERT OR IGNORE INTO shelves (name) 
                SELECT DISTINCT shelf FROM books WHERE shelf IS NOT NULL AND shelf != ''
            ''')
            
            conn.commit()
            
            # Varsayılan Admin ve Ayarlar
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    ("admin", generate_password_hash("admin"), "Kütüphaneci")
                )
            
            cursor.execute("SELECT COUNT(*) FROM settings")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("penalty_enabled", "1"))
                cursor.execute("INSERT INTO settings (key, value) VALUES (?, ?)", ("penalty_fee", "1.0"))

            conn.commit()

    # --- Ayarlar ve Kullanıcı İşlemleri ---
    def get_setting(self, key):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM settings WHERE key=?", (key,))
            row = cursor.fetchone()
            return row[0] if row else None

    def delete_books_by_isbn(self, isbn):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''DELETE FROM books WHERE isbn = ?''', (isbn,))
            conn.commit()

    # --- Kategori ve Raf İşlemleri ---
    def get_all_categories(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM categories ORDER BY name")
            return [row[0] for row in cursor.fetchall()]

    def add_category(self, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO categories (name) VALUES (?)", (name,))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def update_category(self, old_name, new_name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE categories SET name=? WHERE name=?", (new_name, old_name))
                cursor.execute("UPDATE books SET category=? WHERE category=?", (new_name, old_name))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def delete_category(self, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM categories WHERE name=?", (name,))
            conn.commit()

    def get_all_shelves(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM shelves ORDER BY name")
            return [row[0] for row in cursor.fetchall()]

    def add_shelf(self, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO shelves (name) VALUES (?)", (name,))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def update_shelf(self, old_name, new_name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE shelves SET name=? WHERE name=?", (new_name, old_name))
                cursor.execute("UPDATE books SET shelf=? WHERE shelf=?", (new_name, old_name))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def delete_shelf(self, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM shelves WHERE name=?", (name,))
            conn.commit()


    def set_setting(self, key, value):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
            conn.commit()

    def authenticate(self, username, password):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash, role FROM users WHERE username=?", (username,))
            row = cursor.fetchone()
            if row and check_password_hash(row[0], password):
                return True, row[1]
            return False, None

    def add_user(self, username, password, role):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), role)
                )
                conn.commit()
                return True, "Kullanıcı eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu kullanıcı adı zaten mevcut."

    # --- Kitap İşlemleri ---
    def add_book(self, title, author, publisher, isbn, category, shelf, barcode):
        added_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO books (title, author, publisher, isbn, category, shelf, barcode, added_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (title, author, publisher, isbn, category, shelf, barcode, added_date))
                conn.commit()
                return True, "Kitap başarıyla eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu barkod ile kayıtlı başka bir kitap mevcut."
            except Exception as e:
                return False, str(e)

    def get_all_books(self, search_query=""):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if search_query:
                query = f"%{search_query}%"
                cursor.execute('''
                    SELECT * FROM books 
                    WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? OR barcode LIKE ?
                ''', (query, query, query, query))
            else:
                cursor.execute("SELECT * FROM books")
            return cursor.fetchall()

    def get_grouped_books(self, search_query="", cat_filter="All Categories", stat_filter="All Statuses"):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT title, author, publisher, isbn, category, shelf,
                       COUNT(barcode) as total_copies,
                       SUM(CASE WHEN status='Available' THEN 1 ELSE 0 END) as available_copies,
                       SUM(CASE WHEN status='Borrowed' THEN 1 ELSE 0 END) as borrowed_copies
                FROM books
                WHERE 1=1
            """
            params = []
            
            if search_query:
                sq = f"%{search_query}%"
                query += " AND (title LIKE ? OR author LIKE ? OR isbn LIKE ?)"
                params.extend([sq, sq, sq])
                
            if cat_filter != "All Categories":
                query += " AND category = ?"
                params.append(cat_filter)
                
            query += " GROUP BY title, author, publisher, isbn, category, shelf"
            
            if stat_filter == "Available":
                query += " HAVING available_copies > 0"
            elif stat_filter == "Borrowed":
                query += " HAVING borrowed_copies > 0"
                
            cursor.execute(query, params)
            return cursor.fetchall()

    def get_book_copies(self, title, author):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT b.id, b.barcode, b.status, 
                       IFNULL(m.first_name || ' ' || m.last_name, '') as student_name,
                       IFNULL(t.borrow_date, '') as borrow_date,
                       IFNULL(t.due_date, '') as due_date
                FROM books b
                LEFT JOIN transactions t ON b.id = t.book_id AND t.status = "Active"
                LEFT JOIN members m ON t.member_id = m.id
                WHERE b.title = ? AND b.author = ?
            """
            cursor.execute(query, (title, author))
            return cursor.fetchall()

    def get_copies_by_isbn(self, isbn):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT b.id, b.barcode, b.status, 
                       IFNULL(m.first_name || ' ' || m.last_name, '') as student_name,
                       IFNULL(t.borrow_date, '') as borrow_date,
                       IFNULL(t.due_date, '') as due_date
                FROM books b
                LEFT JOIN transactions t ON b.id = t.book_id AND t.status = "Active"
                LEFT JOIN members m ON t.member_id = m.id
                WHERE b.isbn = ?
            """
            cursor.execute(query, (isbn,))
            return cursor.fetchall()

    def delete_book(self, book_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM books WHERE id=?", (book_id,))
            conn.commit()

    def update_book_status(self, book_id, status):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE books SET status=? WHERE id=?", (status, book_id))
            conn.commit()

    # --- Üye İşlemleri ---
    def add_member(self, first_name, last_name, class_name, school_no, phone):
        registered_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO members (first_name, last_name, class_name, school_no, phone, registered_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (first_name, last_name, class_name, school_no, phone, registered_date))
                conn.commit()
                return True, "Öğrenci/Üye başarıyla eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu okul numarası ile kayıtlı bir öğrenci zaten var."
            except Exception as e:
                return False, str(e)

    def get_all_members(self, search_query=""):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if search_query:
                query = f"%{search_query}%"
                cursor.execute('''
                    SELECT * FROM members 
                    WHERE first_name LIKE ? OR last_name LIKE ? OR school_no LIKE ?
                ''', (query, query, query))
            else:
                cursor.execute("SELECT * FROM members")
            return cursor.fetchall()

    def delete_member(self, member_id):
         with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM members WHERE id=?", (member_id,))
            conn.commit()

    def update_member(self, member_id, first_name, last_name, class_name, school_no, phone):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    UPDATE members 
                    SET first_name=?, last_name=?, class_name=?, school_no=?, phone=?
                    WHERE id=?
                ''', (first_name, last_name, class_name, school_no, phone, member_id))
                conn.commit()
                return True, _("Member updated successfully.")
            except sqlite3.IntegrityError:
                return False, _("A member with this school number already exists.")
            except Exception as e:
                return False, str(e)

    def get_member_transactions(self, member_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.id, b.title, b.barcode, t.borrow_date, t.due_date, t.return_date, t.status 
                FROM transactions t
                JOIN books b ON t.book_id = b.id
                WHERE t.member_id=?
                ORDER BY t.id DESC
            ''', (member_id,))
            return cursor.fetchall()

    # --- Ödünç / İade İşlemleri ---
    def borrow_book(self, book_barcode, member_school_no, days=15):
        borrow_date = datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.now() + __import__('datetime').timedelta(days=days)).strftime("%Y-%m-%d")
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Kitabı bul
            cursor.execute("SELECT id, status FROM books WHERE barcode=?", (book_barcode,))
            book = cursor.fetchone()
            if not book:
                return False, _("Book not found.")
            if book[1] != "Available":
                return False, _("Book is currently borrowed.")
            book_id = book[0]
            
            # Üyeyi bul
            cursor.execute("SELECT id FROM members WHERE school_no=?", (member_school_no,))
            member = cursor.fetchone()
            if not member:
                return False, "Öğrenci bulunamadı."
            member_id = member[0]
            
            # İşlemi kaydet
            cursor.execute('''
                INSERT INTO transactions (book_id, member_id, borrow_date, due_date, status)
                VALUES (?, ?, ?, ?, "Active")
            ''', (book_id, member_id, borrow_date, due_date))
            
            # Kitap durumunu güncelle
            cursor.execute("UPDATE books SET status='Borrowed' WHERE id=?", (book_id,))
            conn.commit()
            return True, _("Book borrowed successfully.")

    def return_book(self, book_barcode):
        return_date = datetime.now().strftime("%Y-%m-%d")
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Kitabı bul
            cursor.execute("SELECT id FROM books WHERE barcode=?", (book_barcode,))
            book = cursor.fetchone()
            if not book:
                return False, _("Book not found.")
            book_id = book[0]
            
            # Aktif işlemi bul
            cursor.execute("SELECT id FROM transactions WHERE book_id=? AND status='Active'", (book_id,))
            transaction = cursor.fetchone()
            if not transaction:
                return False, _("No active borrow transaction found for this book.")
            transaction_id = transaction[0]
            
            # İşlemi kapat
            cursor.execute("UPDATE transactions SET return_date=?, status='Returned' WHERE id=?", (return_date, transaction_id))
            
            # Kitabı Available yap
            cursor.execute("UPDATE books SET status='Available' WHERE id=?", (book_id,))
            conn.commit()
            return True, _("Book returned successfully.")

    def get_active_transactions(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT t.id, b.title, b.barcode, m.first_name, m.last_name, m.school_no, t.borrow_date, t.due_date 
                FROM transactions t
                JOIN books b ON t.book_id = b.id
                JOIN members m ON t.member_id = m.id
                WHERE t.status = "Active"
            ''')
            return cursor.fetchall()

    def get_overdue_transactions(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT b.title, b.barcode, m.first_name, m.last_name, m.school_no, t.due_date 
                FROM transactions t
                JOIN books b ON t.book_id = b.id
                JOIN members m ON t.member_id = m.id
                WHERE t.status = "Active" AND t.due_date < date('now')
                ORDER BY t.due_date ASC
            ''')
            return cursor.fetchall()
            
    def get_statistics(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM books")
            total_books = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM members")
            total_members = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM transactions WHERE status='Active'")
            active_borrows = cursor.fetchone()[0]
            
            return {
                "total_books": total_books,
                "total_members": total_members,
                "active_borrows": active_borrows
            }
