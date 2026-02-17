"""
Summary orchestration module
Coordinates the entire summarization pipeline: chunking, summarization, and combining
"""
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging

from .preprocessing import TextPreprocessor, create_preprocessor
from .chunking import TextChunker, TextChunk, ChunkConfig, create_chunker
from .summarizer import BaseSummarizer, SummarizerFactory, SummarizationConfig

logger = logging.getLogger(__name__)


class SummaryStyle(Enum):
    """Summary output styles"""
    PARAGRAPH = "paragraph"
    BULLETS = "bullets"
    NUMBERED = "numbered"


@dataclass
class OrchestrationConfig:
    """Configuration for summary orchestration"""
    # Preprocessing settings
    min_sentence_length: int = 10
    max_sentence_length: int = 1000
    
    # Chunking settings - optimized for speed
    chunk_size: int = 600   # Smaller chunks for faster processing
    chunk_overlap: int = 100  # Less overlap for speed
    chunk_unit: str = "words"
    preserve_sentences: bool = True
    
    # Summarization settings - DistilBART for speed + meaningful quality
    model_type: str = "huggingface"
    model_name: str = "sshleifer/distilbart-cnn-12-6"
    summary_length: int = 130  # Optimized for speed
    summary_min_length: int = 40  # Reduced minimum
    device: str = "cpu"
    
    # Output settings
    style: SummaryStyle = SummaryStyle.PARAGRAPH
    combine_method: str = "concatenate"  # Faster - skip re-summarization step
    
    # Fast mode - skip chunking, use extractive + single abstractive pass
    skip_chunking: bool = False  # Enable for faster processing
    extractive_sentence_count: int = 15  # Top sentences for extractive step
    
    # Progress callback
    progress_callback: Optional[Callable[[str, float], None]] = None


@dataclass
class SummaryResult:
    """Result of summarization process"""
    final_summary: str
    chunk_summaries: List[Dict] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)
    statistics: Dict = field(default_factory=dict)


