from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class MCQAttemptBase(BaseModel):
    mcq_id: int
    selected_answer: str


class MCQAttemptCreate(MCQAttemptBase):
    pass


class MCQAttemptResponse(MCQAttemptBase):
    id: int
    is_correct: bool
    attempted_at: datetime
    
    class Config:
        from_attributes = True


class MCQHistoryItem(MCQAttemptResponse):
    question: str
    correct_answer: str
    explanation: Optional[str] = None


class MCQStatsResponse(BaseModel):
    total_attempts: int
    correct_count: int
    accuracy_percentage: float
