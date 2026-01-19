from typing import List, Tuple
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.embedding import Embedding
import numpy as np


class EmbeddingService:
    """Service for text embeddings and vector operations"""
    
    def __init__(self):
        self.embeddings_model = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len
        )
    
    def create_embeddings(
        self,
        text: str,
        db: Session,
        book_id: int = None,
        chapter_id: int = None
    ) -> List[Embedding]:
        """
        Create embeddings for text and store in database
        
        Args:
            text: Text to embed
            db: Database session
            book_id: Optional book ID
            chapter_id: Optional chapter ID
        
        Returns:
            List of created Embedding objects
        """
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Generate embeddings for all chunks
        embedding_vectors = self.embeddings_model.embed_documents(chunks)
        
        # Create Embedding objects
        embeddings = []
        for idx, (chunk, vector) in enumerate(zip(chunks, embedding_vectors)):
            # Convert vector to JSON string for SQLite compatibility
            import json
            vector_json = json.dumps(vector)
            
            embedding = Embedding(
                content=chunk,
                embedding=vector_json,  # Store as JSON string
                chunk_index=idx,
                book_id=book_id,
                chapter_id=chapter_id
            )
            db.add(embedding)
            embeddings.append(embedding)
        
        db.commit()
        return embeddings
    
    def search_similar(
        self,
        query: str,
        db: Session,
        book_id: int = None,
        chapter_id: int = None,
        limit: int = 5
    ) -> List[Tuple[Embedding, float]]:
        """
        Search for similar text chunks using vector similarity
        
        Args:
            query: Search query
            db: Database session
            book_id: Optional filter by book
            chapter_id: Optional filter by chapter
            limit: Maximum number of results
        
        Returns:
            List of tuples (Embedding, similarity_score)
        """
        import json
        
        # Generate query embedding
        query_vector = self.embeddings_model.embed_query(query)
        
        # Build query
        query_obj = db.query(Embedding)
        
        if book_id:
            query_obj = query_obj.filter(Embedding.book_id == book_id)
        if chapter_id:
            query_obj = query_obj.filter(Embedding.chapter_id == chapter_id)
        
        # Get all embeddings
        all_embeddings = query_obj.all()
        
        # Calculate similarities
        results = []
        for emb in all_embeddings:
            # Deserialize embedding from JSON
            emb_vector = json.loads(emb.embedding)
            similarity = self._cosine_similarity(query_vector, emb_vector)
            results.append((emb, similarity))
        
        # Sort by similarity and return top results
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def delete_embeddings(
        self,
        db: Session,
        book_id: int = None,
        chapter_id: int = None
    ) -> int:
        """Delete embeddings by book or chapter"""
        query = db.query(Embedding)
        
        if book_id:
            query = query.filter(Embedding.book_id == book_id)
        if chapter_id:
            query = query.filter(Embedding.chapter_id == chapter_id)
        
        count = query.count()
        query.delete()
        db.commit()
        
        return count
