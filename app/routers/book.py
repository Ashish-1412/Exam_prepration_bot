from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from datetime import datetime
from app.core.dependencies import get_db, get_current_active_user
from app.core.config import settings
from app.database.session import SessionLocal
from app.models.user import User
from app.models.book import Book
from app.models.chapter import Chapter
from app.schemas.book import BookResponse, BookListResponse, BookUpdate, ChapterResponse
from app.services.pdf_service import PDFService
from app.services.embedding_service import EmbeddingService

router = APIRouter(prefix="/books", tags=["Books"])
pdf_service = PDFService()
embedding_service = EmbeddingService()

def process_book_background(book_id: int, file_path: str):
    """Heavy processing of PDF in background to prevent timeout"""
    db = SessionLocal()
    try:
        print(f"BACKGROUND: Starting processing for book {book_id}")
        text, total_pages = pdf_service.extract_text_from_pdf(file_path)
        
        # Update book
        book = db.query(Book).filter(Book.id == book_id).first()
        if book:
            book.total_pages = total_pages
            db.commit()
            
            # Chapters
            print(f"BACKGROUND: Detecting chapters for book {book_id}")
            chapters_data = pdf_service.detect_chapters(text)
            for chapter_num, chapter_title, chapter_content in chapters_data:
                chapter = Chapter(
                    book_id=book.id,
                    chapter_number=chapter_num,
                    title=chapter_title,
                    content=chapter_content,
                    word_count=len(chapter_content.split())
                )
                db.add(chapter)
            db.commit()
            
            # Embeddings
            print(f"BACKGROUND: Creating embeddings for book {book_id}")
            embedding_service.create_embeddings(text, db, book_id=book.id)
            print(f"BACKGROUND: Finished processing book {book_id}")
    except Exception as e:
        print(f"BACKGROUND ERROR processing book {book_id}: {e}")
    finally:
        db.close()

@router.post("/upload", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def upload_book(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Fast upload: Save file and hand off to background task"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed"
        )
    
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        file_size = os.path.getsize(file_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error saving file: {str(e)}"
        )
    
    # Create initial book record immediately
    try:
        book = Book(
            title=title if title else file.filename,
            author=author,
            description=description,
            file_path=file_path,
            file_size=file_size,
            uploaded_by=current_user.id
        )
        db.add(book)
        db.commit()
        db.refresh(book)
        
        # Offload heavy work to background
        background_tasks.add_task(process_book_background, book.id, file_path)
        
        return book
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("/", response_model=List[BookListResponse])
def list_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all books for the current user"""
    books = db.query(Book).filter(Book.uploaded_by == current_user.id).all()
    return books

@router.get("/{book_id}", response_model=BookResponse)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get details of a specific book"""
    book = db.query(Book).filter(Book.id == book_id, Book.uploaded_by == current_user.id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    book_update: BookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update book metadata"""
    book = db.query(Book).filter(Book.id == book_id, Book.uploaded_by == current_user.id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    for field, value in book_update.model_dump(exclude_unset=True).items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    return book

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a book and its file"""
    book = db.query(Book).filter(Book.id == book_id, Book.uploaded_by == current_user.id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if os.path.exists(book.file_path):
        os.remove(book.file_path)
    
    db.delete(book)
    db.commit()
    return None

@router.get("/{book_id}/chapters", response_model=List[ChapterResponse])
def get_book_chapters(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all chapters for a specific book"""
    book = db.query(Book).filter(Book.id == book_id, Book.uploaded_by == current_user.id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    chapters = db.query(Chapter).filter(Chapter.book_id == book_id).order_by(Chapter.chapter_number).all()
    return chapters