from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.dependencies import get_db, get_current_active_user
from app.models.user import User
from app.models.summary import Summary
from app.models.book import Book
from app.models.chapter import Chapter
from app.schemas.summary import SummaryResponse, SummaryGenerateRequest
from app.services.summarizer import SummarizerService

router = APIRouter(prefix="/summaries", tags=["Summaries"])
summarizer = SummarizerService()


@router.post("/generate", response_model=SummaryResponse, status_code=status.HTTP_201_CREATED)
def generate_summary(
    request: SummaryGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generate AI summary for a chapter or book"""
    text_to_summarize = ""
    summary_type = None
    
    # Get content to summarize
    if request.chapter_id:
        chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
        if not chapter:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chapter not found"
            )
        text_to_summarize = chapter.content
        summary_type = "chapter"
    
    elif request.book_id:
        book = db.query(Book).filter(Book.id == request.book_id).first()
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        # Combine all chapter contents
        text_to_summarize = "\n\n".join([ch.content for ch in book.chapters])
        summary_type = "book"
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either chapter_id or book_id must be provided"
        )
    
    # Generate summary
    try:
        summary_text, metadata = summarizer.summarize_text(
            text_to_summarize,
            max_tokens=request.max_tokens,
            language=request.language
        )
        
        # Save summary
        summary = Summary(
            content=summary_text,
            summary_type=summary_type,
            model_used=metadata.get('model'),
            tokens_used=metadata.get('tokens_used'),
            language=request.language,
            book_id=request.book_id,
            chapter_id=request.chapter_id
        )
        
        db.add(summary)
        db.commit()
        db.refresh(summary)
        
        return summary
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating summary: {str(e)}"
        )


@router.get("/book/{book_id}", response_model=List[SummaryResponse])
def get_book_summaries(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all summaries for a book"""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    summaries = db.query(Summary).filter(Summary.book_id == book_id).all()
    return summaries


@router.get("/chapter/{chapter_id}", response_model=List[SummaryResponse])
def get_chapter_summaries(
    chapter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all summaries for a chapter"""
    chapter = db.query(Chapter).filter(Chapter.id == chapter_id).first()
    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )
    
    summaries = db.query(Summary).filter(Summary.chapter_id == chapter_id).all()
    return summaries


@router.get("/{summary_id}", response_model=SummaryResponse)
def get_summary(
    summary_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get summary by ID"""
    summary = db.query(Summary).filter(Summary.id == summary_id).first()
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Summary not found"
        )
    return summary


@router.delete("/{summary_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_summary(
    summary_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete summary"""
    summary = db.query(Summary).filter(Summary.id == summary_id).first()
    if not summary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Summary not found"
        )
    
    db.delete(summary)
    db.commit()