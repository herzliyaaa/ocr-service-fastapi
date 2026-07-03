import cv2
import numpy as np
from paddleocr import PaddleOCR

from app.core.config import settings


class OCRService:
    def __init__(self, lang: str | None = None):
        self._ocr = PaddleOCR(lang=lang or settings.ocr_lang)

    def predict(self, image_bytes: bytes):
        np_arr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        return self._ocr.predict(image)


ocr_service = OCRService()