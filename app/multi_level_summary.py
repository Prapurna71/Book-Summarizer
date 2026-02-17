"""
Multi-level summarization module
Generates hierarchical summaries: executive summary, detailed summary, key points
"""
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field
import re
import logging

logger = logging.getLogger(__name__)


@dataclass
class MultiLevelSummary:
    """Contains different levels of summary detail"""
    executive_summary: str  # 2-3 sentences, high-level overview
    detailed_summary: str   # Full paragraph summary
    key_points: List[str]   # Bullet points of main ideas
    key_themes: List[str]   # Major themes identified
    key_entities: Dict[str, List[str]]  # Named entities found
    word_count_original: int
    word_count_summary: int
    compression_ratio: float


class MultiLevelSummarizer:
    """
    Generates multi-level summaries for comprehensive understanding
    """
    
    def __init__(self, base_summarizer=None):
        """
        Initialize the multi-level summarizer
        
        Args:
            base_summarizer: Base summarization model to use
        """
        self.base_summarizer = base_summarizer
    
    def generate_multi_level_summary(
        self,
        text: str,
        preprocessed_data: Optional[Dict] = None,
        progress_callback: Optional[Callable] = None
    ) -> MultiLevelSummary:
        """
        Generate a comprehensive multi-level summary
        
        Args:
            text: Input text to summarize
            preprocessed_data: Optional preprocessed data with key phrases and entities
            progress_callback: Optional callback for progress updates
            
        Returns:
            MultiLevelSummary object with all summary levels
        """
        self._update_progress(progress_callback, "Analyzing text structure...", 0.1)
        
        # Get word count
        original_word_count = len(text.split())
        
        # Extract key themes
        self._update_progress(progress_callback, "Extracting themes...", 0.2)
        key_themes = self._extract_themes(text, preprocessed_data)
        
        # Extract key points
        self._update_progress(progress_callback, "Identifying key points...", 0.3)
        key_points = self._extract_key_points(text, preprocessed_data)
        
        # Generate detailed summary
        self._update_progress(progress_callback, "Generating detailed summary...", 0.5)
        detailed_summary = self._generate_detailed_summary(text, key_themes, key_points)
        
        # Generate executive summary
        self._update_progress(progress_callback, "Creating executive summary...", 0.8)
        executive_summary = self._generate_executive_summary(detailed_summary, key_themes)
        
        # Get entities from preprocessed data or extract
        key_entities = {}
        if preprocessed_data and 'named_entities' in preprocessed_data:
            key_entities = preprocessed_data['named_entities']
        else:
            key_entities = self._extract_entities(text)
        
        # Calculate compression
        summary_word_count = len(detailed_summary.split())
        compression_ratio = original_word_count / summary_word_count if summary_word_count > 0 else 1
        
        self._update_progress(progress_callback, "Complete!", 1.0)
        
        return MultiLevelSummary(
            executive_summary=executive_summary,
            detailed_summary=detailed_summary,
            key_points=key_points,
            key_themes=key_themes,
            key_entities=key_entities,
            word_count_original=original_word_count,
            word_count_summary=summary_word_count,
            compression_ratio=compression_ratio
        )
    
    def _extract_themes(self, text: str, preprocessed_data: Optional[Dict] = None) -> List[str]:
        """Extract major themes from the text"""
        themes = []
        
        # Use key phrases if available
        if preprocessed_data and 'key_phrases' in preprocessed_data:
            key_phrases = preprocessed_data['key_phrases']
            # Get top phrases as themes
            for phrase, score in key_phrases[:5]:
                themes.append(phrase.title())
        else:
            # Simple extraction based on frequent capitalized phrases
            words = text.split()
            word_freq = {}
            for word in words:
                clean = re.sub(r'[^\w]', '', word)
                if clean and len(clean) > 3:
                    word_freq[clean.lower()] = word_freq.get(clean.lower(), 0) + 1
            
            # Get top 5 frequent words as themes
            sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            stopwords = {'this', 'that', 'these', 'those', 'with', 'from', 'have', 'been'}
            for word, count in sorted_words:
                if word not in stopwords and count > 2:
                    themes.append(word.title())
                if len(themes) >= 5:
                    break
        
        return themes
    
    def _extract_key_points(self, text: str, preprocessed_data: Optional[Dict] = None) -> List[str]:
        """Extract key points as bullet points"""
        key_points = []
        
        # Get sentences
        if preprocessed_data and 'sentences' in preprocessed_data:
            sentences = preprocessed_data['sentences']
        else:
            sentences = re.split(r'(?<=[.!?])\s+', text)
        
        # Score sentences by importance indicators
        scored = []
        importance_indicators = [
            'importantly', 'significantly', 'notably', 'key', 'main', 'essential',
            'crucial', 'primary', 'fundamental', 'conclusion', 'result', 'finding',
            'therefore', 'consequently', 'thus', 'demonstrates', 'shows', 'reveals',
            'indicates', 'suggests', 'proves', 'first', 'second', 'finally', 'in summary'
        ]
        
        for i, sent in enumerate(sentences):
            sent = sent.strip()
            if len(sent) < 30 or len(sent) > 300:
                continue
            
            score = 0.0
            sent_lower = sent.lower()
            
            # Check for importance indicators
            for indicator in importance_indicators:
                if indicator in sent_lower:
                    score += 0.3
            
            # Position bonus (first 20% and last 10% of sentences)
            position_ratio = i / len(sentences) if sentences else 0
            if position_ratio < 0.2:
                score += 0.2
            elif position_ratio > 0.9:
                score += 0.15
            
            # Length bonus for medium-length sentences
            words = len(sent.split())
            if 15 <= words <= 30:
                score += 0.1
            
            # Check for numbers/statistics (often important)
            if re.search(r'\d+', sent):
                score += 0.1
            
            scored.append((score, sent))
        
        # Sort by score and get top points
        scored.sort(key=lambda x: x[0], reverse=True)
        
        for score, sent in scored[:7]:  # Get up to 7 key points
            # Clean and format as bullet point
            if not sent.endswith('.'):
                sent += '.'
            if sent[0].islower():
                sent = sent[0].upper() + sent[1:]
            key_points.append(sent)
        
        return key_points
    
    def _generate_detailed_summary(
        self,
        text: str,
        themes: List[str],
        key_points: List[str]
    ) -> str:
        """Generate a detailed paragraph summary"""
        
        # If we have a base summarizer, use it
        if self.base_summarizer:
            try:
                return self.base_summarizer.summarize(text, max_length=250, min_length=100)
            except Exception as e:
                logger.warning(f"Base summarizer failed: {e}, using extractive method")
        
        # Fallback: Construct summary from key points
        if len(key_points) >= 3:
            # Create a coherent paragraph from key points
            summary_parts = []
            
            # Opening with theme context
            if themes:
                summary_parts.append(f"This text primarily discusses {', '.join(themes[:3]).lower()}.")
            
            # Add key points as flowing text
            for i, point in enumerate(key_points[:5]):
                # Add transitions
                if i == 0 and not themes:
                    summary_parts.append(point)
                elif i == 0:
                    summary_parts.append(point)
                elif i == len(key_points[:5]) - 1:
                    summary_parts.append(f"Finally, {point[0].lower() + point[1:]}")
                else:
                    transitions = ['Additionally, ', 'Furthermore, ', 'Moreover, ', 'Also, ']
                    summary_parts.append(transitions[i % len(transitions)] + point[0].lower() + point[1:])
            
            return ' '.join(summary_parts)
        else:
            # Very simple fallback: take first few sentences
            sentences = re.split(r'(?<=[.!?])\s+', text)
            return ' '.join(sentences[:5]) if sentences else text[:500]
    
    def _generate_executive_summary(self, detailed_summary: str, themes: List[str]) -> str:
        """Generate a brief executive summary (2-3 sentences)"""
        
        # If we have a base summarizer, use it on the detailed summary
        if self.base_summarizer:
            try:
                return self.base_summarizer.summarize(
                    detailed_summary, 
                    max_length=80, 
                    min_length=30
                )
            except Exception as e:
                logger.warning(f"Base summarizer failed for executive: {e}")
        
        # Fallback: Extract first 2 sentences from detailed summary
        sentences = re.split(r'(?<=[.!?])\s+', detailed_summary)
        
        if len(sentences) >= 2:
            return ' '.join(sentences[:2])
        elif sentences:
            return sentences[0]
        else:
            # Create from themes
            if themes:
                return f"This document covers key topics including {', '.join(themes[:3]).lower()}."
            return detailed_summary[:200] + "..." if len(detailed_summary) > 200 else detailed_summary
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Simple entity extraction"""
        entities = {
            'PERSON': [],
            'ORGANIZATION': [],
            'LOCATION': [],
            'OTHER': []
        }
        
        # Find capitalized sequences
        pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        matches = re.findall(pattern, text)
        
        seen = set()
        for match in matches:
            if match not in seen and len(match) > 2:
                seen.add(match)
                entities['OTHER'].append(match)
        
        return entities
    
    def _update_progress(self, callback: Optional[Callable], message: str, progress: float):
        """Update progress if callback provided"""
        if callback:
            try:
                callback(message, progress)
            except Exception:
                pass


def create_multi_level_summarizer(base_summarizer=None) -> MultiLevelSummarizer:
    """Factory function to create MultiLevelSummarizer"""
    return MultiLevelSummarizer(base_summarizer)