class SummaryOrchestrator:
    """
    Orchestrates the complete summarization pipeline
    """
    
    def __init__(self, config: OrchestrationConfig, summarizer: Optional['BaseSummarizer'] = None):
        """
        Initialize the orchestrator
        
        Args:
            config: OrchestrationConfig object
            summarizer: Optional pre-existing summarizer instance (for caching)
        """
        self.config = config
        
        # Initialize components
        self.preprocessor = create_preprocessor({
            'min_sentence_length': config.min_sentence_length,
            'max_sentence_length': config.max_sentence_length
        })
        
        self.chunker = create_chunker(
            chunk_size=config.chunk_size,
            overlap=config.chunk_overlap,
            unit=config.chunk_unit,
            preserve_sentences=config.preserve_sentences
        )
        
        # Use provided summarizer or create new one
        if summarizer is not None:
            self.summarizer = summarizer
        else:
            # Initialize summarizer
            sum_config = SummarizationConfig(
                model_name=config.model_name,
                max_length=config.summary_length,
                min_length=config.summary_min_length
            )
            self.summarizer = SummarizerFactory.create_summarizer(
                model_type=config.model_type,
                config=sum_config,
                device=config.device
            )
    
    def summarize(self, text: str) -> SummaryResult:
        """
        Complete summarization pipeline
        
        Args:
            text: Input text to summarize
            
        Returns:
            SummaryResult object with summary and metadata
        """
        # Use fast direct mode if skip_chunking is enabled
        if self.config.skip_chunking:
            return self._summarize_direct(text)
        
        try:
            # Step 1: Preprocessing
            self._update_progress("Preprocessing text...", 0.1)
            preprocessed = self.preprocessor.preprocess(text, include_stats=True)
            
            # Step 2: Chunking
            self._update_progress("Chunking text...", 0.2)
            chunks = self.chunker.chunk_text(
                preprocessed['normalized_text'],
                preprocessed['sentences']
            )
            
            chunk_summary_stats = self.chunker.get_chunk_summary(chunks)
            
            # Step 3: Summarize chunks
            self._update_progress("Generating summaries...", 0.3)
            chunk_summaries = self._summarize_chunks(chunks)
            
            # Step 4: Combine summaries
            self._update_progress("Combining summaries...", 0.8)
            final_summary = self._combine_summaries(chunk_summaries)
            
            # Step 5: Post-process
            self._update_progress("Finalizing...", 0.9)
            final_summary = self._post_process_summary(final_summary)
            
            # Step 6: Format output
            formatted_summary = self._format_summary(final_summary)
            
            self._update_progress("Complete!", 1.0)
            
            # Build result
            result = SummaryResult(
                final_summary=formatted_summary,
                chunk_summaries=chunk_summaries,
                metadata={
                    'language': preprocessed['language'],
                    'num_chunks': len(chunks),
                    'combine_method': self.config.combine_method,
                    'style': self.config.style.value
                },
                statistics={
                    'original_length': preprocessed['statistics']['total_words'],
                    'summary_length': len(formatted_summary.split()),
                    'compression_ratio': preprocessed['statistics']['total_words'] / len(formatted_summary.split()),
                    **chunk_summary_stats,
                    **preprocessed['statistics']
                }
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error in summarization pipeline: {e}")
            raise
    
    def _summarize_direct(self, text: str) -> SummaryResult:
        """
        Fast direct summarization without chunking.
        Uses extractive selection + single abstractive pass.
        
        Args:
            text: Input text to summarize
            
        Returns:
            SummaryResult object
        """
        import re
        from collections import Counter
        
        try:
            # Step 1: Preprocess
            self._update_progress("Preprocessing...", 0.1)
            preprocessed = self.preprocessor.preprocess(text, include_stats=True)
            clean_text = preprocessed['normalized_text']
            sentences = preprocessed['sentences']
            
            if not sentences:
                return SummaryResult(
                    final_summary="No content to summarize.",
                    metadata={'mode': 'direct', 'error': 'no_sentences'}
                )
            
            # Step 2: Fast extractive selection (TF-based scoring)
            self._update_progress("Extracting key sentences...", 0.3)
            
            # Tokenize and score
            stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                        'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
                        'as', 'and', 'but', 'or', 'this', 'that', 'it', 'its'}
            
            # Calculate word frequencies
            words = re.findall(r'\b[a-zA-Z]+\b', clean_text.lower())
            word_freq = Counter(w for w in words if w not in stopwords and len(w) > 2)
            
            # Score sentences
            scored_sentences = []
            for i, sent in enumerate(sentences):
                sent_words = re.findall(r'\b[a-zA-Z]+\b', sent.lower())
                if len(sent_words) < 5:  # Skip very short sentences
                    continue
                
                # TF score + position bonus (early sentences often important)
                score = sum(word_freq.get(w, 0) for w in sent_words if w not in stopwords)
                score = score / (len(sent_words) ** 0.5)  # Normalize by length
                position_bonus = 1.0 + (0.5 if i < 3 else 0.2 if i < 10 else 0)  # Boost early sentences
                score *= position_bonus
                
                scored_sentences.append((i, score, sent))
            
            # Get top sentences
            top_n = min(self.config.extractive_sentence_count, len(scored_sentences))
            top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:top_n]
            # Restore original order for coherence
            top_sentences = sorted(top_sentences, key=lambda x: x[0])
            
            extract_text = ' '.join(sent for _, _, sent in top_sentences)
            
            # Step 3: Single abstractive pass on the extract
            self._update_progress("Generating summary...", 0.5)
            
            # If extract is short enough, run abstractive directly
            if len(extract_text.split()) < 800:
                try:
                    final_summary = self.summarizer.summarize(
                        extract_text,
                        max_length=self.config.summary_length,
                        min_length=self.config.summary_min_length
                    )
                except Exception as e:
                    logger.warning(f"Abstractive pass failed, using extractive: {e}")
                    final_summary = extract_text
            else:
                # Extract is still long, just use extractive result
                final_summary = extract_text
            
            # Step 4: Post-process and format
            self._update_progress("Finalizing...", 0.9)
            final_summary = self._post_process_summary(final_summary)
            formatted_summary = self._format_summary(final_summary)
            
            self._update_progress("Complete!", 1.0)
            
            return SummaryResult(
                final_summary=formatted_summary,
                chunk_summaries=[],  # No chunks in direct mode
                metadata={
                    'language': preprocessed.get('language', 'en'),
                    'mode': 'direct',
                    'extractive_sentences': top_n,
                    'style': self.config.style.value
                },
                statistics={
                    'original_length': preprocessed['statistics']['total_words'],
                    'extract_length': len(extract_text.split()),
                    'summary_length': len(formatted_summary.split()),
                    'compression_ratio': preprocessed['statistics']['total_words'] / max(1, len(formatted_summary.split())),
                    **preprocessed['statistics']
                }
            )
            
        except Exception as e:
            logger.error(f"Error in direct summarization: {e}")
            raise
    
    def recombine_summaries(self, chunk_summaries: List[Dict]) -> SummaryResult:
        """
        Recombine existing chunk summaries with new settings (style, etc.)
        skipping the expensive chunk summarization step.
        """
        try:
            self._update_progress("Re-combining summaries...", 0.1)
            
            # Step 1: Combine summaries
            final_summary = self._combine_summaries(chunk_summaries)
            
            # Step 2: Post-process
            self._update_progress("Finalizing...", 0.6)
            final_summary = self._post_process_summary(final_summary)
            
            # Step 3: Format output
            formatted_summary = self._format_summary(final_summary)
            
            self._update_progress("Complete!", 1.0)
            
            # Build result
            # Note: We might miss some original metadata if not passed, but we reconstruct what we can
            result = SummaryResult(
                final_summary=formatted_summary,
                chunk_summaries=chunk_summaries,
                metadata={
                    'combine_method': self.config.combine_method,
                    'style': self.config.style.value,
                    'is_recombination': True
                },
                statistics={
                    'summary_length': len(formatted_summary.split()),
                    'chunk_count': len(chunk_summaries)
                }
            )
            return result

        except Exception as e:
            logger.error(f"Error in recombination: {e}")
            raise

    def _summarize_chunks(self, chunks: List[TextChunk]) -> List[Dict]:
        """
        Summarize individual chunks
        
        Args:
            chunks: List of TextChunk objects
            
        Returns:
            List of dictionaries with chunk summaries
        """
        chunk_summaries = []
        
        for i, chunk in enumerate(chunks):
            progress = 0.3 + (0.5 * (i + 1) / len(chunks))
            self._update_progress(f"Summarizing chunk {i+1}/{len(chunks)}...", progress)
            
            try:
                summary = self.summarizer.summarize(chunk.content)
                
                chunk_summaries.append({
                    'chunk_id': chunk.id,
                    'summary': summary,
                    'original_length': chunk.token_count,
                    'summary_length': len(summary.split()),
                    'start_position': chunk.start_position,
                    'end_position': chunk.end_position
                })
            except Exception as e:
                logger.warning(f"Error summarizing chunk {i}: {e}")
                # Use fallback or skip
                chunk_summaries.append({
                    'chunk_id': chunk.id,
                    'summary': chunk.content[:200] + "...",  # Fallback to truncation
                    'original_length': chunk.token_count,
                    'summary_length': 0,
                    'error': str(e)
                })
        
        return chunk_summaries
    
    def _combine_summaries(self, chunk_summaries: List[Dict]) -> str:
        """
        Combine chunk summaries into final summary
        
        Args:
            chunk_summaries: List of chunk summary dictionaries
            
        Returns:
            Combined summary text
        """
        if not chunk_summaries:
            return ""
        
        if self.config.combine_method == "concatenate":
            # Simple concatenation
            summaries = [cs['summary'] for cs in chunk_summaries]
            return ' '.join(summaries)
        
        elif self.config.combine_method == "summarize_again":
            # Summarize the summaries
            combined_text = ' '.join([cs['summary'] for cs in chunk_summaries])
            
            # If combined text is still long, summarize again
            if len(combined_text.split()) > 500:
                try:
                    return self.summarizer.summarize(
                        combined_text,
                        max_length=self.config.summary_length * 2,
                        min_length=self.config.summary_min_length
                    )
                except Exception as e:
                    logger.warning(f"Error in recursive summarization: {e}")
                    return combined_text
            else:
                return combined_text
        
        else:
            # Default to concatenation
            return ' '.join([cs['summary'] for cs in chunk_summaries])
    
    def _post_process_summary(self, summary: str) -> str:
        """
        Post-process summary for readability and quality
        
        Args:
            summary: Raw summary text
            
        Returns:
            Post-processed summary
        """
        import re
        
        # Remove any remaining citation artifacts
        summary = re.sub(r'\[\d+(?:[-,]\d+)*\]', '', summary)
        summary = re.sub(r'\(\d+(?:[-,]\d+)*\)', '', summary)
        
        # Remove bullet point artifacts
        summary = summary.replace(' • ', '. ')
        summary = re.sub(r'^[•●○■□▪]\s*', '', summary, flags=re.MULTILINE)
        
        # Remove isolated letters/numbers that might be list markers
        summary = re.sub(r'^\s*[a-z]\)\s*', '', summary, flags=re.MULTILINE)
        summary = re.sub(r'^\s*\d+\)\s*', '', summary, flags=re.MULTILINE)
        
        # Remove URLs
        summary = re.sub(r'https?://[^\s]+', '', summary)
        
        # Fix fragmented sentences (sentences starting with lowercase after period)
        summary = re.sub(r'\.\s+([a-z])', lambda m: '. ' + m.group(1).upper(), summary)
        
        # Remove incomplete parenthetical statements
        summary = re.sub(r'\([^)]*$', '', summary)  # Unclosed at end
        summary = re.sub(r'^[^(]*\)', '', summary)  # Unopened at start
        
        # Remove extra whitespace
        summary = ' '.join(summary.split())
        
        # Ensure proper sentence spacing
        summary = re.sub(r'\.([A-Z])', r'. \1', summary)
        summary = re.sub(r'\?([A-Z])', r'? \1', summary)
        summary = re.sub(r'!([A-Z])', r'! \1', summary)
        
        # Remove orphaned punctuation
        summary = re.sub(r'\s+[.,:;]', '', summary)
        summary = re.sub(r'^[.,:;]\s*', '', summary)
        
        # Remove duplicate punctuation
        summary = re.sub(r'\.{2,}', '.', summary)
        summary = re.sub(r',{2,}', ',', summary)
        
        # Capitalize first letter
        if summary:
            summary = summary[0].upper() + summary[1:]
        
        # Ensure ends with punctuation
        if summary and summary[-1] not in '.!?':
            # Try to find the last complete sentence
            last_period = max(summary.rfind('.'), summary.rfind('!'), summary.rfind('?'))
            if last_period > len(summary) * 0.7:
                summary = summary[:last_period + 1]
            else:
                summary += '.'
        
        # Final cleanup - remove any remaining weird characters
        summary = re.sub(r'[^\w\s.,;:!?\'\"-]', '', summary)
        
        return summary.strip()
    
    def _format_summary(self, summary: str) -> str:
        """
        Format summary according to style
        
        Args:
            summary: Summary text
            
        Returns:
            Formatted summary
        """
        if self.config.style == SummaryStyle.PARAGRAPH:
            return summary
        
        elif self.config.style == SummaryStyle.BULLETS:
            # Split into sentences
            sentences = summary.split('. ')
            sentences = [s.strip() for s in sentences if s.strip()]
            
            # Add bullet points
            bullets = ['• ' + s if not s.endswith('.') else '• ' + s for s in sentences]
            return '\n'.join(bullets)
        
        elif self.config.style == SummaryStyle.NUMBERED:
            # Split into sentences
            sentences = summary.split('. ')
            sentences = [s.strip() for s in sentences if s.strip()]
            
            # Add numbers
            numbered = [f"{i+1}. {s}" if not s.endswith('.') else f"{i+1}. {s}" 
                       for i, s in enumerate(sentences)]
            return '\n'.join(numbered)
        
        else:
            return summary
    
    def _update_progress(self, message: str, progress: float):
        """
        Update progress if callback is provided
        
        Args:
            message: Progress message
            progress: Progress value (0.0 to 1.0)
        """
        if self.config.progress_callback:
            try:
                self.config.progress_callback(message, progress)
            except Exception as e:
                logger.warning(f"Error in progress callback: {e}")


