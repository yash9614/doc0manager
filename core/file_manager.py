# core/file_manager.py
import os
from datetime import datetime

PDF_STORAGE = os.path.join("storage", "pdfs")

class FileManager:
    
    def save_file(self, uploaded_file):
        """Save the uploaded PDF"""
        os.makedirs(PDF_STORAGE, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{timestamp}_{uploaded_file.name}"
        
        file_path = os.path.join(PDF_STORAGE, filename)

        with open(file_path, "wb") as f:
            f.write(uploaded_file.read())

        return file_path