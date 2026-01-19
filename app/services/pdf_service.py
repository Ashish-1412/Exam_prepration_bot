from pypdf import PdfReader
from typing import Tuple, Optional
import os
from app.utils.text_cleaner import clean_text, normalize_whitespace
from app.utils.chapter_detector import ChapterDetector


class PDFService:
    """Service for PDF processing and text extraction"""
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> Tuple[str, int]:
        """
        Extract text from PDF file
        
        Returns:
            Tuple of (extracted_text, total_pages)
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            all_text = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    cleaned = clean_text(text)
                    all_text.append(cleaned)
            
            full_text = '\n\n'.join(all_text)
            full_text = normalize_whitespace(full_text)
            
            return full_text, total_pages
        
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def extract_text_by_page_range(
        file_path: str,
        start_page: int,
        end_page: Optional[int] = None
    ) -> str:
        """Extract text from specific page range"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        try:
            reader = PdfReader(file_path)
            total_pages = len(reader.pages)
            
            # Validate page numbers (0-indexed internally)
            start_idx = max(0, start_page - 1)
            end_idx = min(total_pages, end_page) if end_page else total_pages
            
            text_parts = []
            for i in range(start_idx, end_idx):
                text = reader.pages[i].extract_text()
                if text:
                    cleaned = clean_text(text)
                    text_parts.append(cleaned)
            
            return normalize_whitespace('\n\n'.join(text_parts))
        
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def detect_chapters(text: str) -> list:
        """
        Detect chapters in extracted text
        
        Returns:
            List of tuples: (chapter_number, title, content)
        """
        detector = ChapterDetector()
        chapters = detector.detect_chapters(text)
        
        # If no chapters detected, use fallback method
        if not chapters:
            chapters = detector.detect_by_page_breaks(text)
        
        return chapters
    
    @staticmethod
    def get_pdf_metadata(file_path: str) -> dict:
        """Extract metadata from PDF"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        try:
            reader = PdfReader(file_path)
            metadata = reader.metadata
            
            return {
                'title': metadata.get('/Title', ''),
                'author': metadata.get('/Author', ''),
                'subject': metadata.get('/Subject', ''),
                'creator': metadata.get('/Creator', ''),
                'producer': metadata.get('/Producer', ''),
                'total_pages': len(reader.pages)
            }
        except Exception as e:
            return {'error': str(e)}
