
from app.services.ocr import OCRService
from google.cloud import vision
import os

class GoogleVisionOCRService(OCRService):
    def __init__(self):
        # Assumes GOOGLE_APPLICATION_CREDENTIALS is set in the environment
        self.client = vision.ImageAnnotatorClient()

    def extract_text(self, image_bytes: bytes) -> str:
        image = vision.Image(content=image_bytes)
        response = self.client.text_detection(image=image)
        texts = response.text_annotations
        return texts[0].description if texts else ""
