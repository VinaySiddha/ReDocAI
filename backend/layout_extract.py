# layout_extract.py
from PIL import Image
import pytesseract
import cv2
import numpy as np
from pathlib import Path

def convert_pdf_to_images(pdf_path: str, out_dir: Path):
    """Converts PDF to images using PyMuPDF (no poppler needed). If image, just returns a list with it."""
    import fitz  # PyMuPDF
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pages = []

    if Path(pdf_path).suffix.lower() == ".pdf":
        # Use PyMuPDF instead of pdf2image (no poppler dependency)
        pdf_doc = fitz.open(str(pdf_path))
        for page_num in range(len(pdf_doc)):
            page = pdf_doc[page_num]
            # Convert to image with 200 DPI equivalent
            mat = fitz.Matrix(200/72, 200/72)  # 200 DPI scaling
            pix = page.get_pixmap(matrix=mat)
            out_file = out_dir / f"page_{page_num + 1}.png"
            pix.save(str(out_file))
            pages.append(str(out_file))
        pdf_doc.close()
    else:
        # single image - copy to output directory
        out_file = out_dir / Path(pdf_path).name
        if not out_file.exists():
            import shutil
            shutil.copy2(pdf_path, out_file)
        pages.append(str(out_file))
    return pages


def extract_layout_from_image(image_path: str):
    """
    Simple block detection using OpenCV and Tesseract.
    Returns blocks with type and bbox.
    """
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Threshold to get text regions
    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Dilate to merge text into blocks
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    dilated = cv2.dilate(thresh, kernel, iterations=2)

    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    blocks = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        block_img = img[y:y+h, x:x+w]
        text = pytesseract.image_to_string(block_img).strip()
        role = "paragraph"
        if text:
            # simple heading heuristic: short & mostly uppercase
            if len(text.split()) <= 8 and sum(1 for ch in text if ch.isupper())/max(1,len(text)) > 0.5:
                role = "heading"
            # table detection: look for many horizontal/vertical lines
            edges = cv2.Canny(cv2.cvtColor(block_img, cv2.COLOR_BGR2GRAY), 50, 150)
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=w//2, maxLineGap=5)
            if lines is not None and len(lines) > 4:
                role = "table"
        blocks.append({"type": role, "bbox": [x, y, w, h]})
    # sort by top-left y
    blocks = sorted(blocks, key=lambda b: b["bbox"][1])
    return blocks
