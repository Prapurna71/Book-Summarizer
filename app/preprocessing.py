"""
Text preprocessing module for book summarization
Handles cleaning, normalization, sentence segmentation, and language detection
"""
import re
import unicodedata
from typing import List, Optional, Dict, Tuple
from langdetect import detect, LangDetectException


class TextPreprocessor:
    """
    Handles text preprocessing for book content before summarization
    """
    
    def __init__(self, min_sentence_length: int = 10, max_sentence_length: int = 1000):
        """
        Initialize the preprocessor
        
        Args:
            min_sentence_length: Minimum characters for a valid sentence
            max_sentence_length: Maximum characters for a valid sentence
        """
        self.min_sentence_length = min_sentence_length
        self.max_sentence_length = max_sentence_length
        
    def clean_text(self, text: str) -> str:
        """
        Clean text by removing unwanted characters and normalizing whitespace
        
        Args:
            text: Raw text content
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Normalize unicode characters
        text = unicodedata.normalize('NFKD', text)
        
        # Remove control characters except newlines and tabs
        text = ''.join(char for char in text if unicodedata.category(char)[0] != 'C' or char in '\n\t')
        
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline (paragraph separator)
        text = re.sub(r'\n\s*\n+', '\n\n', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text.strip()
    
    def normalize_text(self, text: str) -> str:
        """
        Normalize text for consistent processing
        
        Args:
            text: Cleaned text
            
        Returns:
            Normalized text
        """
        # Convert to consistent case (preserve original for now, but can be modified)
        # text = text.lower()  # Uncomment if needed
        
        # Normalize quotation marks
        text = re.sub(r'[""„]', '"', text)
        text = re.sub(r"[''‚]", "'", text)
        
        # Normalize dashes
        text = re.sub(r'[—–]', '-', text)
        
        # Normalize ellipsis
        text = re.sub(r'\.{3,}', '...', text)
        
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)
        text = re.sub(r'([.,;:!?])([^\s\d])', r'\1 \2', text)
        
        return text
    
    def segment_sentences(self, text: str) -> List[str]:
        """
        Segment text into sentences using rule-based approach
        
        Args:
            text: Normalized text
            
        Returns:
            List of sentences
        """
        # Pattern for sentence boundaries
        # Handles: . ! ? followed by space and capital letter or quotes
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z"])|(?<=[.!?]")(?=\s+[A-Z])'
        
        # Split by pattern
        sentences = re.split(sentence_pattern, text)
        
        # Clean and filter sentences
        valid_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            
            # Skip if too short or too long
            if len(sentence) < self.min_sentence_length:
                continue
            if len(sentence) > self.max_sentence_length:
                # Split long sentences further if needed
                sub_sentences = self._split_long_sentence(sentence)
                valid_sentences.extend(sub_sentences)
            else:
                valid_sentences.append(sentence)
        
        return valid_sentences
    
    def _split_long_sentence(self, sentence: str) -> List[str]:
        """
        Split overly long sentences on semicolons or commas
        
        Args:
            sentence: Long sentence to split
            
        Returns:
            List of sub-sentences
        """
        # Try splitting on semicolon first
        parts = [part.strip() for part in sentence.split(';')]
        
        result = []
        for part in parts:
            if len(part) <= self.max_sentence_length:
                if len(part) >= self.min_sentence_length:
                    result.append(part)
            else:
                # Still too long, split on comma
                sub_parts = [sp.strip() for sp in part.split(',')]
                for sp in sub_parts:
                    if len(sp) >= self.min_sentence_length and len(sp) <= self.max_sentence_length:
                        result.append(sp)
        
        # If we couldn't split it properly, just include the original
        if not result:
            result.append(sentence[:self.max_sentence_length])
        
        return result
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect the language of the text
        
        Args:
            text: Text to analyze
            
        Returns:
            Tuple of (language_code, confidence)
            Returns ('unknown', 0.0) if detection fails
        """
        try:
            # Use a sample of text for detection (first 1000 chars)
            sample = text[:1000] if len(text) > 1000 else text
            language = detect(sample)
            
            # langdetect doesn't provide confidence, so we return 1.0
            return (language, 1.0)
        except LangDetectException:
            return ('unknown', 0.0)
    
    def get_text_statistics(self, text: str) -> Dict[str, any]:
        """
        Get statistics about the text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with text statistics
        """
        sentences = self.segment_sentences(text)
        words = text.split()
        
        return {
            'total_chars': len(text),
            'total_words': len(words),
            'total_sentences': len(sentences),
            'avg_sentence_length': len(words) / len(sentences) if sentences else 0,
            'avg_word_length': sum(len(word) for word in words) / len(words) if words else 0,
            'language': self.detect_language(text)[0]
        }
    
    def preprocess(self, text: str, include_stats: bool = False) -> Dict[str, any]:
        """
        Complete preprocessing pipeline
        
        Args:
            text: Raw text content
            include_stats: Whether to include text statistics
            
        Returns:
            Dictionary with processed text and optional statistics
        """
        # Step 1: Clean
        cleaned_text = self.clean_text(text)
        
        # Step 2: Normalize
        normalized_text = self.normalize_text(cleaned_text)
        
        # Step 3: Segment into sentences
        sentences = self.segment_sentences(normalized_text)
        
        # Step 4: Detect language
        language, confidence = self.detect_language(normalized_text)
        
        result = {
            'original_text': text,
            'cleaned_text': cleaned_text,
            'normalized_text': normalized_text,
            'sentences': sentences,
            'language': language,
            'language_confidence': confidence
        }
        
        if include_stats:
            result['statistics'] = self.get_text_statistics(normalized_text)
        
        return result


def create_preprocessor(config: Optional[Dict] = None) -> TextPreprocessor:
    """
    Factory function to create a TextPreprocessor with optional configuration
    
    Args:
        config: Optional configuration dictionary
        
    Returns:
        Configured TextPreprocessor instance
    """
    if config is None:
        config = {}
    
    return TextPreprocessor(
        min_sentence_length=config.get('min_sentence_length', 10),
        max_sentence_length=config.get('max_sentence_length', 1000)
    )
