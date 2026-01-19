from sqlalchemy.orm import Session
from app.database.base import Base
from app.database.session import engine
from app.models.user import User
from app.models.book import Book
from app.models.chapter import Chapter
from app.models.summary import Summary
from app.models.mcq import MCQ
from app.models.mcq_attempt import MCQAttempt
from app.models.embedding import Embedding
import logging

logger = logging.getLogger(__name__)


def init_db(db: Session) -> None:
    """Initialize database with default data"""
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
    
    db.commit()
    logger.info("Database initialization completed")


if __name__ == "__main__":
    from app.database.session import SessionLocal
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
