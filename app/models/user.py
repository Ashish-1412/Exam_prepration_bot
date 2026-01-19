from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """User model for authentication and authorization"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    books = relationship("Book", back_populates="uploaded_by_user")
    mcq_attempts = relationship("MCQAttempt", back_populates="user", cascade="all, delete-orphan")