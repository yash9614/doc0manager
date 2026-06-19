# core/services.py
from datetime import datetime

from db.repository import DocumentRepository
from core.file_manager import FileManager
from core.thumbnail import ThumbnailGenerator
from core.reader import PDFReader
from core.models import Document

class DocumentService:
    
    def __init__(self):
        self.repo = DocumentRepository()
        self.file_manager = FileManager()
        self.thumbnail_generator = ThumbnailGenerator()
        self.reader = PDFReader()

    def upload_document(self, uploaded_file, tags, description, lecture_date=None):
        """Complete upload process"""
        file_path = self.file_manager.save_file(uploaded_file)
        thumbnail_path = self.thumbnail_generator.generate_thumbnail(file_path)
        total_pages = self.thumbnail_generator.get_total_pages(file_path)
        self.reader.convert_pdf_to_images(file_path)

        doc = Document(
            id=None,
            name=uploaded_file.name,
            path=file_path,
            thumbnail_path=thumbnail_path,
            tags=tags,
            description=description,
            upload_date=datetime.now().strftime("%Y-%m-%d"),
            lecture_date=lecture_date,
            total_pages=total_pages
        )

        self.repo.add_document(doc)

    def search_documents(self, tag=None, date=None):
        return self.repo.search_documents(tag, date)

    def get_all_documents(self):
        """Get all documents"""
        return self.repo.get_all_documents()