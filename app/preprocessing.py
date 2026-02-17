"""
Text preprocessing module for book summarization
Enhanced with better sentence segmentation, key phrase extraction, and named entity preservation
"""
import re
import unicodedata
from typing import List, Optional, Dict, Tuple, Set
from langdetect import detect, LangDetectException
from collections import Counter


class KeyPhraseExtractor:
    """Extract key phrases and important terms from text"""
    
    def __init__(self):
        self.stopwords = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
            'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'between', 'under', 'again', 'further', 'then', 'once', 'here',
            'there', 'when', 'where', 'why', 'how', 'all', 'each', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
            'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just',
            'and', 'but', 'or', 'because', 'if', 'while', 'although',
            'this', 'that', 'these', 'those', 'it', 'its', 'he', 'she', 'they',
            'them', 'his', 'her', 'their', 'what', 'which', 'who', 'whom'
        }
    
    def extract_key_phrases(self, text: str, max_phrases: int = 20) -> List[Tuple[str, float]]:
        """Extract key phrases using TF-IDF-like scoring"""
        # Tokenize
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        content_words = [w for w in words if w not in self.stopwords and len(w) > 2]
        
        # Calculate frequency
        freq = Counter(content_words)
        total = len(content_words)
        
        if total == 0:
            return []
        
        # Score phrases (single words and bigrams)
        scored = []
        for word, count in freq.most_common(max_phrases * 2):
            score = (count / total) * (1 + len(word) / 10)  # Boost longer words
            scored.append((word, score))
        
        # Extract bigrams
        bigrams = []
        for i in range(len(content_words) - 1):
            if content_words[i] not in self.stopwords and content_words[i+1] not in self.stopwords:
                bigram = f"{content_words[i]} {content_words[i+1]}"
                bigrams.append(bigram)
        
        bigram_freq = Counter(bigrams)
        for bigram, count in bigram_freq.most_common(max_phrases):
            if count > 1:  # Only include bigrams that appear more than once
                score = (count / total) * 1.5  # Boost bigrams
                scored.append((bigram, score))
        
        # Sort by score and return top phrases
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:max_phrases]
    
    def extract_named_entities(self, text: str) -> Dict[str, List[str]]:
        """Simple rule-based named entity extraction"""
        entities = {
            'PERSON': [],
            'ORGANIZATION': [],
            'LOCATION': [],
            'OTHER': []
        }
        
        # Find capitalized sequences (potential named entities)
        pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        matches = re.findall(pattern, text)
        
        # Common title words that indicate person names
        person_indicators = {'Mr', 'Mrs', 'Ms', 'Dr', 'Prof', 'President', 'CEO', 'Director'}
        org_indicators = {'Inc', 'Corp', 'Ltd', 'Company', 'University', 'Institute', 'Organization'}
        location_indicators = {'City', 'State', 'Country', 'River', 'Mountain', 'Ocean', 'Street'}
        
        seen = set()
        for match in matches:
            if match in seen or len(match) < 3:
                continue
            seen.add(match)
            
            words = match.split()
            if any(w in person_indicators for w in words):
                entities['PERSON'].append(match)
            elif any(w in org_indicators for w in words):
                entities['ORGANIZATION'].append(match)
            elif any(w in location_indicators for w in words):
                entities['LOCATION'].append(match)
            else:
                entities['OTHER'].append(match)
        
        return entities


