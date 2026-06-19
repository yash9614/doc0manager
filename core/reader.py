# core/reader.py
# Converts PDF pages into images for easy reading

import pymupdf
import os

class PDFReader:
    
    def convert_pdf_to_images(self, pdf_path):
        """Convert all PDF pages into PNG images"""
        
        doc = pymupdf.open(pdf_path)
        
        # Create folder name from PDF filename
        folder_name = os.path.basename(pdf_path).replace(".pdf", "")
        output_dir = os.path.join("storage", "pdfs", folder_name)
        
        os.makedirs(output_dir, exist_ok=True)

        for i in range(len(doc)):
            page = doc.load_page(i)
            # Higher quality image
            pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
            
            img_path = os.path.join(output_dir, f"page_{i}.png")
            pix.save(img_path)

        doc.close()

        