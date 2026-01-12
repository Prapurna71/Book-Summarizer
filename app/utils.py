import re
from typing import Optional


def clean_text(text: str) -> str:
    """Clean and normalize text content"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def extract_book_metadata(content: str) -> dict:
    """Extract metadata from book content"""
    lines = content.split('\n')
    metadata = {
        'title': None,
        'author': None,
        'word_count': len(content.split())
    }
    
    # Simple heuristic to extract title and author from first lines
    if lines:
        metadata['title'] = lines[0].strip()
    if len(lines) > 1:
        metadata['author'] = lines[1].strip()
    
    return metadata


def generate_simple_summary(text: str, max_sentences: int = 5) -> str:
    """Generate a simple summary by extracting first N sentences"""
    sentences = re.split(r'[.!?]+', text)
    summary_sentences = [s.strip() for s in sentences[:max_sentences] if s.strip()]
    return '. '.join(summary_sentences) + '.'


def validate_tags(tags: list) -> list:
    """Validate and clean tag names"""
    valid_tags = []
    for tag in tags:
        # Clean tag
        tag = tag.strip().lower()
        # Validate tag (alphanumeric, hyphens, underscores only)
        if re.match(r'^[a-z0-9-_]+$', tag) and len(tag) <= 50:
            valid_tags.append(tag)
    return valid_tags


def count_words(text: str) -> int:
    """Count words in text"""
    return len(text.split())


def validate_password(password: str) -> bool:
    """
    Validate password strength:
    - At least 8 characters
    - Contains uppercase
    - Contains lowercase
    - Contains digit
    - Contains special character
    """
    return (
        len(password) >= 8 and
        re.search(r"[A-Z]", password) is not None and
        re.search(r"[a-z]", password) is not None and
        re.search(r"[0-9]", password) is not None and
        re.search(r"[@$!%*#?&]", password) is not None
    )

