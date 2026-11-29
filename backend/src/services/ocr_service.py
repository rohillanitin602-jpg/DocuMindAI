import io
import logging

logger = logging.getLogger(__name__)


def ocr_image_bytes(data: bytes) -> str:
    try:
        import pytesseract
        from PIL import Image

        return pytesseract.image_to_string(Image.open(io.BytesIO(data)))
    except Exception as e:  # tesseract binary missing, etc.
        logger.warning("OCR failed: %s", e)
        return ""


def ocr_image_file(path: str) -> str:
    with open(path, "rb") as f:
        return ocr_image_bytes(f.read())
