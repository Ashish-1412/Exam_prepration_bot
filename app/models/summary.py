from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin
from enum import Enum


class SummaryType(str, Enum):
    """Type of summary"""
    CHAPTER = "chapter"
    BOOK = "book"
    CUSTOM = "custom"


class Summary(Base, TimestampMixin):
    """Summary model for AI-generated summaries"""
    __tablename__ = "summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    summary_type = Column(SQLEnum(SummaryType), default=SummaryType.CHAPTER, nullable=False)
    model_used = Column(String, nullable=True) # e.g., "gpt-3.5-turbo"
    tokens_used = Column(Integer, nullable=True)
    language = Column(String, default="english", nullable=False) # "english" or "hindi"
    
    # Foreign Keys (nullable to support different summary types)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="summaries")
    chapter = relationship("Chapter", back_populates="summaries")