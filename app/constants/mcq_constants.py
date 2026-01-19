from enum import Enum


class DifficultyLevel(str, Enum):
    """MCQ difficulty level enumeration"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
