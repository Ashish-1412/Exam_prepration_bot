from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin
from app.constants.mcq_constants import DifficultyLevel


class MCQ(Base, TimestampMixin):
    """Multiple Choice Question model"""
    __tablename__ = "mcqs"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # List of options: ["A", "B", "C", "D"]
    correct_answer = Column(String(1), nullable=False)  # "A", "B", "C", or "D"
    explanation = Column(Text, nullable=True)
    difficulty = Column(SQLEnum(DifficultyLevel), default=DifficultyLevel.MEDIUM, nullable=False)
    model_used = Column(String, nullable=True)
    language = Column(String, default="english", nullable=False) # "english" or "hindi"
    
    # Foreign Keys
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id", ondelete="CASCADE"), nullable=True)
    
    # Relationships
    book = relationship("Book", back_populates="mcqs")
    chapter = relationship("Chapter", back_populates="mcqs")
    attempts = relationship("MCQAttempt", back_populates="mcq", cascade="all, delete-orphan")