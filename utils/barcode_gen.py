import barcode
from barcode.writer import ImageWriter
import os

def generate_barcode(barcode_text, output_dir="barcodes"):
    """
    Verilen metin için bir EAN13 veya Code128 barkod resmi oluşturur ve kaydeder.
    """
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # CODE128, alfanümerik destekler.
        Code128 = barcode.get_barcode_class('code128')
        # Metni barkoda çevir (png olarak)
        code = Code128(str(barcode_text), writer=ImageWriter())
        
        file_path = os.path.join(output_dir, str(barcode_text))
        saved_path = code.save(file_path)
        return True, saved_path
    except Exception as e:
        return False, str(e)
