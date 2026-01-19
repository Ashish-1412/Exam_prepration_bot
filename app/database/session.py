from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.DEBUG
)
print(f"DEBUG: SQLAlchemy Engine URL: {engine.url}")

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)