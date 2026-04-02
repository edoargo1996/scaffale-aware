from __future__ import annotations

from pathlib import Path
from PIL import Image
import pytesseract


def extract_text_from_image(image_path: Path) -> str:
    """
    OCR locale usando Tesseract (zero costi API).
    """
    image = Image.open(image_path)
    return pytesseract.image_to_string(image, lang="ita+eng")


def extract_text_safe(image_path: Path) -> str:
    """
    Fallback robusto: se OCR non disponibile, restituisce stringa vuota.
    """
    try:
        return extract_text_from_image(image_path)
    except Exception:
        return ""
