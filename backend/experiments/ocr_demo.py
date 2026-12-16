import cv2
import pytesseract
from pytesseract import Output

# Tell pytesseract where the Tesseract program lives
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

IMAGE_PATH = "experiments/sample.jpg"


def ocr_with_confidence(image):
    """Run OCR and return (text, average word confidence 0-100)."""
    data = pytesseract.image_to_data(image, output_type=Output.DICT)
    words = [
        (w, float(c))
        for w, c in zip(data["text"], data["conf"])
        if w.strip() and float(c) >= 0
    ]
    avg = sum(c for _, c in words) / len(words) if words else 0.0
    text = pytesseract.image_to_string(image)
    return text, avg


original = cv2.imread(IMAGE_PATH)
if original is None:
    raise SystemExit(f"Could not read {IMAGE_PATH}. Check the path and file name.")

# 1) OCR on the untouched image
text_raw, conf_raw = ocr_with_confidence(original)

# 2) Preprocess: grayscale, light blur to reduce noise, then Otsu threshold
gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
blurred = cv2.GaussianBlur(gray, (3, 3), 0)
_, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
text_clean, conf_clean = ocr_with_confidence(binary)

print(f"Original image   -> average confidence: {conf_raw:.1f}")
print(f"Preprocessed     -> average confidence: {conf_clean:.1f}")
print("\n----- Extracted text (better run) -----\n")
print(text_clean if conf_clean >= conf_raw else text_raw)