from typing import List, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
import json
from app.core.config import settings
from app.constants.mcq_constants import DifficultyLevel


class MCQGeneratorService:
    """Service for AI-powered MCQ generation"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.7  # Higher temperature for variety
        )
    
    def generate_mcqs(
        self,
        text: str,
        count: int = 10,
        difficulty: Optional[DifficultyLevel] = None,
        topic: Optional[str] = None,
        language: str = "english"
    ) -> List[dict]:
        """
        Generate MCQs from text
        
        Args:
            text: Source text
            count: Number of MCQs to generate
            difficulty: Target difficulty level
            topic: Specific topic to focus on
            language: Language of the MCQs - "english" or "hindi"
        
        Returns:
            List of MCQ dictionaries
        """
        difficulty_str = difficulty.value if difficulty else "mixed"
        topic_str = f" focusing on {topic}" if topic else ""
        language_instruction = f" The questions and options must be in {language}."
        
        prompt = f"""Generate {count} unique multiple choice questions from the following text{topic_str}.{language_instruction}

Requirements:
- Difficulty level: {difficulty_str}
- Each question should have 4 options (A, B, C, D)
- Provide the correct answer (as a single letter A, B, C, or D)
- Include a brief explanation for the correct answer
- IMPORTANT: Ensure high variety in questions. Focus on different aspects, concepts, and details from the text so that every time this is called, it explores new areas of the content.
- Questions should test understanding, not just memorization

Text:
{text}

Return the MCQs in the following JSON format:
[
  {{
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "A",
    "explanation": "Explanation here",
    "difficulty": "easy|medium|hard"
  }}
]

MCQs:"""
        
        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            # Extract JSON from response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            mcqs = json.loads(content)
            
            # Validate and normalize
            validated_mcqs = []
            for mcq in mcqs:
                if self._validate_mcq(mcq):
                    validated_mcqs.append({
                        'question': mcq['question'],
                        'options': mcq['options'],
                        'correct_answer': mcq['correct_answer'].upper()[0] if mcq['correct_answer'] else 'A',
                        'explanation': mcq.get('explanation', ''),
                        'difficulty': mcq.get('difficulty', 'medium'),
                        'model_used': settings.OPENAI_MODEL
                    })
            
            return validated_mcqs[:count]  # Ensure we don't exceed requested count
        
        except Exception as e:
            # Fallback: generate one at a time
            return self._generate_mcqs_individually(text, count, difficulty, language)
    
    def _validate_mcq(self, mcq: dict) -> bool:
        """Validate MCQ structure"""
        required_fields = ['question', 'options', 'correct_answer']
        
        if not all(field in mcq for field in required_fields):
            return False
        
        if not isinstance(mcq['options'], list) or len(mcq['options']) < 2:
            return False
        
        if mcq['correct_answer'].upper() not in ['A', 'B', 'C', 'D', 'E', 'F']:
            return False
        
        return True
    
    def _generate_mcqs_individually(
        self,
        text: str,
        count: int,
        difficulty: Optional[DifficultyLevel],
        language: str = "english"
    ) -> List[dict]:
        """Fallback method: generate MCQs one at a time"""
        mcqs = []
        difficulty_str = difficulty.value if difficulty else "medium"
        language_instruction = f" The question and options must be in {language}."
        
        for i in range(count):
            prompt = f"""Generate ONE unique multiple choice question from this text.{language_instruction}

Difficulty: {difficulty_str}
Requirements:
- 4 options (A, B, C, D)
- Clear correct answer
- Brief explanation
- IMPORTANT: Focus on a specific detail or concept to ensure variety.

Text:
{text}

Format:
Question: [question text]
A) [option A]
B) [option B]
C) [option C]
D) [option D]
Correct Answer: [letter only]
Explanation: [explanation]"""
            
            try:
                response = self.llm.invoke(prompt)
                mcq = self._parse_individual_mcq(response.content)
                if mcq:
                    mcq['model_used'] = settings.OPENAI_MODEL
                    mcqs.append(mcq)
            except:
                continue
        
        return mcqs
    
    def _parse_individual_mcq(self, text: str) -> Optional[dict]:
        """Parse individually generated MCQ"""
        lines = text.strip().split('\n')
        mcq = {
            'question': '',
            'options': [],
            'correct_answer': 'A', # Default to A
            'explanation': '',
            'difficulty': 'medium'
        }
        
        found_options = False
        for line in lines:
            line = line.strip()
            if not line: continue
            
            if line.startswith('Question:'):
                mcq['question'] = line.replace('Question:', '').strip()
            elif any(line.startswith(prefix) for prefix in ['A)', 'B)', 'C)', 'D)']):
                prefix = line[:2]
                option_text = line[2:].strip()
                mcq['options'].append(option_text)
                found_options = True
            elif line.startswith('Correct Answer:'):
                ans_part = line.replace('Correct Answer:', '').strip()
                if ans_part:
                    mcq['correct_answer'] = ans_part.upper()[0]
            elif line.startswith('Explanation:'):
                mcq['explanation'] = line.replace('Explanation:', '').strip()
        
        # Validation: must have question and at least 2 options
        if not mcq['question'] or len(mcq['options']) < 2:
            return None
            
        return mcq
