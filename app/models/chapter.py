from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Chapter(Base, TimestampMixin):
    """Chapter model for book chapters"""
    __tablename__ = "chapters"
    
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)  # Extracted text content
    start_page = Column(Integer, nullable=True)
    end_page = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="chapters")
    summaries = relationship("Summary", back_populates="chapter", cascade="all, delete-orphan")
    mcqs = relationship("MCQ", back_populates="chapter", cascade="all, delete-orphan")
    embeddings = relationship("Embedding", back_populates="chapter", cascade="all, delete-orphan")
