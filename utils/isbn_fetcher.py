import requests

def fetch_book_by_isbn(isbn):
    """
    OpenLibrary API'sini kullanarak ISBN'e göre kitap bilgilerini çeker.
    Başarılı olursa sözlük (dict) döndürür, aksi halde None döndürür.
    """
    url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&format=json&jscmd=data"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            key = f"ISBN:{isbn}"
            if key in data:
                book_data = data[key]
                return {
                    "title": book_data.get("title", ""),
                    "authors": ", ".join([author["name"] for author in book_data.get("authors", [])]),
                    "publishers": ", ".join([pub["name"] for pub in book_data.get("publishers", [])]),
                    "cover_url": book_data.get("cover", {}).get("large", "")
                }
    except Exception as e:
        print(f"ISBN Sorgulama Hatası: {e}")
    return None
