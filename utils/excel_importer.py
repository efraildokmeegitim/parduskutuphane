import openpyxl

def import_students_from_excel(file_path):
    """
    Excel dosyasından öğrencileri okur ve bir liste içinde döndürür.
    Beklenen sütunlar (A'dan E'ye): Ad, Soyad, Sınıf, Okul No, Telefon
    """
    students = []
    try:
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        sheet = workbook.active
        
        # İlk satırı başlık varsayarak 2. satırdan okumaya başla
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if row[0]: # Ad sütunu boş değilse
                students.append({
                    "first_name": str(row[0]).strip() if row[0] else "",
                    "last_name": str(row[1]).strip() if len(row)>1 and row[1] else "",
                    "class_name": str(row[2]).strip() if len(row)>2 and row[2] else "",
                    "school_no": str(row[3]).strip() if len(row)>3 and row[3] else "",
                    "phone": str(row[4]).strip() if len(row)>4 and row[4] else ""
                })
        return True, students
    except Exception as e:
        return False, str(e)
