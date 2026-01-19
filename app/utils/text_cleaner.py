import re
from typing import Optional


def clean_text(text: str) -> str:
    """Clean and normalize text extracted from PDFs"""
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:()\-\'"]+', '', text)
    
    # Fix common PDF extraction issues
    text = text.replace('\x00', '')  # Remove null bytes
    text = text.replace('\uf0b7', '•')  # Fix bullet points
    
    # Normalize quotes
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def remove_headers_footers(text: str, header_pattern: Optional[str] = None, 
                           footer_pattern: Optional[str] = None) -> str:
    """Remove common headers and footers from text"""
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Skip page numbers
        if re.match(r'^\s*\d+\s*$', line):
            continue
        
        # Skip if matches header pattern
        if header_pattern and re.search(header_pattern, line, re.IGNORECASE):
            continue
        
        # Skip if matches footer pattern
        if footer_pattern and re.search(footer_pattern, line, re.IGNORECASE):
            continue
        
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace in text"""
    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple newlines with double newline
    text = re.sub(r'\n\n+', '\n\n', text)
    
    # Remove spaces before punctuation
    text = re.sub(r'\s+([.,!?;:])', r'\1', text)
    
    return text.strip()


def extract_sentences(text: str) -> list[str]:
    """Extract sentences from text"""
    # Simple sentence splitting
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]
