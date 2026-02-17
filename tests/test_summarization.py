"""
Comprehensive unit tests for the Book Summarization Platform
Tests preprocessing, chunking, summarization, evaluation, and API endpoints
"""
import pytest
import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.preprocessing import TextPreprocessor, create_preprocessor, KeyPhraseExtractor
from app.chunking import TextChunker, ChunkConfig, create_chunker
from app.summarizer import SimpleSummarizer, SummarizationConfig, SummarizerFactory
from app.evaluation import SummaryEvaluator, create_evaluator, quick_evaluate
from app.multi_level_summary import MultiLevelSummarizer, create_multi_level_summarizer


# Sample text for testing
SAMPLE_TEXT = """
The Industrial Revolution, which began in Britain in the late 18th century, transformed the world 
from an agrarian society into an industrial one. This period saw the development of new manufacturing 
processes, including the use of steam power and iron production. The revolution led to significant 
changes in agriculture, manufacturing, mining, and transportation. 

One of the most significant impacts was the movement of people from rural areas to cities, leading 
to rapid urbanization. Factories required large numbers of workers, and cities grew around these 
industrial centers. This migration fundamentally changed the social structure of society.

The Industrial Revolution also had profound effects on the economy. Mass production made goods 
cheaper and more accessible to the general population. Trade expanded globally as transportation 
improved with the development of railways and steamships. New financial institutions emerged to 
support industrial growth.

However, the Industrial Revolution also brought challenges. Working conditions in factories were 
often dangerous and unhealthy. Child labor was common, and workers had few rights. Environmental 
pollution became a serious problem as factories released smoke and waste into the air and water.

In conclusion, the Industrial Revolution was a pivotal period in human history that shaped the 
modern world. Its effects continue to influence society, economy, and technology today. Understanding 
this transformation helps us appreciate both the benefits and challenges of industrial development.
"""

SHORT_TEXT = "The cat sat on the mat. It was a sunny day. The birds were singing in the trees."

LONG_TEXT = SAMPLE_TEXT * 5  # Repeat for testing chunking


