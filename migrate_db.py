from database.db_manager import DBManager

db = DBManager()
with db.get_connection() as conn:
    c = conn.cursor()
    c.execute("UPDATE books SET status='Rafta' WHERE status='Available'")
    c.execute("UPDATE books SET status='Ödünçte' WHERE status='Borrowed'")
    c.execute("UPDATE transactions SET status='Aktif' WHERE status='Active'")
    c.execute("UPDATE transactions SET status='İade Edildi' WHERE status='Returned'")
    conn.commit()
    print("Migration successful.")
