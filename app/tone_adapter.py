"""
Tone Adapter Module for Summary Customization
Transforms summaries into different writing tones and styles
"""
from typing import Optional, Dict, List
from dataclasses import dataclass
import re


@dataclass
class ToneProfile:
    """Configuration profile for a specific tone"""
    name: str
    description: str
    sentence_starters: List[str]
    transition_words: List[str]
    formality_level: int  # 1-5, 1=very casual, 5=very formal
    vocabulary_complexity: int  # 1-5
    use_contractions: bool
    use_first_person: bool
    max_sentence_length: int
    preferred_voice: str  # active or passive


class ToneAdapter:
    """
    Adapts summaries to different tones and writing styles
    """
    
    # Tone profiles configuration
    TONE_PROFILES: Dict[str, ToneProfile] = {
        "neutral": ToneProfile(
            name="Neutral",
            description="Balanced, objective tone suitable for general audiences",
            sentence_starters=["The text", "This section", "The author", "According to", "The main point"],
            transition_words=["Additionally", "Furthermore", "Moreover", "However", "In contrast"],
            formality_level=3,
            vocabulary_complexity=3,
            use_contractions=False,
            use_first_person=False,
            max_sentence_length=30,
            preferred_voice="active"
        ),
        "academic": ToneProfile(
            name="Academic",
            description="Formal, scholarly language for research contexts",
            sentence_starters=["The analysis reveals", "This study indicates", "The evidence suggests", 
                             "The findings demonstrate", "Scholarly examination shows"],
            transition_words=["Furthermore", "Consequently", "Nevertheless", "Accordingly", 
                            "Subsequently", "In addition", "Conversely"],
            formality_level=5,
            vocabulary_complexity=5,
            use_contractions=False,
            use_first_person=False,
            max_sentence_length=40,
            preferred_voice="passive"
        ),
        "casual": ToneProfile(
            name="Casual",
            description="Conversational and approachable for easy reading",
            sentence_starters=["So basically", "Here's the thing", "What's interesting is", 
                             "The cool part is", "You'll find that"],
            transition_words=["Also", "Plus", "But", "So", "And", "Though", "Still"],
            formality_level=1,
            vocabulary_complexity=2,
            use_contractions=True,
            use_first_person=True,
            max_sentence_length=20,
            preferred_voice="active"
        ),
        "professional": ToneProfile(
            name="Professional",
            description="Business-appropriate for corporate contexts",
            sentence_starters=["Key insights indicate", "The analysis shows", "Critical findings suggest",
                             "Strategic review reveals", "The assessment demonstrates"],
            transition_words=["Additionally", "Moreover", "However", "Therefore", "Consequently"],
            formality_level=4,
            vocabulary_complexity=4,
            use_contractions=False,
            use_first_person=False,
            max_sentence_length=25,
            preferred_voice="active"
        ),
        "creative": ToneProfile(
            name="Creative",
            description="Engaging, narrative style with vivid language",
            sentence_starters=["Imagine", "Picture this", "The story unfolds", "Diving deeper",
                             "At its heart", "What emerges is"],
            transition_words=["Meanwhile", "Then", "Yet", "Suddenly", "Ultimately", "In essence"],
            formality_level=2,
            vocabulary_complexity=4,
            use_contractions=True,
            use_first_person=True,
            max_sentence_length=25,
            preferred_voice="active"
        ),
        "technical": ToneProfile(
            name="Technical",
            description="Precise language with domain-specific terminology",
            sentence_starters=["The implementation details", "Technical analysis shows", 
                             "The specification indicates", "System evaluation reveals",
                             "The methodology demonstrates"],
            transition_words=["Specifically", "Notably", "In particular", "Furthermore", 
                            "Additionally", "Consequently"],
            formality_level=4,
            vocabulary_complexity=5,
            use_contractions=False,
            use_first_person=False,
            max_sentence_length=35,
            preferred_voice="passive"
        ),
        "simple": ToneProfile(
            name="Simple",
            description="Plain language for maximum comprehension",
            sentence_starters=["The main idea is", "Simply put", "In short", "The point is",
                             "This means", "To sum up"],
            transition_words=["Also", "But", "So", "Then", "And", "Next"],
            formality_level=2,
            vocabulary_complexity=1,
            use_contractions=True,
            use_first_person=False,
            max_sentence_length=15,
            preferred_voice="active"
        )
    }
    
    # Word simplification mappings for different vocabulary levels
    WORD_SIMPLIFICATIONS = {
        "utilize": "use",
        "implement": "do",
        "subsequently": "then",
        "demonstrate": "show",
        "facilitate": "help",
        "necessitate": "need",
        "approximately": "about",
        "commence": "start",
        "terminate": "end",
        "endeavor": "try",
        "methodology": "method",
        "functionality": "feature",
        "paradigm": "model",
        "synergy": "teamwork",
        "leverage": "use",
        "optimize": "improve",
        "prioritize": "rank",
        "streamline": "simplify"
    }
    
    # Academic word enhancements
    ACADEMIC_ENHANCEMENTS = {
        "show": "demonstrate",
        "use": "utilize",
        "help": "facilitate",
        "start": "commence",
        "end": "conclude",
        "about": "approximately",
        "try": "endeavor",
        "method": "methodology",
        "way": "approach",
        "part": "component",
        "change": "modification",
        "problem": "challenge",
        "answer": "solution"
    }
    
    def __init__(self, default_tone: str = "neutral"):
        """
        Initialize ToneAdapter
        
        Args:
            default_tone: Default tone to use
        """
        self.default_tone = default_tone
    
    def get_available_tones(self) -> Dict[str, str]:
        """
        Get list of available tones with descriptions
        
        Returns:
            Dictionary of tone names and descriptions
        """
        return {
            name: profile.description 
            for name, profile in self.TONE_PROFILES.items()
        }
    
    def adapt_summary(
        self, 
        summary: str, 
        target_tone: str,
        preserve_facts: bool = True
    ) -> str:
        """
        Adapt summary to target tone
        
        Args:
            summary: Original summary text
            target_tone: Target tone (neutral, academic, casual, etc.)
            preserve_facts: Whether to preserve factual accuracy
            
        Returns:
            Adapted summary text
        """
        if target_tone not in self.TONE_PROFILES:
            target_tone = self.default_tone
        
        profile = self.TONE_PROFILES[target_tone]
        
        # Apply tone transformations
        adapted = summary
        
        # Step 1: Adjust vocabulary based on complexity level
        if profile.vocabulary_complexity <= 2:
            adapted = self._simplify_vocabulary(adapted)
        elif profile.vocabulary_complexity >= 4 and target_tone == "academic":
            adapted = self._enhance_vocabulary_academic(adapted)
        
        # Step 2: Handle contractions
        if profile.use_contractions:
            adapted = self._add_contractions(adapted)
        else:
            adapted = self._expand_contractions(adapted)
        
        # Step 3: Adjust sentence structure
        adapted = self._adjust_sentences(adapted, profile)
        
        # Step 4: Add tone-specific transitions
        adapted = self._enhance_transitions(adapted, profile)
        
        # Step 5: Apply voice preference
        if profile.preferred_voice == "passive" and target_tone == "academic":
            adapted = self._suggest_passive_voice(adapted)
        
        return adapted.strip()
    
    def _simplify_vocabulary(self, text: str) -> str:
        """Replace complex words with simpler alternatives"""
        result = text
        for complex_word, simple_word in self.WORD_SIMPLIFICATIONS.items():
            # Case-insensitive replacement preserving original case
            pattern = re.compile(re.escape(complex_word), re.IGNORECASE)
            result = pattern.sub(simple_word, result)
        return result
    
    def _enhance_vocabulary_academic(self, text: str) -> str:
        """Enhance vocabulary for academic tone"""
        result = text
        for simple_word, academic_word in self.ACADEMIC_ENHANCEMENTS.items():
            # Only replace standalone words
            pattern = re.compile(r'\b' + re.escape(simple_word) + r'\b', re.IGNORECASE)
            result = pattern.sub(academic_word, result)
        return result
    
    def _add_contractions(self, text: str) -> str:
        """Convert formal forms to contractions"""
        contractions = {
            "do not": "don't",
            "does not": "doesn't",
            "did not": "didn't",
            "is not": "isn't",
            "are not": "aren't",
            "was not": "wasn't",
            "were not": "weren't",
            "have not": "haven't",
            "has not": "hasn't",
            "had not": "hadn't",
            "will not": "won't",
            "would not": "wouldn't",
            "could not": "couldn't",
            "should not": "shouldn't",
            "it is": "it's",
            "that is": "that's",
            "there is": "there's",
            "here is": "here's",
            "what is": "what's",
            "who is": "who's",
            "I am": "I'm",
            "you are": "you're",
            "they are": "they're",
            "we are": "we're",
            "I have": "I've",
            "you have": "you've",
            "they have": "they've",
            "we have": "we've",
            "I will": "I'll",
            "you will": "you'll",
            "they will": "they'll",
            "we will": "we'll",
            "I would": "I'd",
            "you would": "you'd",
            "they would": "they'd",
            "we would": "we'd"
        }
        
        result = text
        for formal, contracted in contractions.items():
            pattern = re.compile(re.escape(formal), re.IGNORECASE)
            result = pattern.sub(contracted, result)
        return result
    
    def _expand_contractions(self, text: str) -> str:
        """Expand contractions to formal forms"""
        expansions = {
            "don't": "do not",
            "doesn't": "does not",
            "didn't": "did not",
            "isn't": "is not",
            "aren't": "are not",
            "wasn't": "was not",
            "weren't": "were not",
            "haven't": "have not",
            "hasn't": "has not",
            "hadn't": "had not",
            "won't": "will not",
            "wouldn't": "would not",
            "couldn't": "could not",
            "shouldn't": "should not",
            "it's": "it is",
            "that's": "that is",
            "there's": "there is",
            "here's": "here is",
            "what's": "what is",
            "who's": "who is",
            "I'm": "I am",
            "you're": "you are",
            "they're": "they are",
            "we're": "we are",
            "I've": "I have",
            "you've": "you have",
            "they've": "they have",
            "we've": "we have",
            "I'll": "I will",
            "you'll": "you will",
            "they'll": "they will",
            "we'll": "we will",
            "I'd": "I would",
            "you'd": "you would",
            "they'd": "they would",
            "we'd": "we would"
        }
        
        result = text
        for contracted, formal in expansions.items():
            pattern = re.compile(re.escape(contracted), re.IGNORECASE)
            result = pattern.sub(formal, result)
        return result
    
    def _adjust_sentences(self, text: str, profile: ToneProfile) -> str:
        """Adjust sentence length and structure based on profile"""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        adjusted = []
        
        for sentence in sentences:
            words = sentence.split()
            
            # If sentence is too long for the profile, try to split it
            if len(words) > profile.max_sentence_length:
                # Look for natural break points
                mid = len(words) // 2
                # Find a conjunction or break point near the middle
                for i in range(mid - 5, mid + 5):
                    if 0 <= i < len(words):
                        if words[i].lower() in ['and', 'but', 'or', 'which', 'that', 'because']:
                            first_part = ' '.join(words[:i])
                            second_part = ' '.join(words[i:])
                            if not first_part.endswith('.'):
                                first_part += '.'
                            # Capitalize the second part
                            second_part = second_part[0].upper() + second_part[1:] if second_part else ''
                            adjusted.append(first_part)
                            adjusted.append(second_part)
                            break
                else:
                    adjusted.append(sentence)
            else:
                adjusted.append(sentence)
        
        return ' '.join(adjusted)
    
    def _enhance_transitions(self, text: str, profile: ToneProfile) -> str:
        """Enhance text with tone-appropriate transition words"""
        # This is a lighter touch - we don't want to change meaning
        # Just ensure transitions match the tone
        
        formal_transitions = ["Furthermore", "Moreover", "Additionally", "Consequently"]
        casual_transitions = ["Also", "Plus", "And", "So"]
        
        result = text
        
        if profile.formality_level <= 2:
            # Convert formal to casual
            for i, formal in enumerate(formal_transitions):
                if i < len(casual_transitions):
                    pattern = re.compile(r'\b' + formal + r'\b', re.IGNORECASE)
                    result = pattern.sub(casual_transitions[i], result)
        elif profile.formality_level >= 4:
            # Convert casual to formal (at sentence starts)
            for i, casual in enumerate(casual_transitions):
                if i < len(formal_transitions):
                    # Only at sentence start
                    pattern = re.compile(r'(?<=[.!?]\s)' + casual + r'\b', re.IGNORECASE)
                    result = pattern.sub(formal_transitions[i], result)
        
        return result
    
    def _suggest_passive_voice(self, text: str) -> str:
        """
        Suggest passive voice constructions for academic tone
        Note: Full conversion requires more complex NLP
        """
        # Simple patterns for common active to passive conversions
        patterns = [
            (r'\bThe author shows\b', 'It is shown'),
            (r'\bThe text reveals\b', 'It is revealed'),
            (r'\bThe study finds\b', 'It is found'),
            (r'\bResearchers discovered\b', 'It was discovered'),
            (r'\bThe data shows\b', 'It is shown by the data'),
        ]
        
        result = text
        for pattern, replacement in patterns:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        
        return result
    
    def get_tone_metadata(self, tone: str) -> Dict:
        """
        Get metadata about a specific tone
        
        Args:
            tone: Tone name
            
        Returns:
            Dictionary with tone metadata
        """
        if tone not in self.TONE_PROFILES:
            tone = self.default_tone
        
        profile = self.TONE_PROFILES[tone]
        return {
            "name": profile.name,
            "description": profile.description,
            "formality_level": profile.formality_level,
            "vocabulary_complexity": profile.vocabulary_complexity,
            "uses_contractions": profile.use_contractions,
            "preferred_voice": profile.preferred_voice,
            "sample_transitions": profile.transition_words[:5]
        }


def adapt_to_tone(summary: str, tone: str = "neutral") -> str:
    """
    Convenience function to adapt summary to a specific tone
    
    Args:
        summary: Original summary
        tone: Target tone
        
    Returns:
        Adapted summary
    """
    adapter = ToneAdapter()
    return adapter.adapt_summary(summary, tone)