class TestTextPreprocessor:
    """Tests for TextPreprocessor class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.preprocessor = create_preprocessor()
    
    def test_clean_text_removes_extra_whitespace(self):
        """Test that clean_text removes extra whitespace"""
        dirty_text = "This   has   extra    spaces\n\n\n\nand newlines"
        cleaned = self.preprocessor.clean_text(dirty_text)
        assert "   " not in cleaned
        assert "\n\n\n" not in cleaned
    
    def test_clean_text_handles_empty_string(self):
        """Test clean_text with empty string"""
        assert self.preprocessor.clean_text("") == ""
    
    def test_clean_text_handles_unicode(self):
        """Test clean_text handles unicode characters"""
        unicode_text = "Café résumé naïve"
        cleaned = self.preprocessor.clean_text(unicode_text)
        assert len(cleaned) > 0
    
    def test_normalize_text_fixes_quotes(self):
        """Test that normalize_text standardizes quotation marks"""
        text_with_quotes = 'He said "hello" and 'goodbye''
        normalized = self.preprocessor.normalize_text(text_with_quotes)
        assert '"hello"' in normalized
        assert "'" in normalized
    
    def test_segment_sentences_basic(self):
        """Test basic sentence segmentation"""
        text = "First sentence. Second sentence. Third sentence."
        sentences = self.preprocessor.segment_sentences(text)
        assert len(sentences) >= 2
    
    def test_segment_sentences_handles_abbreviations(self):
        """Test that sentence segmentation handles abbreviations"""
        text = "Dr. Smith went to see Mr. Jones. They discussed the report."
        sentences = self.preprocessor.segment_sentences(text)
        # Should not split on Dr. or Mr.
        assert any("Dr." in s or "Dr " in s for s in sentences)
    
    def test_segment_sentences_handles_questions(self):
        """Test sentence segmentation with questions"""
        text = "What is the meaning? It is unclear. Why do we ask?"
        sentences = self.preprocessor.segment_sentences(text)
        assert len(sentences) >= 2
    
    def test_detect_language_english(self):
        """Test language detection for English"""
        language, confidence = self.preprocessor.detect_language(SAMPLE_TEXT)
        assert language == 'en'
    
    def test_get_text_statistics(self):
        """Test text statistics generation"""
        stats = self.preprocessor.get_text_statistics(SAMPLE_TEXT)
        assert 'total_chars' in stats
        assert 'total_words' in stats
        assert 'total_sentences' in stats
        assert stats['total_words'] > 0
    
    def test_preprocess_full_pipeline(self):
        """Test complete preprocessing pipeline"""
        result = self.preprocessor.preprocess(SAMPLE_TEXT, include_stats=True)
        
        assert 'cleaned_text' in result
        assert 'normalized_text' in result
        assert 'sentences' in result
        assert 'language' in result
        assert 'key_phrases' in result
        assert 'named_entities' in result
        assert 'statistics' in result
    
    def test_preprocess_extracts_key_phrases(self):
        """Test that preprocessing extracts key phrases"""
        result = self.preprocessor.preprocess(SAMPLE_TEXT)
        assert len(result['key_phrases']) > 0


class TestKeyPhraseExtractor:
    """Tests for KeyPhraseExtractor class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.extractor = KeyPhraseExtractor()
    
    def test_extract_key_phrases_returns_list(self):
        """Test that extract_key_phrases returns a list of tuples"""
        phrases = self.extractor.extract_key_phrases(SAMPLE_TEXT)
        assert isinstance(phrases, list)
        if phrases:
            assert isinstance(phrases[0], tuple)
            assert len(phrases[0]) == 2
    
    def test_extract_key_phrases_finds_relevant_terms(self):
        """Test that key phrases contain relevant terms"""
        phrases = self.extractor.extract_key_phrases(SAMPLE_TEXT)
        phrase_words = [p[0].lower() for p in phrases]
        # Should find terms related to Industrial Revolution
        assert any('industrial' in p or 'revolution' in p or 'factory' in p 
                   or 'manufacturing' in p for p in phrase_words)
    
    def test_extract_key_phrases_limits_count(self):
        """Test that max_phrases parameter works"""
        phrases = self.extractor.extract_key_phrases(SAMPLE_TEXT, max_phrases=5)
        assert len(phrases) <= 5
    
    def test_extract_named_entities_returns_dict(self):
        """Test that extract_named_entities returns proper structure"""
        entities = self.extractor.extract_named_entities(SAMPLE_TEXT)
        assert isinstance(entities, dict)
        assert 'PERSON' in entities
        assert 'ORGANIZATION' in entities
        assert 'LOCATION' in entities


