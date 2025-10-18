# backend/pipeline.py
import os
from pathlib import Path
import json
from typing import List
from layout_extract import extract_layout_from_image, convert_pdf_to_images
from ocr_utils import ocr_image_crop_blocks
from rewrite import rewrite_block
from image_gen import generate_image_for_caption
from renderer import render_pdf_pages

OUT_ROOT = Path("outputs")
OUT_ROOT.mkdir(exist_ok=True)

def process_document(file_path: str, job_id: str):
    """
    Orchestrates multi-page processing:
     - convert PDF -> images (if PDF)
     - for each page: layout extraction, OCR, rewrite, image gen
     - render final PDF
    """
    job_dir = OUT_ROOT / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    # Convert (if PDF) -> list of image paths
    pages = convert_pdf_to_images(file_path, out_dir=job_dir)

    all_pages_data = []
    for pno, img_path in enumerate(pages, start=1):
        layout = extract_layout_from_image(img_path)  # returns list of blocks with bbox & type
        ocr_blocks = ocr_image_crop_blocks(img_path, layout)  # returns blocks with text & bbox
        # rewrite each block
        rewritten_blocks = []
        prev_heading = None
        for blk in ocr_blocks:
            role = blk.get("role", "paragraph")
            text = blk.get("text", "")
            new_text = rewrite_block(original_text=text, role=role, prev_heading=prev_heading, new_topic=os.getenv("TARGET_TOPIC","An overview of modern AI systems"), style_guide=os.getenv("STYLE_PRIMER",""))
            rewritten_blocks.append({**blk, "new_text": new_text})
            # simple heading heuristic:
            if role == "heading" or (len(text.split()) <= 8 and text.isupper()):
                prev_heading = new_text
        # image generation for figure blocks
        generated_images = []
        for fig_idx, fig in enumerate([b for b in layout if b.get("type","").lower()=="figure"]):
            # find caption from nearby ocr_blocks
            caption = next((b["text"] for b in ocr_blocks if abs(b["bbox"][1] - (fig["bbox"][1]+fig["bbox"][3])) < 150), None)
            caption = caption or f"Illustration for {os.getenv('TARGET_TOPIC','topic')}"
            out_img = job_dir / f"page{pno}_fig{fig_idx+1}.png"
            generate_image_for_caption(caption, style_hint=None, out_path=str(out_img))
            generated_images.append(str(out_img))
        page_data = {
            "page": pno,
            "image": str(img_path),
            "layout": layout,
            "blocks": rewritten_blocks,
            "generated_images": generated_images
        }
        (job_dir / f"page_{pno}.json").write_text(json.dumps(page_data, ensure_ascii=False, indent=2))
        all_pages_data.append(page_data)

    # Render final PDF
    out_pdf = job_dir / f"{job_id}_regenerated.pdf"
    render_pdf_pages(all_pages_data, out_pdf=str(out_pdf))
    return {"out_dir": str(job_dir), "pdf": str(out_pdf)}
