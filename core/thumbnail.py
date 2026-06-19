# core/thumbnail.py
# Creates small preview image (thumbnail) of PDF

import os
import pymupdf   # This is PyMuPDF library

THUMBNAIL_DIR = os.path.join("storage", "thumbnails")

class ThumbnailGenerator:
    
    def generate_thumbnail(self, pdf_path):
        """Create thumbnail from first page of PDF"""
        os.makedirs(THUMBNAIL_DIR, exist_ok=True)
        
        doc = pymupdf.open(pdf_path)
        page = doc.load_page(0)           # First page
        pix = page.get_pixmap()           # Convert to image
        
        # Create thumbnail filename
        base_name = os.path.basename(pdf_path).replace(".pdf", ".png")
        thumb_path = os.path.join(THUMBNAIL_DIR, base_name)
        
        pix.save(thumb_path)
        doc.close()
        
        return thumb_path

    def get_total_pages(self, pdf_path):
        """Count how many pages in PDF"""
        doc = pymupdf.open(pdf_path)
        total = len(doc)
        doc.close()
        return total