class TestTextChunker:
    """Tests for TextChunker class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.chunker = create_chunker(chunk_size=100, overlap=20)
    
    def test_chunk_text_creates_chunks(self):
        """Test that chunk_text creates chunks"""
        chunks = self.chunker.chunk_text(LONG_TEXT)
        assert len(chunks) > 1
    
    def test_chunk_text_respects_size(self):
        """Test that chunks respect size limits"""
        chunker = create_chunker(chunk_size=50, overlap=10)
        chunks = chunker.chunk_text(SAMPLE_TEXT)
        
        for chunk in chunks:
            # Allow some tolerance for sentence preservation
            assert chunk.token_count <= 75  # chunk_size + buffer
    
    def test_chunk_text_preserves_content(self):
        """Test that all content is preserved in chunks"""
        chunks = self.chunker.chunk_text(SAMPLE_TEXT)
        
        # Combine all chunks (excluding overlaps)
        all_content = ' '.join(chunk.content for chunk in chunks)
        
        # Key words should be present
        assert 'Industrial' in all_content
        assert 'Revolution' in all_content
    
    def test_chunk_has_metadata(self):
        """Test that chunks have proper metadata"""
        chunks = self.chunker.chunk_text(SAMPLE_TEXT)
        
        for chunk in chunks:
            assert hasattr(chunk, 'id')
            assert hasattr(chunk, 'content')
            assert hasattr(chunk, 'token_count')
            assert hasattr(chunk, 'start_position')
            assert hasattr(chunk, 'end_position')
    
    def test_get_chunk_summary(self):
        """Test chunk summary statistics"""
        chunks = self.chunker.chunk_text(SAMPLE_TEXT)
        summary = self.chunker.get_chunk_summary(chunks)
        
        assert 'total_chunks' in summary
        assert 'avg_chunk_size' in summary
        assert summary['total_chunks'] == len(chunks)
    
    def test_empty_text_handling(self):
        """Test handling of empty text"""
        chunks = self.chunker.chunk_text("")
        assert len(chunks) == 0


class TestSimpleSummarizer:
    """Tests for SimpleSummarizer class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        config = SummarizationConfig(max_length=100)
        self.summarizer = SimpleSummarizer(config)
    
    def test_summarize_returns_string(self):
        """Test that summarize returns a string"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        assert isinstance(summary, str)
        assert len(summary) > 0
    
    def test_summarize_compresses_text(self):
        """Test that summary is shorter than original"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        assert len(summary.split()) < len(SAMPLE_TEXT.split())
    
    def test_summarize_respects_max_length(self):
        """Test that summary respects max_length parameter"""
        summary = self.summarizer.summarize(SAMPLE_TEXT, max_length=50)
        # Allow some tolerance
        assert len(summary.split()) <= 75
    
    def test_summarize_contains_key_content(self):
        """Test that summary contains key information"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        summary_lower = summary.lower()
        
        # Should mention main topic
        assert any(word in summary_lower for word in 
                   ['industrial', 'revolution', 'manufacturing', 'factory', 'change'])
    
    def test_summarize_ends_with_punctuation(self):
        """Test that summary ends properly"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        assert summary[-1] in '.!?'
    
    def test_summarize_starts_with_capital(self):
        """Test that summary starts with capital letter"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        assert summary[0].isupper()
    
    def test_short_text_handling(self):
        """Test handling of very short text"""
        summary = self.summarizer.summarize(SHORT_TEXT)
        assert len(summary) > 0


class TestSummarizerFactory:
    """Tests for SummarizerFactory"""
    
    def test_create_simple_summarizer(self):
        """Test creating simple summarizer"""
        summarizer = SummarizerFactory.create_summarizer("simple")
        assert isinstance(summarizer, SimpleSummarizer)
    
    def test_create_summarizer_with_config(self):
        """Test creating summarizer with config"""
        config = SummarizationConfig(max_length=200)
        summarizer = SummarizerFactory.create_summarizer("simple", config=config)
        assert summarizer.config.max_length == 200
    
    def test_get_available_models(self):
        """Test getting list of available models"""
        models = SummarizerFactory.get_available_models()
        assert isinstance(models, list)
        assert len(models) > 0
        assert "facebook/bart-large-cnn" in models
    
    def test_invalid_model_type_raises_error(self):
        """Test that invalid model type raises ValueError"""
        with pytest.raises(ValueError):
            SummarizerFactory.create_summarizer("invalid_type")


class TestSummaryEvaluator:
    """Tests for SummaryEvaluator class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.evaluator = create_evaluator()
        config = SummarizationConfig(max_length=100)
        self.summarizer = SimpleSummarizer(config)
    
    def test_evaluate_returns_result(self):
        """Test that evaluate returns EvaluationResult"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        result = self.evaluator.evaluate(summary, SAMPLE_TEXT)
        
        assert hasattr(result, 'rouge_1')
        assert hasattr(result, 'rouge_2')
        assert hasattr(result, 'rouge_l')
        assert hasattr(result, 'coherence_score')
        assert hasattr(result, 'coverage_score')
        assert hasattr(result, 'overall_quality')
    
    def test_rouge_scores_in_range(self):
        """Test that ROUGE scores are in valid range"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        result = self.evaluator.evaluate(summary, SAMPLE_TEXT)
        
        assert 0 <= result.rouge_1['f1'] <= 1
        assert 0 <= result.rouge_2['f1'] <= 1
        assert 0 <= result.rouge_l['f1'] <= 1
    
    def test_coherence_score_in_range(self):
        """Test that coherence score is in valid range"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        result = self.evaluator.evaluate(summary, SAMPLE_TEXT)
        
        assert 0 <= result.coherence_score <= 1
    
    def test_perfect_match_high_score(self):
        """Test that identical texts get high scores"""
        result = self.evaluator.evaluate(SAMPLE_TEXT, SAMPLE_TEXT)
        
        assert result.rouge_1['f1'] == 1.0
        assert result.rouge_l['f1'] == 1.0
    
    def test_feedback_is_list(self):
        """Test that feedback is a list of strings"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        result = self.evaluator.evaluate(summary, SAMPLE_TEXT)
        
        assert isinstance(result.feedback, list)
        assert all(isinstance(f, str) for f in result.feedback)
    
    def test_quick_evaluate_function(self):
        """Test quick_evaluate convenience function"""
        summary = self.summarizer.summarize(SAMPLE_TEXT)
        scores = quick_evaluate(summary, SAMPLE_TEXT)
        
        assert 'rouge_1_f1' in scores
        assert 'rouge_2_f1' in scores
        assert 'overall_quality' in scores


