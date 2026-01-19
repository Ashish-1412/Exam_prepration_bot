from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from app.models.summary import SummaryType


class SummaryCreate(BaseModel):
    """Schema for creating summary"""
    book_id: Optional[int] = None
    chapter_id: Optional[int] = None
    summary_type: SummaryType = SummaryType.CHAPTER


class SummaryResponse(BaseModel):
    """Schema for summary response"""
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())
    
    id: int
    content: str
    summary_type: SummaryType
    model_used: Optional[str]
    tokens_used: Optional[int]
    book_id: Optional[int]
    chapter_id: Optional[int]
    language: str = "english"
    created_at: datetime


class SummaryGenerateRequest(BaseModel):
    """Schema for generating summary"""
    chapter_id: Optional[int] = None
    book_id: Optional[int] = None
    max_tokens: Optional[int] = Field(500, ge=100, le=2000)
    language: str = "english"  # "english" or "hindi"
