"""
Text chunking module for handling long documents
Implements configurable chunk size and overlap for optimal summarization
"""
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ChunkConfig:
    """Configuration for text chunking"""
    chunk_size: int = 1000  # tokens/words per chunk
    overlap: int = 100  # overlap between chunks
    unit: str = "words"  # "words" or "chars"
    preserve_sentences: bool = True  # Try to keep sentences intact


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata"""
    id: int
    content: str
    start_position: int
    end_position: int
    token_count: int
    sentence_count: int
    overlap_with_previous: bool = False
    overlap_with_next: bool = False


class TextChunker:
    """
    Handles chunking of long texts for summarization
    """
    
    def __init__(self, config: Optional[ChunkConfig] = None):
        """
        Initialize the chunker
        
        Args:
            config: ChunkConfig object with chunking parameters
        """
        self.config = config if config else ChunkConfig()
    
    def chunk_text(self, text: str, sentences: Optional[List[str]] = None) -> List[TextChunk]:
        """
        Chunk text into smaller pieces based on configuration
        
        Args:
            text: Full text to chunk
            sentences: Optional pre-segmented sentences
            
        Returns:
            List of TextChunk objects
        """
        if self.config.preserve_sentences and sentences:
            return self._chunk_by_sentences(sentences, text)
        elif self.config.unit == "words":
            return self._chunk_by_words(text)
        else:
            return self._chunk_by_chars(text)
    
    def _chunk_by_sentences(self, sentences: List[str], original_text: str) -> List[TextChunk]:
        """
        Chunk text by preserving sentence boundaries
        
        Args:
            sentences: List of sentences
            original_text: Original text for position tracking
            
        Returns:
            List of TextChunk objects
        """
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_id = 0
        
        # Track position in original text
        current_position = 0
        
        for i, sentence in enumerate(sentences):
            sentence_size = self._get_size(sentence)
            
            # If adding this sentence would exceed chunk size and we have content
            if current_size + sentence_size > self.config.chunk_size and current_chunk:
                # Create chunk from current sentences
                chunk_content = ' '.join(current_chunk)
                chunk_start = current_position - sum(len(s) + 1 for s in current_chunk)
                
                chunks.append(TextChunk(
                    id=chunk_id,
                    content=chunk_content,
                    start_position=max(0, chunk_start),
                    end_position=current_position,
                    token_count=current_size,
                    sentence_count=len(current_chunk),
                    overlap_with_previous=(chunk_id > 0 and self.config.overlap > 0),
                    overlap_with_next=True
                ))
                
                chunk_id += 1
                
                # Calculate overlap: keep last N words/sentences
                overlap_size = 0
                overlap_sentences = []
                for s in reversed(current_chunk):
                    s_size = self._get_size(s)
                    if overlap_size + s_size <= self.config.overlap:
                        overlap_sentences.insert(0, s)
                        overlap_size += s_size
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_size = overlap_size
            
            current_chunk.append(sentence)
            current_size += sentence_size
            current_position += len(sentence) + 1  # +1 for space
        
        # Add final chunk
        if current_chunk:
            chunk_content = ' '.join(current_chunk)
            chunk_start = current_position - sum(len(s) + 1 for s in current_chunk)
            
            chunks.append(TextChunk(
                id=chunk_id,
                content=chunk_content,
                start_position=max(0, chunk_start),
                end_position=current_position,
                token_count=current_size,
                sentence_count=len(current_chunk),
                overlap_with_previous=(chunk_id > 0 and self.config.overlap > 0),
                overlap_with_next=False
            ))
        
        return chunks
    
    def _chunk_by_words(self, text: str) -> List[TextChunk]:
        """
        Chunk text by word count
        
        Args:
            text: Text to chunk
            
        Returns:
            List of TextChunk objects
        """
        words = text.split()
        chunks = []
        chunk_id = 0
        
        i = 0
        while i < len(words):
            # Take chunk_size words
            chunk_words = words[i:i + self.config.chunk_size]
            chunk_content = ' '.join(chunk_words)
            
            # Calculate position
            start_pos = len(' '.join(words[:i]))
            end_pos = start_pos + len(chunk_content)
            
            # Count sentences (rough estimate)
            sentence_count = chunk_content.count('.') + chunk_content.count('!') + chunk_content.count('?')
            
            chunks.append(TextChunk(
                id=chunk_id,
                content=chunk_content,
                start_position=start_pos,
                end_position=end_pos,
                token_count=len(chunk_words),
                sentence_count=max(1, sentence_count),
                overlap_with_previous=(chunk_id > 0 and self.config.overlap > 0),
                overlap_with_next=(i + self.config.chunk_size < len(words))
            ))
            
            chunk_id += 1
            # Move forward by (chunk_size - overlap)
            i += (self.config.chunk_size - self.config.overlap)
        
        return chunks
    
    def _chunk_by_chars(self, text: str) -> List[TextChunk]:
        """
        Chunk text by character count
        
        Args:
            text: Text to chunk
            
        Returns:
            List of TextChunk objects
        """
        chunks = []
        chunk_id = 0
        
        i = 0
        while i < len(text):
            # Take chunk_size characters
            chunk_content = text[i:i + self.config.chunk_size]
            
            # Try to end at sentence boundary if possible
            if i + self.config.chunk_size < len(text):
                # Look for sentence ending within last 100 chars
                for end_char in ['.', '!', '?']:
                    last_occurrence = chunk_content.rfind(end_char)
                    if last_occurrence > len(chunk_content) - 100:
                        chunk_content = chunk_content[:last_occurrence + 1]
                        break
            
            # Count words and sentences
            word_count = len(chunk_content.split())
            sentence_count = chunk_content.count('.') + chunk_content.count('!') + chunk_content.count('?')
            
            chunks.append(TextChunk(
                id=chunk_id,
                content=chunk_content.strip(),
                start_position=i,
                end_position=i + len(chunk_content),
                token_count=word_count,
                sentence_count=max(1, sentence_count),
                overlap_with_previous=(chunk_id > 0 and self.config.overlap > 0),
                overlap_with_next=(i + self.config.chunk_size < len(text))
            ))
            
            chunk_id += 1
            # Move forward by (chunk_size - overlap)
            i += (self.config.chunk_size - self.config.overlap)
        
        return chunks
    
    def _get_size(self, text: str) -> int:
        """
        Get the size of text based on configured unit
        
        Args:
            text: Text to measure
            
        Returns:
            Size in configured units
        """
        if self.config.unit == "words":
            return len(text.split())
        else:
            return len(text)
    
    def get_chunk_summary(self, chunks: List[TextChunk]) -> Dict:
        """
        Get summary information about chunks
        
        Args:
            chunks: List of TextChunk objects
            
        Returns:
            Dictionary with chunk statistics
        """
        if not chunks:
            return {
                'total_chunks': 0,
                'avg_chunk_size': 0,
                'total_tokens': 0,
                'total_sentences': 0
            }
        
        total_tokens = sum(chunk.token_count for chunk in chunks)
        total_sentences = sum(chunk.sentence_count for chunk in chunks)
        
        return {
            'total_chunks': len(chunks),
            'avg_chunk_size': total_tokens / len(chunks),
            'total_tokens': total_tokens,
            'total_sentences': total_sentences,
            'min_chunk_size': min(chunk.token_count for chunk in chunks),
            'max_chunk_size': max(chunk.token_count for chunk in chunks),
            'chunks_with_overlap': sum(1 for chunk in chunks if chunk.overlap_with_previous)
        }


def create_chunker(
    chunk_size: int = 1000,
    overlap: int = 100,
    unit: str = "words",
    preserve_sentences: bool = True
) -> TextChunker:
    """
    Factory function to create a configured TextChunker
    
    Args:
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
        unit: Unit for measurement ("words" or "chars")
        preserve_sentences: Whether to preserve sentence boundaries
        
    Returns:
        Configured TextChunker instance
    """
    config = ChunkConfig(
        chunk_size=chunk_size,
        overlap=overlap,
        unit=unit,
        preserve_sentences=preserve_sentences
    )
    return TextChunker(config)
