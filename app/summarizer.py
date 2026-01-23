"""
Summarization model integration module
Provides abstraction for different summarization models (Hugging Face, APIs, etc.)
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SummarizationConfig:
    """Configuration for summarization models"""
    model_name: str = "facebook/bart-large-cnn"
    max_length: int = 150
    min_length: int = 50
    do_sample: bool = False
    temperature: float = 1.0
    top_k: int = 50
    top_p: float = 1.0
    num_beams: int = 4
    length_penalty: float = 2.0
    early_stopping: bool = True
    no_repeat_ngram_size: int = 3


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
                'no_repeat_ngram_size': kwargs.get('no_repeat_ngram_size', self.config.no_repeat_ngram_size)
            }
            
            # Generate summary
            with torch.no_grad():
                summary_ids = self.model.generate(**inputs, **gen_kwargs)
            
            # Decode summary
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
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
    Simple extractive summarizer (fallback/baseline)
    Extracts most important sentences based on word frequency
    """
    
    def __init__(self, config: SummarizationConfig):
        """Initialize simple summarizer"""
        super().__init__(config)
    
    def summarize(self, text: str, **kwargs) -> str:
        """
        Generate extractive summary
        
        Args:
            text: Input text
            **kwargs: Additional parameters
            
        Returns:
            Extractive summary
        """
        sentences = text.split('.')
        sentences = [s.strip() + '.' for s in sentences if s.strip()]
        
        # Calculate target length based on config
        # Use simple character/word count approximation
        target_word_count = kwargs.get('max_length', 150)
        
        # Calculate word frequencies
        words = text.lower().split()
        if not words: 
            return text
            
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Score sentences with position weighting
        # Sentences at start of document are often more important
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            score = 0
            words_in_sentence = sentence.lower().split()
            for word in words_in_sentence:
                score += word_freq.get(word, 0)
            
            if words_in_sentence:
                # Normalize by length
                base_score = score / len(words_in_sentence)
                # Add position weight (first 10% of sentences get 1.2x boost)
                position_weight = 1.2 if i < len(sentences) * 0.1 else 1.0
                sentence_scores[sentence] = base_score * position_weight
        
        # Select sentences until we reach target word count
        sorted_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        selected_sentences = []
        current_word_count = 0
        
        for sent, score in sorted_sentences:
            sent_word_count = len(sent.split())
            if current_word_count + sent_word_count <= target_word_count:
                selected_sentences.append(sent)
                current_word_count += sent_word_count
            
            # Allow at least one sentence if it's very short config
            if not selected_sentences and len(sorted_sentences) > 0:
                 selected_sentences.append(sorted_sentences[0][0])
                 
            if current_word_count >= target_word_count:
                break
        
        # Sort by original order
        summary_sentences = sorted(selected_sentences, key=lambda x: sentences.index(x))
        
        return ' '.join(summary_sentences)
    
    def summarize_batch(self, texts: List[str], **kwargs) -> List[str]:
        """Generate summaries for multiple texts"""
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