class TestMultiLevelSummarizer:
    """Tests for MultiLevelSummarizer"""
    
    def setup_method(self):
        """Setup test fixtures"""
        config = SummarizationConfig(max_length=100)
        base_summarizer = SimpleSummarizer(config)
        self.multi_summarizer = create_multi_level_summarizer(base_summarizer)
    
    def test_generate_multi_level_summary(self):
        """Test generating multi-level summary"""
        result = self.multi_summarizer.generate_multi_level_summary(SAMPLE_TEXT)
        
        assert hasattr(result, 'executive_summary')
        assert hasattr(result, 'detailed_summary')
        assert hasattr(result, 'key_points')
        assert hasattr(result, 'key_themes')
    
    def test_executive_summary_is_short(self):
        """Test that executive summary is brief"""
        result = self.multi_summarizer.generate_multi_level_summary(SAMPLE_TEXT)
        
        # Executive summary should be 2-3 sentences
        sentences = result.executive_summary.split('.')
        assert len([s for s in sentences if s.strip()]) <= 4
    
    def test_key_points_are_list(self):
        """Test that key_points is a list"""
        result = self.multi_summarizer.generate_multi_level_summary(SAMPLE_TEXT)
        
        assert isinstance(result.key_points, list)
        assert len(result.key_points) > 0
    
    def test_key_themes_extracted(self):
        """Test that key themes are extracted"""
        result = self.multi_summarizer.generate_multi_level_summary(SAMPLE_TEXT)
        
        assert isinstance(result.key_themes, list)
        assert len(result.key_themes) > 0
    
    def test_compression_ratio_calculated(self):
        """Test that compression ratio is calculated"""
        result = self.multi_summarizer.generate_multi_level_summary(SAMPLE_TEXT)
        
        assert result.compression_ratio > 1  # Summary should be shorter
        assert result.word_count_original > result.word_count_summary


class TestIntegration:
    """Integration tests for the full pipeline"""
    
    def test_full_preprocessing_to_summary_pipeline(self):
        """Test complete pipeline from preprocessing to summary"""
        # Preprocess
        preprocessor = create_preprocessor()
        preprocessed = preprocessor.preprocess(SAMPLE_TEXT, include_stats=True)
        
        # Chunk
        chunker = create_chunker(chunk_size=200, overlap=50)
        chunks = chunker.chunk_text(preprocessed['normalized_text'])
        
        # Summarize each chunk
        config = SummarizationConfig(max_length=50)
        summarizer = SimpleSummarizer(config)
        
        chunk_summaries = []
        for chunk in chunks:
            summary = summarizer.summarize(chunk.content)
            chunk_summaries.append(summary)
        
        # Combine
        final_summary = ' '.join(chunk_summaries)
        
        # Evaluate
        evaluator = create_evaluator()
        result = evaluator.evaluate(final_summary, SAMPLE_TEXT)
        
        # Assertions
        assert len(final_summary) > 0
        assert result.overall_quality > 0
    
    def test_multi_level_with_preprocessing(self):
        """Test multi-level summary with preprocessed data"""
        # Preprocess
        preprocessor = create_preprocessor()
        preprocessed = preprocessor.preprocess(SAMPLE_TEXT, include_stats=True)
        
        # Multi-level summarize
        multi_summarizer = create_multi_level_summarizer()
        result = multi_summarizer.generate_multi_level_summary(
            SAMPLE_TEXT, 
            preprocessed_data=preprocessed
        )
        
        # Assertions
        assert len(result.executive_summary) > 0
        assert len(result.detailed_summary) > 0
        assert len(result.key_points) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
