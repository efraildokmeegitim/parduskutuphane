import os
import re

translations = {
    # main.py
    "Kütüphane Yönetim Sistemi": "Library Management System",
    "Giriş": "Login",
    "Hoş Geldiniz": "Welcome",
    "Kullanıcı Adı:": "Username:",
    "Şifre:": "Password:",
    "Hatalı Giriş": "Login Error",
    "Kullanıcı adı veya şifre yanlış!": "Invalid username or password!",
    "Gösterge Paneli": "Dashboard",
    "Kitap Yönetimi": "Book Management",
    "Üye Yönetimi": "Member Management",
    "Ödünç / İade İşlemleri": "Transactions",
    "Raporlar": "Reports",
    "Ayarlar": "Settings",
    
    # dashboard
    "Toplam Kitap (Kopya)": "Total Books (Copies)",
    "Toplam Üye": "Total Members",
    "Aktif Ödünç": "Active Borrows",
    "Kısayollar": "Shortcuts",
    "Yeni Kitap Ekle": "Add New Book",
    "Yeni Üye Ekle": "Add New Member",
    "Kitap Ödünç Ver": "Borrow Book",
    
    # books_tab
    "Kitap veya Yazar Ara...": "Search Book or Author...",
    "Tüm Kategoriler": "All Categories",
    "Roman": "Fiction",
    "Tarih": "History",
    "Bilim": "Science",
    "Edebiyat": "Literature",
    "Çocuk": "Children",
    "Tüm Durumlar": "All Statuses",
    "Rafta": "Available",
    "Ödünçte": "Borrowed",
    "Kitap Ekle": "Add Book",
    "Detayları / Kopyaları Yönet": "Manage Details / Copies",
    "Başlık": "Title",
    "Yazar": "Author",
    "Yayınevi": "Publisher",
    "Kategori": "Category",
    "Raf": "Shelf",
    "Toplam": "Total",
    "Kullanıcıda": "With User",
    "Barkod": "Barcode",
    "Durum": "Status",
    "Yeni Kitap Ekleme": "Add New Book",
    "İptal": "Cancel",
    "Kaydet": "Save",
    "Kitap başarıyla eklendi!": "Book added successfully!",
    "Başarılı": "Success",
    "Lütfen detaylarını görmek istediğiniz kitabı seçin.": "Please select a book to view details.",
    "Uyarı": "Warning",
    "Kopya Detayları - ": "Copy Details - ",
    "Kopya ID": "Copy ID",
    "Öğrenci": "Student",
    "Alış Tarihi": "Borrow Date",
    "Teslim Tarihi": "Due Date",
    "Seçili Kopyayı Sil": "Delete Selected Copy",
    "Seçili Barkodu Yazdır (PDF)": "Print Selected Barcode (PDF)",
    "Lütfen silinecek kopyayı seçin.": "Please select a copy to delete.",
    "Lütfen yazdırılacak kopyaları seçin.": "Please select copies to print.",
    "Barkodlar oluşturuldu:\\n": "Barcodes created:\\n",
    "olan kopyayı silmek istediğinize emin misiniz?": "are you sure you want to delete this copy?",
    "Barkodu": "Barcode",
    "Kopya Sayısı:": "Number of Copies:",
    "Onay": "Confirm",
    
    # members_tab
    "Öğrenci Adı, Soyadı veya No Ara...": "Search Student Name or No...",
    "Öğrenci Ekle": "Add Student",
    "Seçili Öğrenciyi Sil": "Delete Selected Student",
    "Excel'den İçe Aktar": "Import from Excel",
    "Öğrenci Dışa Aktar (Excel)": "Export Students (Excel)",
    "Ad": "First Name",
    "Soyad": "Last Name",
    "Sınıf": "Class",
    "Okul No": "School No",
    "Telefon": "Phone",
    "olan üyeyi silmek istediğinize emin misiniz?": "are you sure you want to delete this member?",
    "Yeni Öğrenci Ekle": "Add New Student",
    "Öğrenci başarıyla eklendi!": "Student added successfully!",
    "Lütfen silinecek öğrenciyi seçin.": "Please select a student to delete.",
    "Excel Dosyası Seç": "Select Excel File",
    "Excel Dosyaları (*.xlsx *.xls)": "Excel Files (*.xlsx *.xls)",
    "Hata": "Error",
    "dosyası okunamadı.": "could not be read.",
    "kişi başarıyla eklendi!": "people added successfully!",
    "Dışa Aktarma Başarılı": "Export Successful",
    "Öğrenci listesi dışa aktarıldı:": "Student list exported:",
    
    # transactions
    "Ödünç Ver": "Borrow",
    "İade Al": "Return",
    "Aktif İşlemler": "Active Transactions",
    "Geçmiş İşlemler": "Past Transactions",
    "İşlem ID": "Transaction ID",
    "Kitap Adı": "Book Title",
    "Öğrenci Ad": "Student First Name",
    "Öğrenci Soyad": "Student Last Name",
    "Veriliş Tarihi": "Borrow Date",
    "Son Tarih": "Due Date",
    "Gecikme": "Overdue",
    "Ceza": "Penalty",
    "gün": "days",
    "Kitap Barkodu:": "Book Barcode:",
    "Öğrenci No:": "Student No:",
    "Lütfen barkod ve öğrenci no giriniz.": "Please enter barcode and student no.",
    "Lütfen iade edilecek işlemi seçin.": "Please select a transaction to return.",
    "İade Tarihi:": "Return Date:",
    "İşlem başarıyla tamamlandı.": "Transaction completed successfully.",
    
    # settings
    "Gecikme Cezası Ayarları": "Overdue Penalty Settings",
    "Ceza Sistemi Aktif": "Penalty System Active",
    "Günlük Ceza Tutarı (₺):": "Daily Penalty Amount (₺):",
    "Uygulama Dili / Language": "Application Language",
    "Ayarları Kaydet": "Save Settings",
    "Ayarlar kaydedildi!": "Settings saved!",
    "Lütfen dil değişikliğinin aktif olması için uygulamayı yeniden başlatın.": "Please restart the application for language changes to take effect.",
    
    # reports
    "En Çok Okunan Kitaplar": "Most Read Books",
    "Envanter Özeti (Excel)": "Inventory Summary (Excel)",
    "Envanter dışa aktarıldı:": "Inventory exported:",
    "Rapor Dışa Aktarıldı": "Report Exported",
    
    # db_manager
    "Kitap bulunamadı.": "Book not found.",
    "Kitap şu anda ödünç verilmiş durumda.": "Book is currently borrowed.",
    "Kitap başarıyla ödünç verildi.": "Book borrowed successfully.",
    "Bu kitap için aktif bir ödünç alma işlemi bulunamadı.": "No active borrow transaction found for this book.",
    "Kitap başarıyla iade edildi.": "Book returned successfully.",
    
    # db states
    "Aktif": "Active",
    "İade Edildi": "Returned",
}