class TextPreprocessor:
    """
    Handles text preprocessing for book content before summarization
    Enhanced with key phrase extraction and entity recognition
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
        self.key_phrase_extractor = KeyPhraseExtractor()
        
    def clean_text(self, text: str) -> str:
        """
        Clean text by removing unwanted characters and normalizing whitespace
        Enhanced to handle academic papers, PDFs, and noisy text
        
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
        
        # === ACADEMIC PAPER CLEANING ===
        
        # Remove citation references like [1], [24], [1,2,3], [1-5]
        text = re.sub(r'\[\d+(?:[-,]\d+)*\]', '', text)
        text = re.sub(r'\(\d+(?:[-,]\d+)*\)', '', text)
        
        # Remove reference markers like (Smith et al., 2020)
        text = re.sub(r'\([A-Z][a-z]+(?:\s+(?:et\s+al\.?|and|&)\s*[A-Z][a-z]+)*,?\s*\d{4}[a-z]?\)', '', text)
        
        # Remove figure/table references
        text = re.sub(r'(?:Figure|Fig\.|Table|Tab\.|Section|Sec\.)\s*\d+(?:\.\d+)*', '', text, flags=re.IGNORECASE)
        
        # Remove equation references
        text = re.sub(r'(?:Equation|Eq\.)\s*\(?\d+\)?', '', text, flags=re.IGNORECASE)
        
        # Remove standalone numbers that might be page numbers or references
        text = re.sub(r'^\d+$', '', text, flags=re.MULTILINE)
        
        # Remove URLs
        text = re.sub(r'https?://[^\s]+', '', text)
        text = re.sub(r'www\.[^\s]+', '', text)
        
        # Remove email addresses
        text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '', text)
        
        # Remove bullet points from OCR/PDF extraction
        text = re.sub(r'^[•●○■□▪▫◆◇►▻➤➢→]\s*', '', text, flags=re.MULTILINE)
        text = text.replace(' • ', '. ')
        text = text.replace('• ', '')
        
        # Remove mathematical expressions/equations (basic patterns)
        text = re.sub(r'\$[^$]+\$', '', text)  # LaTeX inline math
        text = re.sub(r'\\[a-zA-Z]+\{[^}]*\}', '', text)  # LaTeX commands
        text = re.sub(r'[α-ωΑ-Ω]', '', text)  # Greek letters
        
        # === CORRUPTED LATEX/PDF EXTRACTION CLEANUP ===
        # Common LaTeX artifacts from bad PDF text extraction
        latex_artifacts = [
            r'bardbl', r'vextenddouble', r'vextendsingle', r'parenleftbigg?', 
            r'parenrightbigg?', r'bracketleft(?:Bigg?|bigg?)?', r'bracketright(?:Bigg?|bigg?)?',
            r'braceleft(?:Bigg?|bigg?)?', r'braceright(?:Bigg?|bigg?)?',
            r'squaresolid', r'squareopen', r'circlesolid', r'circleopen',
            r'prime', r'backslash', r'lfloor', r'rfloor', r'lceil', r'rceil',
            r'rightarrow', r'leftarrow', r'Rightarrow', r'Leftarrow',
            r'infinity', r'partial', r'nabla', r'forall', r'exists',
            r'times', r'otimes', r'oplus', r'wedge', r'vee',
            r'cup', r'cap', r'subset', r'supset', r'subseteq', r'supseteq',
            r'in(?:fin)?', r'notin', r'emptyset', r'varnothing',
            r'leq', r'geq', r'neq', r'approx', r'equiv', r'sim', r'cong',
            r'propto', r'perp', r'parallel', r'angle',
            r'sum', r'prod', r'int', r'oint', r'sqrt', r'root',
            r'frac', r'over', r'atop', r'choose', r'binom',
            r'hat', r'bar', r'vec', r'dot', r'ddot', r'tilde', r'breve',
            r'mathbf', r'mathcal', r'mathrm', r'mathit', r'mathbb',
            r'textbf', r'textit', r'textrm', r'textsf', r'texttt',
            r'displaystyle', r'textstyle', r'scriptstyle',
            r'bigg?l?r?', r'Bigg?l?r?', r'left', r'right', r'middle',
        ]
        # Remove these artifacts (with word boundaries)
        for artifact in latex_artifacts:
            text = re.sub(rf'\b{artifact}\b', ' ', text, flags=re.IGNORECASE)
        
        # Remove repeated mathematical symbols and notation fragments
        text = re.sub(r'\b[A-Z][a-z]?(?:\d+)?(?:prime|hat|bar|vec|tilde)+\b', '', text)
        
        # Remove IEEE/journal license text
        text = re.sub(r'Authorized licensed use limited to:.*?(?:\.|$)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'Downloaded on.*?from IEEE Xplore\.?', '', text, flags=re.IGNORECASE)
        
        # Remove "This article/paper..." repeated fragments
        text = re.sub(r'This (?:article|paper) (?:considers|proposes|presents|introduces)(?:[^.]*\.){0,1}', 
                      lambda m: m.group(0) if text.count(m.group(0)) == 1 else '', text)
        
        # Remove isolated single letters/symbols
        text = re.sub(r'\s+[A-Za-z]\s+', ' ', text)
        
        # Clean up sequences of punctuation
        text = re.sub(r'[,;:]{2,}', ',', text)
        text = re.sub(r'\.{2,}', '.', text)
        
        # Remove isolated special characters common in papers
        text = re.sub(r'(?:^|[^\w])[=+\-*/^<>≤≥≈∑∏∫]+(?:[^\w]|$)', ' ', text)
        
        # Remove reference section markers
        text = re.sub(r'^References?\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
        text = re.sub(r'^Bibliography\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
        
        # Remove author affiliations patterns
        text = re.sub(r'\{[^}]*@[^}]*\}', '', text)
        
        # Remove common paper artifacts
        text = re.sub(r'(?:arXiv|DOI|ISBN|ISSN):[^\s]+', '', text, flags=re.IGNORECASE)
        
        # Remove lines that are just numbers and punctuation (table data, etc.)
        text = re.sub(r'^[\d\s.,;:]+$', '', text, flags=re.MULTILINE)
        
        # Clean up orphaned punctuation
        text = re.sub(r'\s+[.,:;]\s+', ' ', text)
        text = re.sub(r'^[.,:;]\s*', '', text, flags=re.MULTILINE)
        
        # === GENERAL CLEANING ===
        
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline (paragraph separator)
        text = re.sub(r'\n\s*\n+', '\n\n', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        
        # Filter out very short lines (likely headers, page numbers, etc.)
        lines = [line for line in lines if len(line) > 15 or line == '']
        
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
        Enhanced sentence segmentation with better handling of abbreviations and edge cases
        
        Args:
            text: Normalized text
            
        Returns:
            List of sentences
        """
        # Handle common abbreviations to prevent false sentence breaks
        abbreviations = {
            r'Mr\.': 'Mr_DOT_',
            r'Mrs\.': 'Mrs_DOT_',
            r'Ms\.': 'Ms_DOT_',
            r'Dr\.': 'Dr_DOT_',
            r'Prof\.': 'Prof_DOT_',
            r'Inc\.': 'Inc_DOT_',
            r'Ltd\.': 'Ltd_DOT_',
            r'Corp\.': 'Corp_DOT_',
            r'etc\.': 'etc_DOT_',
            r'e\.g\.': 'e_DOT_g_DOT_',
            r'i\.e\.': 'i_DOT_e_DOT_',
            r'vs\.': 'vs_DOT_',
            r'St\.': 'St_DOT_',
            r'Jr\.': 'Jr_DOT_',
            r'Sr\.': 'Sr_DOT_',
            r'Ph\.D\.': 'Ph_DOT_D_DOT_',
            r'U\.S\.': 'U_DOT_S_DOT_',
            r'U\.K\.': 'U_DOT_K_DOT_',
            r'No\.': 'No_DOT_',
            r'Vol\.': 'Vol_DOT_',
            r'pp\.': 'pp_DOT_',
            r'[A-Z]\.': lambda m: m.group(0).replace('.', '_DOT_')  # Single letter initials
        }
        
        processed_text = text
        for pattern, replacement in abbreviations.items():
            if callable(replacement):
                processed_text = re.sub(pattern, replacement, processed_text)
            else:
                processed_text = re.sub(pattern, replacement, processed_text)
        
        # Handle decimal numbers
        processed_text = re.sub(r'(\d)\.(\d)', r'\1_DECIMAL_\2', processed_text)
        
        # Pattern for sentence boundaries
        # Handles: . ! ? followed by space and capital letter or quotes
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z"])|(?<=[.!?]")(?=\s+[A-Z])'
        
        # Split by pattern
        sentences = re.split(sentence_pattern, processed_text)
        
        # Restore abbreviations and clean sentences
        valid_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            
            # Restore abbreviations
            sentence = sentence.replace('_DOT_', '.')
            sentence = sentence.replace('_DECIMAL_', '.')
            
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
        Complete preprocessing pipeline with key phrase and entity extraction
        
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
        
        # Step 5: Extract key phrases
        key_phrases = self.key_phrase_extractor.extract_key_phrases(normalized_text)
        
        # Step 6: Extract named entities
        entities = self.key_phrase_extractor.extract_named_entities(normalized_text)
        
        result = {
            'original_text': text,
            'cleaned_text': cleaned_text,
            'normalized_text': normalized_text,
            'sentences': sentences,
            'language': language,
            'language_confidence': confidence,
            'key_phrases': key_phrases,
            'named_entities': entities
        }
        
        if include_stats:
            result['statistics'] = self.get_text_statistics(normalized_text)
            # Add key phrase count to statistics
            result['statistics']['key_phrases_count'] = len(key_phrases)
            result['statistics']['entities_count'] = sum(len(v) for v in entities.values())
        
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
