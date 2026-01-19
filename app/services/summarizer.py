from typing import Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from app.core.config import settings


class SummarizerService:
    """Service for AI-powered text summarization"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.3
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len
        )
    
    def summarize_text(
        self,
        text: str,
        max_tokens: int = 500,
        style: str = "concise",
        language: str = "english"
    ) -> tuple[str, dict]:
        """
        Summarize text using AI
        
        Args:
            text: Text to summarize
            max_tokens: Maximum tokens in summary
            style: Summary style - "concise", "detailed", or "bullet_points"
            language: Language of the summary - "english" or "hindi"
        
        Returns:
            Tuple of (summary_text, metadata)
        """
        language_instruction = f" The summary must be in {language}."
        
        # Choose prompt based on style
        prompts = {
            "concise": f"""Provide a concise summary of the following text. Focus on the main ideas and key points.{language_instruction}
            
Text: {{text}}

Summary:""",
            "detailed": f"""Provide a detailed summary of the following text. Include main concepts, important details, and examples.{language_instruction}

Text: {{text}}

Summary:""",
            "bullet_points": f"""Summarize the following text as bullet points. Each point should capture a key idea or concept.{language_instruction}

Text: {{text}}

Summary (as bullet points):"""
        }
        
        prompt_template = PromptTemplate(
            input_variables=["text"],
            template=prompts.get(style, prompts["concise"])
        )
        
        # For long texts, chunk and summarize
        if len(text) > settings.CHUNK_SIZE:
            return self._summarize_long_text(text, max_tokens, style, language)
        
        # For short texts, summarize directly
        prompt = prompt_template.format(text=text)
        response = self.llm.invoke(prompt)
        
        metadata = {
            'model': settings.OPENAI_MODEL,
            'tokens_used': len(response.content.split()),  # Approximate
            'style': style,
            'language': language
        }
        
        return response.content, metadata
    
    def _summarize_long_text(
        self,
        text: str,
        max_tokens: int,
        style: str,
        language: str = "english"
    ) -> tuple[str, dict]:
        """Summarize long text by chunking"""
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Summarize each chunk
        chunk_summaries = []
        total_tokens = 0
        
        language_instruction = f" The summary must be in {language}."
        
        for chunk in chunks:
            prompt = f"""Summarize this section concisely:{language_instruction}

{chunk}

Summary:"""
            response = self.llm.invoke(prompt)
            chunk_summaries.append(response.content)
            total_tokens += len(response.content.split())
        
        # Combine chunk summaries
        combined = '\n\n'.join(chunk_summaries)
        
        # Final summary of summaries
        final_prompt = f"""Create a final comprehensive summary from these section summaries:{language_instruction}

{combined}

Final Summary:"""
        
        final_response = self.llm.invoke(final_prompt)
        
        metadata = {
            'model': settings.OPENAI_MODEL,
            'tokens_used': total_tokens,
            'chunks_processed': len(chunks),
            'style': style,
            'language': language
        }
        
        return final_response.content, metadata
    
    def summarize_for_exam(
        self,
        text: str,
        exam_type: str,
        max_tokens: int = 500,
        language: str = "english"
    ) -> tuple[str, dict]:
        """Create exam-focused summary"""
        language_instruction = f" The summary must be in {language}."
        
        prompt = f"""Create a summary of the following text optimized for {exam_type} exam preparation.{language_instruction}
Focus on:
- Key concepts and definitions
- Important facts and figures
- Potential exam questions
- Critical points to remember

Text: {{text}}

Exam-Focused Summary:"""
        
        response = self.llm.invoke(prompt)
        
        metadata = {
            'model': settings.OPENAI_MODEL,
            'tokens_used': len(response.content.split()),
            'exam_type': exam_type,
            'style': 'exam_focused'
        }
        
        return response.content, metadata
