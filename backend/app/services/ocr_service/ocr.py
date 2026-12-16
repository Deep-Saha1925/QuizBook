import cv2
import numpy as np
import pymupdf
import pytesseract
from pytesseract import Output

from app.core.config import get_settings

pytesseract.pytesseract.tesseract_cmd = get_settings().tesseract_cmd

MIN_TEXT_CHARS = 50  # fewer characters than this on a PDF page -> treat as scanned

def _ocr_array(img: np.ndarray) -> tuple[str, float]:
    """Preprocess one image and return (text, average confidence)."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    data = pytesseract.image_to_data(binary, output_type=Output.DICT)
    confs = [float(c) for w, c in zip(data["text"], data["conf"]) if w.strip() and float(c) >= 0]
    avg = sum(confs) / len(confs) if confs else 0.0
    return pytesseract.image_to_string(binary).strip(), avg


def extract_pages(path: str, file_type: str) -> list[tuple[str, float | None]]:
    """Return one (text, confidence) pair per page. Confidence is None for direct PDF text."""
    if file_type == "image":
        img = cv2.imread(path)
        if img is None:
            raise ValueError("Could not read the image")
        return [_ocr_array(img)]

    pages: list[tuple[str, float | None]] = []
    with pymupdf.open(path) as pdf:
        for page in pdf:
            text = page.get_text().strip()
            if len(text) >= MIN_TEXT_CHARS:
                pages.append((text, None))
            else:  # scanned page: render to a grayscale image, then OCR
                pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY)
                img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
                pages.append(_ocr_array(img))
    return pages