from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.core.dependencies import get_db, get_current_active_user
from app.models.user import User
from app.models.mcq import MCQ
from app.models.book import Book
from app.models.chapter import Chapter
from app.schemas.mcq import MCQResponse, MCQGenerateRequest, MCQQuizRequest, MCQQuizResponse
from app.services.mcq_generator import MCQGeneratorService
from app.constants.mcq_constants import DifficultyLevel

from app.models.mcq_attempt import MCQAttempt
from app.schemas.mcq_attempt import MCQAttemptCreate, MCQAttemptResponse, MCQHistoryItem, MCQStatsResponse
from datetime import datetime

router = APIRouter(prefix="/mcqs", tags=["MCQs"])
mcq_generator = MCQGeneratorService()


@router.post("/attempt", response_model=MCQAttemptResponse)
def submit_mcq_attempt(
    request: MCQAttemptCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Submit an answer for an MCQ and record the attempt"""
    mcq = db.query(MCQ).filter(MCQ.id == request.mcq_id).first()
    if not mcq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="MCQ not found"
        )
    
    is_correct = request.selected_answer.upper() == mcq.correct_answer.upper()
    
    attempt = MCQAttempt(
        user_id=current_user.id,
        mcq_id=request.mcq_id,
        selected_answer=request.selected_answer,
        is_correct=is_correct,
        attempted_at=datetime.utcnow()
    )
    
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    
    return attempt


@router.get("/history", response_model=List[MCQHistoryItem])
def get_user_mcq_history(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get summarized user attempt history with question details"""
    attempts = db.query(MCQAttempt).filter(
        MCQAttempt.user_id == current_user.id
    ).order_by(MCQAttempt.attempted_at.desc()).offset(skip).limit(limit).all()
    
    history = []
    for attempt in attempts:
        history.append({
            "id": attempt.id,
            "mcq_id": attempt.mcq_id,
            "selected_answer": attempt.selected_answer,
            "is_correct": attempt.is_correct,
            "attempted_at": attempt.attempted_at,
            "question": attempt.mcq.question,
            "correct_answer": attempt.mcq.correct_answer,
            "explanation": attempt.mcq.explanation
        })
    
    return history


@router.get("/stats", response_model=MCQStatsResponse)
def get_user_mcq_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get user's overall MCQ performance statistics"""
    attempts = db.query(MCQAttempt).filter(MCQAttempt.user_id == current_user.id).all()
    
    total = len(attempts)
    if total == 0:
        return {
            "total_attempts": 0,
            "correct_count": 0,
            "accuracy_percentage": 0.0
        }
    
    correct = sum(1 for a in attempts if a.is_correct)
    
    return {
        "total_attempts": total,
        "correct_count": correct,
        "accuracy_percentage": (correct / total) * 100
    }



@router.post("/generate", response_model=List[MCQResponse], status_code=status.HTTP_201_CREATED)
def generate_mcqs(
    request: MCQGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generate MCQs from chapter or book content"""
    text_source = ""
    book_id = None
    chapter_id = None
    
    # Get content
    if request.chapter_id:
        chapter = db.query(Chapter).filter(Chapter.id == request.chapter_id).first()
        if not chapter:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chapter not found"
            )
        text_source = chapter.content
        chapter_id = chapter.id
        book_id = chapter.book_id
    
    elif request.book_id:
        book = db.query(Book).filter(Book.id == request.book_id).first()
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        # Use first few chapters or combine
        text_source = "\n\n".join([ch.content for ch in book.chapters[:3]])  # Limit to avoid token limits
        book_id = book.id
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either chapter_id or book_id must be provided"
        )
    
    # Generate MCQs
    try:
        mcqs_data = mcq_generator.generate_mcqs(
            text=text_source,
            count=request.count,
            difficulty=request.difficulty,
            topic=request.topic,
            language=request.language
        )
        
        # Save MCQs to database
        saved_mcqs = []
        for mcq_data in mcqs_data:
            mcq = MCQ(
                question=mcq_data['question'],
                options=mcq_data['options'],
                correct_answer=mcq_data['correct_answer'],
                explanation=mcq_data.get('explanation', ''),
                difficulty=mcq_data.get('difficulty', 'medium'),
                model_used=mcq_data.get('model_used'),
                language=request.language,
                book_id=book_id,
                chapter_id=chapter_id
            )
            db.add(mcq)
            saved_mcqs.append(mcq)
        
        db.commit()
        
        for mcq in saved_mcqs:
            db.refresh(mcq)
        
        return saved_mcqs
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating MCQs: {str(e)}"
        )


@router.get("/book/{book_id}", response_model=List[MCQResponse])
def get_book_mcqs(
    book_id: int,
    difficulty: Optional[DifficultyLevel] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get MCQs for a book"""
    query = db.query(MCQ).filter(MCQ.book_id == book_id)
    
    if difficulty:
        query = query.filter(MCQ.difficulty == difficulty)
    
    mcqs = query.limit(limit).all()
    return mcqs


@router.get("/chapter/{chapter_id}", response_model=List[MCQResponse])
def get_chapter_mcqs(
    chapter_id: int,
    difficulty: Optional[DifficultyLevel] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get MCQs for a chapter"""
    query = db.query(MCQ).filter(MCQ.chapter_id == chapter_id)
    
    if difficulty:
        query = query.filter(MCQ.difficulty == difficulty)
    
    mcqs = query.limit(limit).all()
    return mcqs


@router.post("/quiz", response_model=List[MCQQuizResponse])
def create_quiz(
    request: MCQQuizRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a quiz with random MCQs"""
    query = db.query(MCQ)
    
    if request.exam_id:
        # Get MCQs from books related to this exam
        query = query.join(Book).filter(Book.exam_id == request.exam_id)
    
    if request.difficulty:
        query = query.filter(MCQ.difficulty == request.difficulty)
    
    # Get random MCQs
    mcqs = query.order_by(db.func.random()).limit(request.count).all()
    
    if not mcqs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No MCQs found matching criteria"
        )
    
    # Return without correct answers for quiz mode
    return mcqs


@router.get("/{mcq_id}", response_model=MCQResponse)
def get_mcq(
    mcq_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get MCQ by ID"""
    mcq = db.query(MCQ).filter(MCQ.id == mcq_id).first()
    if not mcq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="MCQ not found"
        )
    return mcq


@router.delete("/{mcq_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mcq(
    mcq_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete MCQ"""
    mcq = db.query(MCQ).filter(MCQ.id == mcq_id).first()
    if not mcq:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="MCQ not found"
        )
    
    db.delete(mcq)
    db.commit()