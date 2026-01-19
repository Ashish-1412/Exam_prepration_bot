from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.constants.mcq_constants import DifficultyLevel


class MCQBase(BaseModel):
    """Base MCQ schema"""
    question: str
    options: List[str] = Field(..., min_items=2, max_items=6)
    correct_answer: str = Field(..., pattern="^[A-F]$")
    explanation: Optional[str] = None
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM


class MCQCreate(MCQBase):
    """Schema for creating MCQ"""
    book_id: Optional[int] = None
    chapter_id: Optional[int] = None


class MCQResponse(MCQBase):
    """Schema for MCQ response"""
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())
    
    id: int
    model_used: Optional[str]
    book_id: Optional[int]
    chapter_id: Optional[int]
    language: str = "english"
    created_at: datetime


class MCQGenerateRequest(BaseModel):
    """Schema for generating MCQs"""
    chapter_id: Optional[int] = None
    book_id: Optional[int] = None
    count: int = Field(10, ge=10, le=20)
    difficulty: Optional[DifficultyLevel] = None
    topic: Optional[str] = None  # Specific topic to focus on
    language: str = "english"  # "english" or "hindi"


class MCQQuizRequest(BaseModel):
    """Schema for creating a quiz"""
    difficulty: Optional[DifficultyLevel] = None
    count: int = Field(10, ge=1, le=100)


class MCQQuizResponse(BaseModel):
    """Schema for quiz response (without correct answers)"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    question: str
    options: List[str]
    difficulty: DifficultyLevel
