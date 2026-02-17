"""
Summarization model integration module
Provides abstraction for different summarization models (Hugging Face, APIs, etc.)
Enhanced for professional-grade summary quality.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable, Tuple
from dataclasses import dataclass, field
import logging
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SummarizationConfig:
    """Configuration for summarization models"""
    # Default to DistilBART for best speed/quality balance
    model_name: str = "sshleifer/distilbart-cnn-12-6"
    max_length: int = 130  # Optimized for faster generation
    min_length: int = 40   # Reduced for speed
    do_sample: bool = False
    temperature: float = 1.0
    top_k: int = 50
    top_p: float = 1.0
    num_beams: int = 1  # Greedy decoding for max speed (2-3x faster)
    length_penalty: float = 1.0  # Neutral for greedy
    early_stopping: bool = False  # Not used with greedy (num_beams=1)
    no_repeat_ngram_size: int = 3
    # Enhanced settings for better quality
    repetition_penalty: float = 1.2
    encoder_repetition_penalty: float = 1.0
    diversity_penalty: float = 0.0
    preserve_key_entities: bool = False  # Disabled for speed
    quality_threshold: float = 0.3  # Minimum ROUGE-1 score to accept
    # Hybrid (extractive -> optional light abstractive) options for speed+quality
    use_hybrid: bool = True
    abstractive_model: str = "sshleifer/distilbart-cnn-12-6"
    max_extract_sentences: int = 5  # More context for better abstractive output
    abstractive_num_beams: int = 1  # Greedy for speed
    abstractive_max_length: int = 100  # Slightly longer for coherence
    # Optional external abstractive service URL (fastapi) to offload heavy models
    abstractive_service_url: Optional[str] = None


class BaseSummarizer(ABC):
    """
    Abstract base class for summarization models
    """
    
    def __init__(self, config: SummarizationConfig):
        """
        Initialize the summarizer
        
        Args:
            config: SummarizationConfig object
        """
        self.config = config
    
    @abstractmethod
    def summarize(self, text: str, **kwargs) -> str:
        """
        Generate summary for given text
        
        Args:
            text: Input text to summarize
            **kwargs: Additional parameters
            
        Returns:
            Generated summary
        """
        pass
    
    @abstractmethod
    def summarize_batch(self, texts: List[str], **kwargs) -> List[str]:
        """
        Generate summaries for multiple texts
        
        Args:
            texts: List of input texts
            **kwargs: Additional parameters
            
        Returns:
            List of generated summaries
        """
        pass


class HuggingFaceSummarizer(BaseSummarizer):
    """
    Hugging Face Transformers-based summarization
    Enhanced with better generation and post-processing
    """
    
    def __init__(self, config: SummarizationConfig, device: str = "cpu"):
        """
        Initialize Hugging Face summarizer
        
        Args:
            config: SummarizationConfig object
            device: Device to run model on ("cpu" or "cuda")
        """
        super().__init__(config)
        self.device = device
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """Load the Hugging Face model and tokenizer"""
        try:
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
            import torch
            
            logger.info(f"Loading model: {self.config.model_name}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.config.model_name)
            
            # Move to appropriate device
            if self.device == "cuda" and torch.cuda.is_available():
                self.model = self.model.cuda()
                logger.info("Model loaded on GPU")
            else:
                self.model = self.model.cpu()
                logger.info("Model loaded on CPU")
            
            self.model.eval()
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def _extract_key_entities(self, text: str) -> List[str]:
        """Extract key entities and important terms from text"""
        # Simple extraction based on capitalized words and frequent terms
        words = text.split()
        capitalized = set()
        word_freq = {}
        
        for word in words:
            clean_word = re.sub(r'[^\w]', '', word)
            if clean_word and clean_word[0].isupper() and len(clean_word) > 2:
                capitalized.add(clean_word)
            if clean_word.lower():
                word_freq[clean_word.lower()] = word_freq.get(clean_word.lower(), 0) + 1
        
        # Get frequent important words
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had',
                     'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must',
                     'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as', 'and', 'but', 'or'}
        
        important = [word for word, count in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
                    if count > 2 and word not in stopwords and len(word) > 3][:20]
        
        return list(capitalized) + important
    
    def _post_process_summary(self, summary: str, original_text: str) -> str:
        """Enhanced post-processing for better quality"""
        # Clean up common issues
        summary = summary.strip()
        
        # Fix sentence spacing
        summary = re.sub(r'\.([A-Z])', r'. \1', summary)
        summary = re.sub(r'\s+', ' ', summary)
        
        # Remove incomplete sentences at the end
        sentences = re.split(r'(?<=[.!?])\s+', summary)
        if sentences:
            last_sent = sentences[-1]
            if not last_sent.endswith(('.', '!', '?')):
                # Try to complete or remove
                if len(sentences) > 1:
                    sentences = sentences[:-1]
        
        summary = ' '.join(sentences)
        
        # Capitalize first letter
        if summary:
            summary = summary[0].upper() + summary[1:]
        
        # Ensure proper ending
        if summary and summary[-1] not in '.!?':
            summary += '.'
        
        return summary
    
    def summarize(self, text: str, **kwargs) -> str:
        """
        Generate summary for given text
        
        Args:
            text: Input text to summarize
            **kwargs: Override config parameters
            
        Returns:
            Generated summary
        """
        try:
            import torch
            
            # Extract key entities for potential use
            key_entities = self._extract_key_entities(text) if self.config.preserve_key_entities else []
            
            # Prepare inputs
            inputs = self.tokenizer(
                text,
                max_length=1024,
                truncation=True,
                return_tensors="pt"
            )
            
            # Move to device
            if self.device == "cuda" and torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}
            
            # Get generation parameters (allow override via kwargs)
            gen_kwargs = {
                'max_length': kwargs.get('max_length', self.config.max_length),
                'min_length': kwargs.get('min_length', self.config.min_length),
                'do_sample': kwargs.get('do_sample', self.config.do_sample),
                'temperature': kwargs.get('temperature', self.config.temperature),
                'top_k': kwargs.get('top_k', self.config.top_k),
                'top_p': kwargs.get('top_p', self.config.top_p),
                'num_beams': kwargs.get('num_beams', self.config.num_beams),
                'length_penalty': kwargs.get('length_penalty', self.config.length_penalty),
                'early_stopping': kwargs.get('early_stopping', self.config.early_stopping),
                'no_repeat_ngram_size': kwargs.get('no_repeat_ngram_size', self.config.no_repeat_ngram_size),
                'repetition_penalty': kwargs.get('repetition_penalty', self.config.repetition_penalty),
            }
            
            # Generate summary
            with torch.no_grad():
                summary_ids = self.model.generate(**inputs, **gen_kwargs)
            
            # Decode summary
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Post-process for quality
            summary = self._post_process_summary(summary, text)
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Error during summarization: {e}")
            raise
    
    def summarize_batch(self, texts: List[str], **kwargs) -> List[str]:
        """
        Generate summaries for multiple texts
        
        Args:
            texts: List of input texts
            **kwargs: Override config parameters
            
        Returns:
            List of generated summaries
        """
        try:
            import torch
            
            # Prepare batch inputs
            inputs = self.tokenizer(
                texts,
                max_length=1024,
                truncation=True,
                padding=True,
                return_tensors="pt"
            )
            
            # Move to device
            if self.device == "cuda" and torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}
            
            # Get generation parameters
            gen_kwargs = {
                'max_length': kwargs.get('max_length', self.config.max_length),
                'min_length': kwargs.get('min_length', self.config.min_length),
                'do_sample': kwargs.get('do_sample', self.config.do_sample),
                'num_beams': kwargs.get('num_beams', self.config.num_beams),
                'length_penalty': kwargs.get('length_penalty', self.config.length_penalty),
                'early_stopping': kwargs.get('early_stopping', self.config.early_stopping),
                'no_repeat_ngram_size': kwargs.get('no_repeat_ngram_size', self.config.no_repeat_ngram_size)
            }
            
            # Generate summaries
            with torch.no_grad():
                summary_ids = self.model.generate(**inputs, **gen_kwargs)
            
            # Decode summaries
            summaries = [
                self.tokenizer.decode(ids, skip_special_tokens=True).strip()
                for ids in summary_ids
            ]
            
            return summaries
            
        except Exception as e:
            logger.error(f"Error during batch summarization: {e}")
            raise


class SimpleSummarizer(BaseSummarizer):
    """
    Enhanced extractive summarizer using TF-IDF scoring and sentence position.
    Provides high-quality extractive summaries with improved coherence.
    """
    
    def __init__(self, config: SummarizationConfig):
        """Initialize enhanced extractive summarizer"""
        super().__init__(config)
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
            'and', 'but', 'or', 'because', 'if', 'while', 'although', 'this',
            'that', 'these', 'those', 'it', 'its', 'he', 'she', 'they', 'them',
            'his', 'her', 'their', 'what', 'which', 'who', 'whom', 'whose',
            'also', 'however', 'therefore', 'thus', 'hence', 'moreover', 'furthermore',
            'additionally', 'besides', 'meanwhile', 'nevertheless', 'nonetheless',
            'said', 'says', 'say', 'according', 'like', 'even', 'still', 'yet'
        }
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize and clean text"""
        text = text.lower()
        words = re.findall(r'\b[a-z]+\b', text)
        return [w for w in words if w not in self.stopwords and len(w) > 2]
    
    def _calculate_tf(self, tokens: List[str]) -> Dict[str, float]:
        """Calculate term frequency with IDF-like weighting"""
        tf = {}
        total = len(tokens)
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
        
        if total == 0:
            return {}
        
        # Apply logarithmic scaling to reduce impact of very frequent words
        import math
        result = {}
        for k, v in tf.items():
            # TF with diminishing returns for very frequent terms
            freq = v / total
            # Boost words that appear moderately (not too rare, not too common)
            if 2 <= v <= total * 0.1:
                freq *= 1.5  # Boost moderately frequent terms
            elif v > total * 0.2:
                freq *= 0.7  # Reduce very common terms
            result[k] = freq
        
        return result
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences with better handling"""
        # First clean the text of academic artifacts
        text = re.sub(r'\[\d+(?:[-,]\d+)*\]', '', text)  # Remove citations
        text = re.sub(r'\([A-Z][a-z]+(?:\s+et\s+al\.?)?,?\s*\d{4}\)', '', text)  # Remove references
        text = text.replace(' • ', '. ')  # Convert bullet artifacts to periods
        text = re.sub(r'^[•●○■□]\s*', '', text, flags=re.MULTILINE)  # Remove bullet points
        
        # Handle common abbreviations
        text = re.sub(r'Mr\.', 'Mr', text)
        text = re.sub(r'Mrs\.', 'Mrs', text)
        text = re.sub(r'Dr\.', 'Dr', text)
        text = re.sub(r'Prof\.', 'Prof', text)
        text = re.sub(r'Inc\.', 'Inc', text)
        text = re.sub(r'Ltd\.', 'Ltd', text)
        text = re.sub(r'etc\.', 'etc', text)
        text = re.sub(r'e\.g\.', 'eg', text)
        text = re.sub(r'i\.e\.', 'ie', text)
        text = re.sub(r'vs\.', 'vs', text)
        text = re.sub(r'Fig\.', 'Fig', text)
        text = re.sub(r'Eq\.', 'Eq', text)
        
        # Split on sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
        
        # Clean sentences
        cleaned = []
        for sent in sentences:
            sent = sent.strip()
            
            # Skip very short sentences
            if len(sent) < 25:
                continue
            
            # Skip sentences that look like references or citations
            if re.match(r'^\[\d', sent) or re.match(r'^\d+\.?\s*[A-Z][a-z]+,', sent):
                continue
            
            # Skip sentences with too many numbers (likely tables/data)
            num_count = len(re.findall(r'\d', sent))
            if num_count > len(sent) * 0.3:
                continue
            
            # Skip sentences that are mostly special characters
            alpha_count = len(re.findall(r'[a-zA-Z]', sent))
            if alpha_count < len(sent) * 0.5:
                continue
            
            # Restore abbreviations
            sent = sent.replace('Mr ', 'Mr. ')
            sent = sent.replace('Mrs ', 'Mrs. ')
            sent = sent.replace('Dr ', 'Dr. ')
            sent = sent.replace('Prof ', 'Prof. ')
            sent = sent.replace(' eg ', ' e.g. ')
            sent = sent.replace(' ie ', ' i.e. ')
            
            cleaned.append(sent)
        
        return cleaned
    
    def _score_sentences(self, sentences: List[str], word_scores: Dict[str, float]) -> List[Tuple[int, float, str]]:
        """Score sentences based on word importance, position, and quality indicators"""
        scored = []
        num_sentences = len(sentences)
        
        for i, sentence in enumerate(sentences):
            tokens = self._tokenize(sentence)
            if not tokens:
                continue
            
            # Word importance score (weighted average)
            word_score = sum(word_scores.get(t, 0) for t in tokens) / len(tokens)
            
            # Position score - prioritize introduction and key structural positions
            position_score = 0.0
            if i == 0:  # First sentence is often the thesis/introduction
                position_score = 0.4
            elif i < num_sentences * 0.1:  # First 10%
                position_score = 0.25
            elif i < num_sentences * 0.2:  # First 20%
                position_score = 0.15
            elif i >= num_sentences * 0.9:  # Last 10% (conclusion)
                position_score = 0.2
            elif i >= num_sentences * 0.8:  # Last 20%
                position_score = 0.1
            
            # Length score (prefer medium-length, well-formed sentences)
            length = len(sentence.split())
            if 12 <= length <= 30:  # Ideal length for readability
                length_score = 0.2
            elif 8 <= length <= 40:
                length_score = 0.1
            elif length < 8:  # Too short, likely incomplete
                length_score = -0.1
            else:
                length_score = 0.0
            
            # Key phrases that indicate important content
            key_phrases = [
                'importantly', 'significantly', 'notably', 'key', 'main',
                'essential', 'crucial', 'primary', 'fundamental', 'conclusion',
                'result', 'finding', 'therefore', 'consequently', 'thus',
                'demonstrate', 'show', 'prove', 'reveal', 'indicate',
                'propose', 'develop', 'present', 'introduce', 'novel',
                'approach', 'method', 'algorithm', 'framework', 'system',
                'improve', 'reduce', 'increase', 'achieve', 'outperform',
                'first', 'second', 'finally', 'overall', 'summary',
                'purpose', 'goal', 'objective', 'focus', 'explore',
                'discover', 'learn', 'understand', 'explain', 'describe'
            ]
            phrase_bonus = 0.2 if any(p in sentence.lower() for p in key_phrases) else 0.0
            
            # Topic sentence indicators (often start paragraphs)
            topic_indicators = ['the', 'this', 'these', 'our', 'we', 'in this', 'the main']
            if any(sentence.lower().startswith(ind) for ind in topic_indicators):
                phrase_bonus += 0.05
            
            # Penalty for sentences with artifacts or low quality signals
            penalty = 0.0
            if re.search(r'\d{4}[a-z]?\)', sentence):  # Year reference in parentheses
                penalty += 0.15
            if sentence.count(',') > 6:  # Too many commas (likely list or complex clause)
                penalty += 0.15
            if re.search(r'^\d+\.', sentence):  # Starts with number (list item)
                penalty += 0.1
            if sentence.count('(') > 2:  # Too many parentheses
                penalty += 0.1
            if re.search(r'http|www|@', sentence):  # URLs or emails
                penalty += 0.2
            if re.search(r'\[[^\]]+\]', sentence):  # Brackets (citations, references)
                penalty += 0.1
            
            # Bonus for complete, well-formed sentences
            completeness_bonus = 0.0
            if sentence[0].isupper() and sentence[-1] in '.!?':
                completeness_bonus = 0.15
            
            # Coherence bonus: sentences with pronouns reference previous content
            if i > 0 and any(w in sentence.lower().split()[:3] for w in ['this', 'these', 'such', 'the']):
                # Slightly lower score for sentences that depend heavily on context
                completeness_bonus -= 0.05
            
            # Total score
            total_score = word_score + position_score + length_score + phrase_bonus + completeness_bonus - penalty
            scored.append((i, max(0, total_score), sentence))
        
        return scored
    
    def summarize(self, text: str, **kwargs) -> str:
        """
        Generate high-quality extractive summary with improved coherence
        
        Args:
            text: Input text
            **kwargs: Additional parameters
            
        Returns:
            Extractive summary
        """
        target_length = kwargs.get('max_length', self.config.max_length)
        
        # Split into sentences
        sentences = self._split_sentences(text)
        if not sentences:
            return text[:target_length * 6] + "..." if len(text) > target_length * 6 else text
        
        # For very short texts, return as-is
        if len(sentences) <= 3:
            return ' '.join(sentences)
        
        # Calculate TF scores for the document
        all_tokens = self._tokenize(text)
        word_scores = self._calculate_tf(all_tokens)
        
        # Score sentences
        scored_sentences = self._score_sentences(sentences, word_scores)
        
        if not scored_sentences:
            return sentences[0] if sentences else text[:500]
        
        # Sort by score (descending)
        sorted_by_score = sorted(scored_sentences, key=lambda x: x[1], reverse=True)
        
        # Always try to include the first sentence (often introduces the topic)
        first_sentence_idx = 0
        first_in_top = any(idx == 0 for idx, _, _ in sorted_by_score[:5])
        
        # Select sentences until we reach target word count
        selected_indices = set()
        selected_sentences = []
        current_word_count = 0
        
        # Start with first sentence if it's reasonably scored
        if scored_sentences and not first_in_top:
            first_sent = next((s for s in scored_sentences if s[0] == 0), None)
            if first_sent and first_sent[1] > 0.1:  # Include if score is decent
                selected_indices.add(0)
                selected_sentences.append((0, first_sent[2]))
                current_word_count = len(first_sent[2].split())
        
        # Add top-scoring sentences
        for idx, score, sentence in sorted_by_score:
            if idx in selected_indices:
                continue
                
            sent_word_count = len(sentence.split())
            
            # Check if adding this sentence is within limit
            if current_word_count + sent_word_count <= target_length * 1.3:
                selected_indices.add(idx)
                selected_sentences.append((idx, sentence))
                current_word_count += sent_word_count
            
            if current_word_count >= target_length:
                break
        
        # Ensure at least one sentence
        if not selected_sentences and sorted_by_score:
            idx, score, sentence = sorted_by_score[0]
            selected_sentences.append((idx, sentence))
        
        # Sort by original order to maintain coherence
        selected_sentences.sort(key=lambda x: x[0])
        
        # Join sentences with proper spacing
        summary = ' '.join(sent for _, sent in selected_sentences)
        
        # Post-process for quality
        summary = self._post_process(summary)
        
        return summary
    
    def _post_process(self, summary: str) -> str:
        """Post-process the summary for quality"""
        # Clean up any remaining artifacts
        summary = re.sub(r'\[\d+(?:[-,]\d+)*\]', '', summary)  # Remove citations
        summary = re.sub(r'\([A-Z][a-z]+(?:\s+et\s+al\.?)?,?\s*\d{4}\)', '', summary)  # Remove references
        summary = summary.replace(' • ', '. ')
        summary = re.sub(r'[•●○■□]\s*', '', summary)
        
        # Remove URLs
        summary = re.sub(r'https?://[^\s]+', '', summary)
        
        # Clean up whitespace
        summary = ' '.join(summary.split())
        
        # Fix sentence endings
        summary = re.sub(r'\s+\.', '.', summary)
        summary = re.sub(r'\.{2,}', '.', summary)
        
        # Ensure proper ending
        if summary and not summary[-1] in '.!?':
            # Find last sentence ending
            last_period = max(summary.rfind('.'), summary.rfind('!'), summary.rfind('?'))
            if last_period > len(summary) * 0.6:
                summary = summary[:last_period + 1]
            else:
                summary += '.'
        
        # Capitalize first letter
        if summary:
            summary = summary[0].upper() + summary[1:]
        
        # Final cleanup
        summary = re.sub(r'\s+([.,;:!?])', r'\1', summary)  # Remove space before punctuation
        summary = re.sub(r'([.,;:!?])([A-Za-z])', r'\1 \2', summary)  # Add space after punctuation
        
        return summary.strip()
    
    def summarize_batch(self, texts: List[str], **kwargs) -> List[str]:
        """Generate summaries for multiple texts"""
        return [self.summarize(text, **kwargs) for text in texts]


class FastHybridSummarizer(BaseSummarizer):
    """
    Fast hybrid summarizer: extract top sentences using the fast extractive engine
    and optionally run a small abstractive model on the short extract to improve
    coherence. Designed to hit low latency while preserving quality.
    """

    def __init__(self, config: SummarizationConfig, device: str = "cpu"):
        super().__init__(config)
        self.device = device
        self.extractor = SimpleSummarizer(config)
        self._abstractive_tokenizer = None
        self._abstractive_model = None

    def _load_abstractive(self):
        if self._abstractive_model is not None and self._abstractive_tokenizer is not None:
            return
        try:
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
            import torch
            logger.info(f"Loading lightweight abstractive model: {self.config.abstractive_model}")
            self._abstractive_tokenizer = AutoTokenizer.from_pretrained(self.config.abstractive_model)
            self._abstractive_model = AutoModelForSeq2SeqLM.from_pretrained(self.config.abstractive_model)
            if self.device == "cuda" and torch.cuda.is_available():
                self._abstractive_model = self._abstractive_model.cuda()
            else:
                self._abstractive_model = self._abstractive_model.cpu()
            self._abstractive_model.eval()
        except Exception as e:
            logger.warning(f"Could not load abstractive model ({self.config.abstractive_model}): {e}")
            self._abstractive_tokenizer = None
            self._abstractive_model = None

    def summarize(self, text: str, **kwargs) -> str:
        # Fast extractive pass
        sentences = self.extractor._split_sentences(text)
        if not sentences:
            return text[: self.config.max_length * 6] + "..." if len(text) > self.config.max_length * 6 else text

        if len(sentences) <= 3:
            extract_text = ' '.join(sentences)
            return self.extractor._post_process(extract_text)

        all_tokens = self.extractor._tokenize(text)
        word_scores = self.extractor._calculate_tf(all_tokens)
        scored = self.extractor._score_sentences(sentences, word_scores)
        if not scored:
            return sentences[0] if sentences else text[:500]

        sorted_by_score = sorted(scored, key=lambda x: x[1], reverse=True)
        top_n = kwargs.get('max_extract_sentences', self.config.max_extract_sentences)
        top = sorted_by_score[: max(1, int(top_n))]
        # restore original order for coherence
        top_sorted = sorted(top, key=lambda x: x[0])
        extract_text = ' '.join(s for _, _, s in top_sorted)

        # If hybrid abstractive refinement disabled, return cleaned extractive summary
        if not self.config.use_hybrid:
            return self.extractor._post_process(extract_text)

        # Try lightweight abstractive refinement on the short extract
        try:
            # If an external abstractive service is configured, use it (faster isolation)
            if self.config.abstractive_service_url:
                try:
                    import requests
                    payload = {
                        'text': extract_text,
                        'max_length': kwargs.get('abstractive_max_length', self.config.abstractive_max_length),
                        'num_beams': kwargs.get('abstractive_num_beams', self.config.abstractive_num_beams)
                    }
                    resp = requests.post(self.config.abstractive_service_url.rstrip('/') + '/summarize', json=payload, timeout=30)
                    if resp.status_code == 200:
                        data = resp.json()
                        summary = data.get('summary', '').strip()
                        if summary:
                            return self.extractor._post_process(summary)
                except Exception as e:
                    logger.warning(f"External abstractive service call failed: {e}")

            # Fallback: attempt to load local abstractive model
            self._load_abstractive()
            if not self._abstractive_model or not self._abstractive_tokenizer:
                return self.extractor._post_process(extract_text)

            import torch

            inputs = self._abstractive_tokenizer(
                extract_text, truncation=True, padding=True, return_tensors="pt"
            )
            if self.device == "cuda" and torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}

            gen_kwargs = {
                'max_length': kwargs.get('abstractive_max_length', self.config.abstractive_max_length),
                'num_beams': kwargs.get('abstractive_num_beams', self.config.abstractive_num_beams),
                'early_stopping': True,
                'no_repeat_ngram_size': 2,
            }

            with torch.no_grad():
                outputs = self._abstractive_model.generate(**inputs, **gen_kwargs)

            summary = self._abstractive_tokenizer.decode(outputs[0], skip_special_tokens=True)
            summary = self.extractor._post_process(summary)
            return summary

        except Exception as e:
            logger.warning(f"Hybrid abstractive failed, falling back to extractive: {e}")
            return self.extractor._post_process(extract_text)

    def summarize_batch(self, texts: List[str], **kwargs) -> List[str]:
        return [self.summarize(text, **kwargs) for text in texts]


class SummarizerFactory:
    """
    Factory class for creating summarizer instances
    """
    
    @staticmethod
    def create_summarizer(
        model_type: str = "huggingface",
        config: Optional[SummarizationConfig] = None,
        **kwargs
    ) -> BaseSummarizer:
        """
        Create a summarizer instance
        
        Args:
            model_type: Type of summarizer ("huggingface", "simple")
            config: SummarizationConfig object
            **kwargs: Additional parameters for specific summarizer types
            
        Returns:
            BaseSummarizer instance
        """
        if config is None:
            config = SummarizationConfig()
        
        if model_type.lower() == "huggingface":
            device = kwargs.get("device", "cpu")
            return HuggingFaceSummarizer(config, device=device)
        elif model_type.lower() == "simple":
            return SimpleSummarizer(config)
        elif model_type.lower() in ("hybrid", "fast_hybrid"):
            device = kwargs.get("device", "cpu")
            return FastHybridSummarizer(config, device=device)
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    @staticmethod
    def get_available_models() -> List[str]:
        """
        Get list of available pre-trained models
        
        Returns:
            List of model names
        """
        return [
            "facebook/bart-large-cnn",
            "google/pegasus-xsum",
            "t5-base",
            "t5-large",
            "philschmid/bart-large-cnn-samsum",
            "sshleifer/distilbart-cnn-12-6"
        ]
