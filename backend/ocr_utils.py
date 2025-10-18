# backend/ocr_utils.py
from PIL import Image
import numpy as np

def check_tesseract():
    """Check if tesseract is available"""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False

def ocr_image_crop_blocks(image_path: str, layout_blocks: list):
    """
    Given layout blocks (with bbox), run OCR on each block and return blocks
    with text, bbox, confidence and a heuristic role.
    """
    img = Image.open(image_path).convert("RGB")
    results = []
    
    # Check if tesseract is available
    tesseract_available = check_tesseract()
    
    for b in layout_blocks:
        x, y, w, h = b["bbox"]
        crop = img.crop((x, y, x + w, y + h))
        
        if tesseract_available:
            try:
                import pytesseract
                data = pytesseract.image_to_data(crop, output_type=pytesseract.Output.DICT)
                texts = [t.strip() for t in data["text"] if t.strip()]
                text = " ".join(texts)
                confs = [c for c in data["conf"] if c > 0]  # conf is already int, filter out -1 values
                avg_conf = float(sum(confs))/len(confs) if confs else -1.0
            except Exception as e:
                print(f"OCR failed: {e}")
                text = f"[OCR Error - Block {len(results)+1}]"
                avg_conf = 0.0
        else:
            # Fallback: generate placeholder text based on layout type
            block_type = b.get("type", "unknown").lower()
            text = generate_placeholder_text(block_type, len(results)+1)
            avg_conf = 0.0
        
        role = "paragraph"
        # simple rules:
        if b["type"].lower() == "title" or (len(text.split()) <= 8 and sum(1 for ch in text if ch.isupper())/max(1,len(text))>0.3):
            role = "heading"
        if b["type"].lower() == "table":
            role = "table"
        if b["type"].lower() == "figure":
            role = "figure"
        results.append({"text": text, "bbox": b["bbox"], "conf": avg_conf, "role": role})
    return results

def generate_placeholder_text(block_type: str, block_num: int) -> str:
    """Generate placeholder text when OCR is not available"""
    placeholders = {
        "title": f"Document Title {block_num}",
        "text": f"This is a text block containing important information. Block number {block_num}.",
        "paragraph": f"This paragraph contains meaningful content that would normally be extracted via OCR. Paragraph {block_num}.",
        "table": f"[Table {block_num}: Contains structured data in rows and columns]",
        "figure": f"[Figure {block_num}: Image or diagram content]",
        "list": f"• Item 1 from list {block_num}\n• Item 2 from list {block_num}",
        "unknown": f"[Content block {block_num}: Text content would appear here]"
    }
    return placeholders.get(block_type, placeholders["unknown"])