# Add special cases handling strings like f"..."
files_to_update = [
    "main.py",
    "gui/dashboard_tab.py",
    "gui/books_tab.py",
    "gui/members_tab.py",
    "gui/transactions_tab.py",
    "gui/settings_tab.py",
    "gui/reports_tab.py",
    "database/db_manager.py"
]

def refactor_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
        
    for tr, en in translations.items():
        # Replace occurrences inside strings (quotes)
        # We only want to replace exactly the string or wrap it.
        # It's safer to wrap it with _("...") in the code
        # Because we need to pass it to gettext.
        # Example: "Kütüphane Yönetim Sistemi" -> _("Library Management System")
        # Watch out for single/double quotes.
        
        # Simple exact replace if it's already in quotes.
        # This is a bit fragile with regex, let's do a direct replace.
        content = content.replace(f'"{tr}"', f'_("{en}")')
        content = content.replace(f"'{tr}'", f'_("{en}")')
        
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

for fp in files_to_update:
    refactor_file(fp)

# Generate PO file
po_content = ""
po_content += 'msgid ""\n'
po_content += 'msgstr ""\n'
po_content += '"MIME-Version: 1.0\\n"\n'
po_content += '"Content-Type: text/plain; charset=UTF-8\\n"\n'
po_content += '"Content-Transfer-Encoding: 8bit\\n"\n\n'

for tr, en in translations.items():
    po_content += f'msgid "{en}"\n'
    po_content += f'msgstr "{tr}"\n\n'

os.makedirs("locales/tr/LC_MESSAGES", exist_ok=True)
os.makedirs("locales/en/LC_MESSAGES", exist_ok=True)

with open("locales/tr/LC_MESSAGES/parduskutuphane.po", "w", encoding="utf-8") as f:
    f.write(po_content)
    
print("Refactoring complete. PO file generated.")