def create_orchestrator(config_dict: Optional[Dict] = None, summarizer = None) -> SummaryOrchestrator:
    """
    Factory function to create SummaryOrchestrator
    
    Args:
        config_dict: Optional configuration dictionary
        summarizer: Optional pre-existing summarizer instance (for caching)
        
    Returns:
        SummaryOrchestrator instance
    """
    if config_dict is None:
        config_dict = {}
    
    # Convert style string to enum if needed
    style = config_dict.get('style', 'paragraph')
    if isinstance(style, str):
        style = SummaryStyle(style.lower())
    
    config = OrchestrationConfig(
        min_sentence_length=config_dict.get('min_sentence_length', 10),
        max_sentence_length=config_dict.get('max_sentence_length', 1000),
        chunk_size=config_dict.get('chunk_size', 1000),
        chunk_overlap=config_dict.get('chunk_overlap', 100),
        chunk_unit=config_dict.get('chunk_unit', 'words'),
        preserve_sentences=config_dict.get('preserve_sentences', True),
        model_type=config_dict.get('model_type', 'huggingface'),
        model_name=config_dict.get('model_name', 'sshleifer/distilbart-cnn-12-6'),
        summary_length=config_dict.get('summary_length', 150),
        summary_min_length=config_dict.get('summary_min_length', 50),
        device=config_dict.get('device', 'cpu'),
        style=style,
        combine_method=config_dict.get('combine_method', 'concatenate'),
        skip_chunking=config_dict.get('skip_chunking', True),  # Default to fast mode
        extractive_sentence_count=config_dict.get('extractive_sentence_count', 15),
        progress_callback=config_dict.get('progress_callback')
    )
    
    return SummaryOrchestrator(config, summarizer=summarizer)
