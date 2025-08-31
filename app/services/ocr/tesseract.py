
from app.services.ocr import OCRService
import pytesseract
from PIL import Image
import io

class TesseractOCRService(OCRService):
    def extract_text(self, image_bytes: bytes) -> str:
        try:
            image = Image.open(io.BytesIO(image_bytes))
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error with Tesseract OCR: {e}")
            return ""
