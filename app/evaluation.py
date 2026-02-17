"""
Summary evaluation module using ROUGE metrics and quality assessment
Provides automatic evaluation of generated summaries
"""
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import re
from collections import Counter
import math


@dataclass
class EvaluationResult:
    """Contains evaluation metrics for a summary"""
    rouge_1: Dict[str, float]  # precision, recall, f1
    rouge_2: Dict[str, float]
    rouge_l: Dict[str, float]
    coherence_score: float
    coverage_score: float
    brevity_score: float
    overall_quality: float
    feedback: List[str]


class SummaryEvaluator:
    """
    Evaluates summary quality using multiple metrics
    """
    
    def __init__(self):
        """Initialize the evaluator"""
        pass
    
    def evaluate(
        self,
        summary: str,
        reference: str,
        source_text: Optional[str] = None
    ) -> EvaluationResult:
        """
        Comprehensive evaluation of a summary
        
        Args:
            summary: Generated summary text
            reference: Reference/source text
            source_text: Optional original source for coverage analysis
            
        Returns:
            EvaluationResult with all metrics
        """
        # Tokenize texts
        summary_tokens = self._tokenize(summary)
        reference_tokens = self._tokenize(reference)
        
        # Calculate ROUGE scores
        rouge_1 = self._calculate_rouge_n(summary_tokens, reference_tokens, n=1)
        rouge_2 = self._calculate_rouge_n(summary_tokens, reference_tokens, n=2)
        rouge_l = self._calculate_rouge_l(summary, reference)
        
        # Calculate additional quality metrics
        coherence_score = self._calculate_coherence(summary)
        coverage_score = self._calculate_coverage(summary, source_text or reference)
        brevity_score = self._calculate_brevity(summary, source_text or reference)
        
        # Generate feedback
        feedback = self._generate_feedback(
            rouge_1, rouge_2, rouge_l, 
            coherence_score, coverage_score, brevity_score
        )
        
        # Calculate overall quality score (weighted average)
        overall_quality = (
            rouge_1['f1'] * 0.2 +
            rouge_2['f1'] * 0.2 +
            rouge_l['f1'] * 0.2 +
            coherence_score * 0.15 +
            coverage_score * 0.15 +
            brevity_score * 0.1
        )
        
        return EvaluationResult(
            rouge_1=rouge_1,
            rouge_2=rouge_2,
            rouge_l=rouge_l,
            coherence_score=coherence_score,
            coverage_score=coverage_score,
            brevity_score=brevity_score,
            overall_quality=overall_quality,
            feedback=feedback
        )
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        text = text.lower()
        # Remove punctuation and split
        words = re.findall(r'\b[a-z]+\b', text)
        return words
    
    def _get_ngrams(self, tokens: List[str], n: int) -> List[Tuple[str, ...]]:
        """Generate n-grams from tokens"""
        return [tuple(tokens[i:i+n]) for i in range(len(tokens)-n+1)]
    
    def _calculate_rouge_n(
        self,
        summary_tokens: List[str],
        reference_tokens: List[str],
        n: int = 1
    ) -> Dict[str, float]:
        """
        Calculate ROUGE-N score
        
        Args:
            summary_tokens: Tokenized summary
            reference_tokens: Tokenized reference
            n: N-gram size
            
        Returns:
            Dictionary with precision, recall, and f1
        """
        if not summary_tokens or not reference_tokens:
            return {'precision': 0.0, 'recall': 0.0, 'f1': 0.0}
        
        summary_ngrams = Counter(self._get_ngrams(summary_tokens, n))
        reference_ngrams = Counter(self._get_ngrams(reference_tokens, n))
        
        # Count overlapping n-grams
        overlap = sum((summary_ngrams & reference_ngrams).values())
        
        # Calculate precision and recall
        summary_count = sum(summary_ngrams.values())
        reference_count = sum(reference_ngrams.values())
        
        precision = overlap / summary_count if summary_count > 0 else 0.0
        recall = overlap / reference_count if reference_count > 0 else 0.0
        
        # Calculate F1
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        return {
            'precision': round(precision, 4),
            'recall': round(recall, 4),
            'f1': round(f1, 4)
        }
    
    def _calculate_rouge_l(self, summary: str, reference: str) -> Dict[str, float]:
        """
        Calculate ROUGE-L score using longest common subsequence
        
        Args:
            summary: Summary text
            reference: Reference text
            
        Returns:
            Dictionary with precision, recall, and f1
        """
        summary_tokens = self._tokenize(summary)
        reference_tokens = self._tokenize(reference)
        
        if not summary_tokens or not reference_tokens:
            return {'precision': 0.0, 'recall': 0.0, 'f1': 0.0}
        
        # Calculate LCS length
        lcs_length = self._lcs_length(summary_tokens, reference_tokens)
        
        precision = lcs_length / len(summary_tokens)
        recall = lcs_length / len(reference_tokens)
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        return {
            'precision': round(precision, 4),
            'recall': round(recall, 4),
            'f1': round(f1, 4)
        }
    
    def _lcs_length(self, seq1: List[str], seq2: List[str]) -> int:
        """Calculate length of longest common subsequence"""
        m, n = len(seq1), len(seq2)
        
        # Use optimized space - only need current and previous row
        prev = [0] * (n + 1)
        curr = [0] * (n + 1)
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    curr[j] = prev[j-1] + 1
                else:
                    curr[j] = max(prev[j], curr[j-1])
            prev, curr = curr, [0] * (n + 1)
        
        return prev[n]
    
    def _calculate_coherence(self, summary: str) -> float:
        """
        Calculate coherence score based on sentence flow and structure
        
        Args:
            summary: Summary text
            
        Returns:
            Coherence score between 0 and 1
        """
        sentences = re.split(r'[.!?]+', summary)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= 1:
            return 1.0  # Single sentence is coherent by default
        
        score = 1.0
        
        # Check for proper sentence structure
        for sent in sentences:
            words = sent.split()
            if len(words) < 3:
                score -= 0.1  # Very short sentences reduce coherence
            if len(words) > 50:
                score -= 0.05  # Very long sentences may be less coherent
        
        # Check for transition words and connectors
        transition_words = {
            'however', 'moreover', 'furthermore', 'additionally', 'therefore',
            'consequently', 'thus', 'meanwhile', 'nevertheless', 'also',
            'first', 'second', 'finally', 'in conclusion', 'in summary'
        }
        
        summary_lower = summary.lower()
        transitions_found = sum(1 for word in transition_words if word in summary_lower)
        
        # Bonus for good use of transitions (but not too many)
        if 1 <= transitions_found <= len(sentences) / 2:
            score += 0.1
        
        # Check for repetitive starts
        starts = [s.split()[0].lower() if s.split() else '' for s in sentences]
        repetitive_starts = len(starts) - len(set(starts))
        score -= repetitive_starts * 0.05
        
        return max(0.0, min(1.0, score))
    
    def _calculate_coverage(self, summary: str, source: str) -> float:
        """
        Calculate how well the summary covers key content from source
        
        Args:
            summary: Summary text
            source: Source text
            
        Returns:
            Coverage score between 0 and 1
        """
        # Extract key terms from source (content words that appear frequently)
        source_tokens = self._tokenize(source)
        summary_tokens = set(self._tokenize(summary))
        
        # Filter out common stopwords
        stopwords = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
            'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'between', 'under', 'again', 'further', 'then', 'once', 'here',
            'there', 'when', 'where', 'why', 'how', 'all', 'each', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
            'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just',
            'and', 'but', 'or', 'because', 'if', 'while', 'although'
        }
        
        # Get important words from source (frequency > 1, not stopwords)
        word_freq = Counter(source_tokens)
        important_words = {word for word, count in word_freq.items() 
                         if count > 1 and word not in stopwords and len(word) > 3}
        
        if not important_words:
            return 1.0
        
        # Calculate coverage
        covered = important_words & summary_tokens
        coverage = len(covered) / len(important_words)
        
        return round(coverage, 4)
    
    def _calculate_brevity(self, summary: str, source: str) -> float:
        """
        Calculate brevity score - how well the summary is compressed
        
        Args:
            summary: Summary text
            source: Source text
            
        Returns:
            Brevity score between 0 and 1
        """
        summary_words = len(summary.split())
        source_words = len(source.split())
        
        if source_words == 0:
            return 1.0
        
        ratio = summary_words / source_words
        
        # Ideal compression ratio is between 5% and 20%
        if 0.05 <= ratio <= 0.20:
            return 1.0
        elif ratio < 0.05:
            # Too short
            return ratio / 0.05
        else:
            # Too long
            return max(0.0, 1.0 - (ratio - 0.20) * 2)
    
    def _generate_feedback(
        self,
        rouge_1: Dict[str, float],
        rouge_2: Dict[str, float],
        rouge_l: Dict[str, float],
        coherence: float,
        coverage: float,
        brevity: float
    ) -> List[str]:
        """Generate human-readable feedback based on metrics"""
        feedback = []
        
        # ROUGE-1 feedback
        if rouge_1['f1'] >= 0.4:
            feedback.append("✅ Good word overlap with source content")
        elif rouge_1['f1'] >= 0.25:
            feedback.append("⚠️ Moderate word overlap - consider including more key terms")
        else:
            feedback.append("❌ Low word overlap - summary may be missing key content")
        
        # ROUGE-2 feedback
        if rouge_2['f1'] >= 0.15:
            feedback.append("✅ Good phrase preservation")
        elif rouge_2['f1'] >= 0.08:
            feedback.append("⚠️ Some key phrases captured")
        else:
            feedback.append("❌ Few key phrases preserved - check for important expressions")
        
        # Coherence feedback
        if coherence >= 0.8:
            feedback.append("✅ Well-structured and coherent")
        elif coherence >= 0.6:
            feedback.append("⚠️ Generally coherent with minor flow issues")
        else:
            feedback.append("❌ Coherence could be improved - check sentence flow")
        
        # Coverage feedback
        if coverage >= 0.5:
            feedback.append("✅ Good coverage of main topics")
        elif coverage >= 0.3:
            feedback.append("⚠️ Partial coverage - some topics may be missing")
        else:
            feedback.append("❌ Limited coverage - important topics may be omitted")
        
        # Brevity feedback
        if brevity >= 0.8:
            feedback.append("✅ Good compression ratio")
        elif brevity >= 0.5:
            feedback.append("⚠️ Compression could be optimized")
        else:
            feedback.append("❌ Summary may be too long or too short")
        
        return feedback


def create_evaluator() -> SummaryEvaluator:
    """Factory function to create a SummaryEvaluator"""
    return SummaryEvaluator()


def quick_evaluate(summary: str, source: str) -> Dict[str, float]:
    """
    Quick evaluation returning main scores
    
    Args:
        summary: Generated summary
        source: Source text
        
    Returns:
        Dictionary with key metrics
    """
    evaluator = create_evaluator()
    result = evaluator.evaluate(summary, source)
    
    return {
        'rouge_1_f1': result.rouge_1['f1'],
        'rouge_2_f1': result.rouge_2['f1'],
        'rouge_l_f1': result.rouge_l['f1'],
        'coherence': result.coherence_score,
        'coverage': result.coverage_score,
        'overall_quality': result.overall_quality
    }
