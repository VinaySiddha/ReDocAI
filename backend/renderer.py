# backend/renderer.py
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image
import math

PAGE_W, PAGE_H = A4

def render_pdf_pages(all_pages_data, out_pdf: str):
    """
    Renders pages from extracted JSON using approximate mapping from image coords to PDF coords.
    This aims for pixel-approximate layout by scaling the original page image to PDF page size and
    drawing new text/images into mapped bounding boxes.
    """
    c = canvas.Canvas(out_pdf, pagesize=A4)

    for page in all_pages_data:
        img_path = page["image"]
        pil = Image.open(img_path)
        img_w, img_h = pil.size

        scale = min(PAGE_W / img_w, PAGE_H / img_h)
        x_offset = (PAGE_W - img_w*scale) / 2
        y_offset = (PAGE_H - img_h*scale) / 2

        # Optional: draw background original image for reference
        # c.drawImage(img_path, x_offset, y_offset, width=img_w*scale, height=img_h*scale)

        for blk in page["blocks"]:
            x, y, w, h = blk["bbox"]
            pdf_x = x*scale + x_offset
            pdf_y_top = PAGE_H - (y*scale + y_offset)
            pdf_y = pdf_y_top - h*scale
            est_font = max(7, int(h*scale*0.6))
            c.setFont("Helvetica", est_font)
            text = blk.get("new_text", "")
            # naive wrapping
            max_chars = max(20, int((w*scale)/(est_font*0.55)))
            words = text.split()
            lines = []
            cur = []
            cur_len = 0
            for wrd in words:
                if cur_len + len(wrd) + 1 > max_chars:
                    lines.append(" ".join(cur))
                    cur = [wrd]
                    cur_len = len(wrd)+1
                else:
                    cur.append(wrd)
                    cur_len += len(wrd)+1
            if cur:
                lines.append(" ".join(cur))
            line_h = est_font * 1.1
            cursor = pdf_y_top - est_font
            for ln in lines:
                if cursor < pdf_y:
                    break
                c.drawString(pdf_x, cursor, ln)
                cursor -= line_h

        # draw generated images
        for gi in page.get("generated_images", []):
            try:
                # find the best figure bbox to put it in: naive: place at bottom quarter
                # In real pipeline we'd map to original figure bbox
                img_box_x = x_offset + 50
                img_box_y = y_offset + 50
                box_w = PAGE_W - 100
                box_h = (PAGE_H - 100) * 0.25
                c.drawImage(ImageReader(gi), img_box_x, img_box_y, width=box_w, height=box_h)
            except Exception as e:
                print("failed to draw generated image:", e)

        c.showPage()
    c.save()
