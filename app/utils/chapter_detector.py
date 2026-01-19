import re
from typing import List, Tuple, Optional


class ChapterDetector:
    """Detect chapters in PDF text content"""
    
    # Common chapter patterns
    CHAPTER_PATTERNS = [
        r'^Chapter\s+(\d+)[:\s]+(.+)$',
        r'^CHAPTER\s+(\d+)[:\s]+(.+)$',
        r'^Ch\.\s+(\d+)[:\s]+(.+)$',
        r'^(\d+)\.\s+(.+)$',  # Simple numbered sections
        r'^Unit\s+(\d+)[:\s]+(.+)$',
        r'^UNIT\s+(\d+)[:\s]+(.+)$',
        r'^Section\s+(\d+)[:\s]+(.+)$',
        r'^SECTION\s+(\d+)[:\s]+(.+)$',
    ]
    
    @staticmethod
    def detect_chapters(text: str, min_chapter_length: int = 500) -> List[Tuple[int, str, str]]:
        """
        Detect chapters in text
        
        Returns:
            List of tuples: (chapter_number, title, content)
        """
        lines = text.split('\n')
        chapters = []
        current_chapter = None
        current_content = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Try to match chapter patterns
            chapter_match = ChapterDetector._match_chapter_pattern(line)
            
            if chapter_match:
                # Save previous chapter if exists
                if current_chapter and len(' '.join(current_content)) >= min_chapter_length:
                    chapters.append((
                        current_chapter[0],
                        current_chapter[1],
                        ' '.join(current_content).strip()
                    ))
                
                # Start new chapter
                current_chapter = chapter_match
                current_content = []
            elif current_chapter:
                # Add to current chapter content
                current_content.append(line)
        
        # Add last chapter
        if current_chapter and len(' '.join(current_content)) >= min_chapter_length:
            chapters.append((
                current_chapter[0],
                current_chapter[1],
                ' '.join(current_content).strip()
            ))
        
        return chapters
    
    @staticmethod
    def _match_chapter_pattern(line: str) -> Optional[Tuple[int, str]]:
        """Match line against chapter patterns"""
        for pattern in ChapterDetector.CHAPTER_PATTERNS:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                try:
                    chapter_num = int(match.group(1))
                    title = match.group(2).strip()
                    # Filter out very short titles (likely false positives)
                    if len(title) > 3:
                        return (chapter_num, title)
                except (ValueError, IndexError):
                    continue
        return None
    
    @staticmethod
    def detect_by_page_breaks(text: str, pages_per_chapter: int = 10) -> List[Tuple[int, str, str]]:
        """
        Fallback method: divide text into chapters by page breaks
        """
        # This is a simple fallback - split by page markers or length
        chunks = []
        words = text.split()
        chunk_size = len(words) // (len(words) // (pages_per_chapter * 300))  # ~300 words per page
        
        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk:
                chunks.append((
                    len(chunks) + 1,
                    f"Section {len(chunks) + 1}",
                    chunk
                ))
        
        return chunks
