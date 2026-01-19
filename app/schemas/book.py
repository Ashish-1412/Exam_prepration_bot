from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChapterResponse(BaseModel):
    """Schema for chapter response"""
    id: int
    chapter_number: int
    title: str
    start_page: Optional[int]
    end_page: Optional[int]
    word_count: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class BookBase(BaseModel):
    """Base book schema"""
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None


class BookCreate(BookBase):
    """Schema for creating book (used with file upload)"""
    pass


class BookUpdate(BaseModel):
    """Schema for updating book"""
    title: Optional[str] = None
    author: Optional[str] = None
    description: Optional[str] = None


class BookResponse(BookBase):
    """Schema for book response"""
    id: int
    file_path: str
    file_size: Optional[int]
    total_pages: Optional[int]
    uploaded_by: int
    created_at: datetime
    chapters: List[ChapterResponse] = []
    
    class Config:
        from_attributes = True


class BookListResponse(BaseModel):
    """Schema for book list response"""
    id: int
    title: str
    author: Optional[str]
    total_pages: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True
