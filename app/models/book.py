from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Book(Base, TimestampMixin):
    """Book model for uploaded PDF books"""
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    author = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    file_path = Column(String, nullable=False)  # Path to uploaded PDF
    file_size = Column(Integer, nullable=True)  # Size in bytes
    total_pages = Column(Integer, nullable=True)
    
    # Foreign Keys
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    uploaded_by_user = relationship("User", back_populates="books")
    chapters = relationship("Chapter", back_populates="book", cascade="all, delete-orphan")
    summaries = relationship("Summary", back_populates="book", cascade="all, delete-orphan")
    mcqs = relationship("MCQ", back_populates="book", cascade="all, delete-orphan")
    embeddings = relationship("Embedding", back_populates="book", cascade="all, delete-orphan")