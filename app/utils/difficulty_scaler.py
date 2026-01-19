from app.constants.mcq_constants import DifficultyLevel
from typing import Dict


class DifficultyScaler:
    """Calculate and scale difficulty levels for MCQs"""
    
    # Scoring weights for different factors
    WEIGHTS = {
        'word_count': 0.2,
        'concept_depth': 0.3,
        'options_similarity': 0.2,
        'multi_step': 0.3
    }
    
    @staticmethod
    def calculate_difficulty(
        question: str,
        options: list[str],
        requires_multi_step: bool = False,
        concept_level: str = "basic"
    ) -> DifficultyLevel:
        """
        Calculate difficulty level based on various factors
        
        Args:
            question: The question text
            options: List of answer options
            requires_multi_step: Whether question requires multiple reasoning steps
            concept_level: "basic", "intermediate", or "advanced"
        
        Returns:
            DifficultyLevel enum
        """
        score = 0.0
        
        # Factor 1: Question length/complexity
        word_count = len(question.split())
        if word_count > 30:
            score += DifficultyScaler.WEIGHTS['word_count']
        elif word_count > 15:
            score += DifficultyScaler.WEIGHTS['word_count'] * 0.5
        
        # Factor 2: Concept depth
        concept_scores = {
            'basic': 0,
            'intermediate': 0.5,
            'advanced': 1.0
        }
        score += DifficultyScaler.WEIGHTS['concept_depth'] * concept_scores.get(concept_level, 0)
        
        # Factor 3: Options similarity (more similar = harder)
        avg_option_length = sum(len(opt.split()) for opt in options) / len(options)
        if avg_option_length > 10:
            score += DifficultyScaler.WEIGHTS['options_similarity']
        elif avg_option_length > 5:
            score += DifficultyScaler.WEIGHTS['options_similarity'] * 0.5
        
        # Factor 4: Multi-step reasoning
        if requires_multi_step:
            score += DifficultyScaler.WEIGHTS['multi_step']
        
        # Convert score to difficulty level
        if score >= 0.7:
            return DifficultyLevel.HARD
        elif score >= 0.4:
            return DifficultyLevel.MEDIUM
        else:
            return DifficultyLevel.EASY
    
    @staticmethod
    def adjust_difficulty_distribution(
        mcqs: list[Dict],
        target_distribution: Dict[DifficultyLevel, float] = None
    ) -> list[Dict]:
        """
        Adjust MCQ difficulty distribution to match target
        
        Args:
            mcqs: List of MCQ dictionaries with 'difficulty' field
            target_distribution: Target percentage for each difficulty
                Default: {EASY: 0.3, MEDIUM: 0.5, HARD: 0.2}
        
        Returns:
            Adjusted list of MCQs
        """
        if target_distribution is None:
            target_distribution = {
                DifficultyLevel.EASY: 0.3,
                DifficultyLevel.MEDIUM: 0.5,
                DifficultyLevel.HARD: 0.2
            }
        
        # Group by difficulty
        grouped = {level: [] for level in DifficultyLevel}
        for mcq in mcqs:
            grouped[mcq['difficulty']].append(mcq)
        
        # Calculate target counts
        total = len(mcqs)
        target_counts = {
            level: int(total * pct)
            for level, pct in target_distribution.items()
        }
        
        # Build adjusted list
        adjusted = []
        for level, target_count in target_counts.items():
            available = grouped[level]
            adjusted.extend(available[:target_count])
        
        return adjusted
