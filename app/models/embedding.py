from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class Embedding(Base, TimestampMixin):
    """Embedding model for semantic search"""
    __tablename__ = "embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)  # Original text chunk
    # Note: pgvector's Vector type only works with PostgreSQL
    # For SQLite, we store embeddings as JSON string
    embedding = Column(Text, nullable=False)  # Stored as JSON string for SQLite compatibility
    chunk_index = Column(Integer, nullable=False)  # Order of chunk in source
    meta_data = Column(String, nullable=True)  # Additional metadata as JSON string
    
    # Foreign Keys
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="embeddings")
    chapter = relationship("Chapter", back_populates="embeddings")
