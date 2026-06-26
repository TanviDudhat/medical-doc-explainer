import pytesseract
from PIL import Image
import pdfplumber
import os
import platform

# Set tesseract path — works on both Windows and Linux
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# On Linux (HuggingFace) tesseract is installed via packages and found automatically


def extract_text_from_image_pytesseract(image_path):
    """Extract text using pytesseract — works well for printed text"""
    try:
        image = Image.open(image_path)
        text = pytesseract.image_to_string(image)
        return text.strip() if text.strip() else None
    except Exception:
        return None


def extract_text_from_image_easyocr(image_path):
    """Extract text using EasyOCR — works for handwritten text"""
    try:
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False)
        results = reader.readtext(image_path)
        text = "\n".join([res[1] for res in results])
        return text.strip() if text.strip() else None
    except Exception as e:
        print(f"EasyOCR error: {e}")
        return None


def is_text_quality_good(text):
    """
    Checks if extracted text is good quality.
    Returns False if text looks garbled or too short.
    """
    if not text or len(text.strip()) < 50:
        return False

    words = text.split()
    if len(words) == 0:
        return False

    readable = sum(1 for w in words if w.isalpha() and len(w) > 2)
    readability_ratio = readable / len(words)

    garbage_chars = sum(1 for c in text if c in "~@#$%^&*[]{}|<>\\")
    garbage_ratio = garbage_chars / len(text)

    if garbage_ratio > 0.15:
        return False
    if readability_ratio < 0.5:
        return False

    return True


def extract_text_from_image(image_path):
    """
    Smart OCR — tries pytesseract first.
    If quality is poor (likely handwritten), falls back to EasyOCR.
    """
    text = extract_text_from_image_pytesseract(image_path)

    if is_text_quality_good(text):
        return text, None

    print("Pytesseract quality low — trying EasyOCR...")
    easy_text = extract_text_from_image_easyocr(image_path)
    if easy_text:
        return easy_text, None

    if text:
        return text, None
    return None, "Could not extract text from this image. Please ensure the image is clear."


def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file"""
    try:
        full_text = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
        if full_text.strip() == "":
            return None, "No text could be extracted from this PDF."
        return full_text.strip(), None
    except Exception as e:
        return None, f"Error reading PDF: {str(e)}"


def extract_text(file_path):
    """Main function — detects file type and extracts text accordingly"""
    ext = os.path.splitext(file_path)[1].lower()
    if ext in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]:
        return extract_text_from_image(file_path)
    elif ext == ".pdf":
        return extract_text_from_pdf(file_path)
    else:
        return None, "Unsupported file type. Please upload an image or PDF."