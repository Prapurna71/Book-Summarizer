"""
Audio Generation Module for Text-to-Speech
Converts summaries to audio using various TTS engines
"""
from typing import Optional, Dict, Tuple, BinaryIO
from dataclasses import dataclass
from enum import Enum
import io
import os
import logging

logger = logging.getLogger(__name__)


class TTSEngine(str, Enum):
    """Available TTS engines"""
    PYTTSX3 = "pyttsx3"          # Offline, cross-platform
    GTTS = "gtts"                 # Google TTS (requires internet)
    EDGE_TTS = "edge_tts"         # Microsoft Edge TTS (requires internet)


class VoiceGender(str, Enum):
    """Voice gender options"""
    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


@dataclass
class AudioConfig:
    """Configuration for audio generation"""
    engine: TTSEngine = TTSEngine.PYTTSX3
    language: str = "en"
    voice_gender: VoiceGender = VoiceGender.FEMALE
    speed: float = 1.0  # 0.5 to 2.0
    pitch: float = 1.0  # 0.5 to 2.0
    volume: float = 1.0  # 0.0 to 1.0
    output_format: str = "mp3"


class AudioGenerator:
    """
    Generates audio from text using various TTS engines
    Supports multiple voices, languages, and export formats
    """
    
    # Supported languages with display names
    SUPPORTED_LANGUAGES = {
        "en": "English",
        "en-US": "English (US)",
        "en-GB": "English (UK)",
        "en-AU": "English (Australian)",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "it": "Italian",
        "pt": "Portuguese",
        "zh": "Chinese",
        "ja": "Japanese",
        "ko": "Korean",
        "hi": "Hindi",
        "ar": "Arabic"
    }
    
    def __init__(self, config: Optional[AudioConfig] = None):
        """
        Initialize AudioGenerator
        
        Args:
            config: Audio configuration settings
        """
        self.config = config or AudioConfig()
        self._engine = None
        self._available_engines = self._detect_available_engines()
    
    def _detect_available_engines(self) -> Dict[str, bool]:
        """Detect which TTS engines are available"""
        available = {}
        
        # Check pyttsx3
        try:
            import pyttsx3
            available['pyttsx3'] = True
        except ImportError:
            available['pyttsx3'] = False
        
        # Check gTTS
        try:
            from gtts import gTTS
            available['gtts'] = True
        except ImportError:
            available['gtts'] = False
        
        # Check edge-tts
        try:
            import edge_tts
            available['edge_tts'] = True
        except ImportError:
            available['edge_tts'] = False
        
        return available
    
    def get_available_engines(self) -> Dict[str, bool]:
        """
        Get list of available TTS engines
        
        Returns:
            Dictionary of engine names and availability
        """
        return self._available_engines.copy()
    
    def get_available_voices(self, engine: Optional[TTSEngine] = None) -> list:
        """
        Get list of available voices for an engine
        
        Args:
            engine: TTS engine to check (uses config default if None)
            
        Returns:
            List of available voice IDs/names
        """
        engine = engine or self.config.engine
        
        if engine == TTSEngine.PYTTSX3 and self._available_engines.get('pyttsx3'):
            try:
                import pyttsx3
                eng = pyttsx3.init()
                voices = eng.getProperty('voices')
                return [{"id": v.id, "name": v.name, "languages": v.languages} for v in voices]
            except Exception as e:
                logger.error(f"Error getting pyttsx3 voices: {e}")
                return []
        
        elif engine == TTSEngine.GTTS and self._available_engines.get('gtts'):
            # gTTS uses language codes directly
            return list(self.SUPPORTED_LANGUAGES.keys())
        
        elif engine == TTSEngine.EDGE_TTS and self._available_engines.get('edge_tts'):
            # Return common Edge TTS voices
            return [
                {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "female", "language": "en-US"},
                {"id": "en-US-GuyNeural", "name": "Guy", "gender": "male", "language": "en-US"},
                {"id": "en-GB-SoniaNeural", "name": "Sonia", "gender": "female", "language": "en-GB"},
                {"id": "en-GB-RyanNeural", "name": "Ryan", "gender": "male", "language": "en-GB"},
                {"id": "en-AU-NatashaNeural", "name": "Natasha", "gender": "female", "language": "en-AU"},
                {"id": "es-ES-ElviraNeural", "name": "Elvira", "gender": "female", "language": "es-ES"},
                {"id": "fr-FR-DeniseNeural", "name": "Denise", "gender": "female", "language": "fr-FR"},
                {"id": "de-DE-KatjaNeural", "name": "Katja", "gender": "female", "language": "de-DE"},
            ]
        
        return []
    
    def text_to_speech(
        self,
        text: str,
        output_path: Optional[str] = None,
        config: Optional[AudioConfig] = None
    ) -> Tuple[bool, Optional[bytes], str]:
        """
        Convert text to speech
        
        Args:
            text: Text to convert to audio
            output_path: Optional path to save audio file
            config: Optional audio configuration (uses instance config if None)
            
        Returns:
            Tuple of (success, audio_bytes, message)
        """
        config = config or self.config
        
        # Select engine based on availability
        engine = config.engine
        if not self._available_engines.get(engine.value):
            # Fallback to available engine
            for eng, available in self._available_engines.items():
                if available:
                    engine = TTSEngine(eng)
                    logger.info(f"Falling back to {eng} engine")
                    break
            else:
                return False, None, "No TTS engine available. Install pyttsx3, gtts, or edge-tts."
        
        try:
            if engine == TTSEngine.PYTTSX3:
                return self._generate_pyttsx3(text, output_path, config)
            elif engine == TTSEngine.GTTS:
                return self._generate_gtts(text, output_path, config)
            elif engine == TTSEngine.EDGE_TTS:
                return self._generate_edge_tts(text, output_path, config)
            else:
                return False, None, f"Unknown engine: {engine}"
        except Exception as e:
            logger.error(f"TTS generation error: {e}")
            return False, None, str(e)
    
    def _generate_pyttsx3(
        self,
        text: str,
        output_path: Optional[str],
        config: AudioConfig
    ) -> Tuple[bool, Optional[bytes], str]:
        """Generate audio using pyttsx3"""
        import pyttsx3
        
        engine = pyttsx3.init()
        
        # Set properties
        rate = engine.getProperty('rate')
        engine.setProperty('rate', int(rate * config.speed))
        
        volume = engine.getProperty('volume')
        engine.setProperty('volume', config.volume)
        
        # Select voice based on gender preference
        voices = engine.getProperty('voices')
        for voice in voices:
            voice_name = voice.name.lower()
            if config.voice_gender == VoiceGender.FEMALE and 'female' in voice_name or 'zira' in voice_name:
                engine.setProperty('voice', voice.id)
                break
            elif config.voice_gender == VoiceGender.MALE and 'male' in voice_name or 'david' in voice_name:
                engine.setProperty('voice', voice.id)
                break
        
        # Generate audio
        if output_path:
            engine.save_to_file(text, output_path)
            engine.runAndWait()
            
            # Read the file and return bytes
            with open(output_path, 'rb') as f:
                audio_bytes = f.read()
            return True, audio_bytes, f"Audio saved to {output_path}"
        else:
            # For in-memory, we need a temp file
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                tmp_path = tmp.name
            
            engine.save_to_file(text, tmp_path)
            engine.runAndWait()
            
            with open(tmp_path, 'rb') as f:
                audio_bytes = f.read()
            
            os.unlink(tmp_path)
            return True, audio_bytes, "Audio generated successfully"
    
    def _generate_gtts(
        self,
        text: str,
        output_path: Optional[str],
        config: AudioConfig
    ) -> Tuple[bool, Optional[bytes], str]:
        """Generate audio using Google TTS"""
        from gtts import gTTS
        
        # Map language codes
        lang = config.language.split('-')[0] if '-' in config.language else config.language
        
        # Create TTS object
        tts = gTTS(text=text, lang=lang, slow=(config.speed < 0.8))
        
        if output_path:
            tts.save(output_path)
            with open(output_path, 'rb') as f:
                audio_bytes = f.read()
            return True, audio_bytes, f"Audio saved to {output_path}"
        else:
            # Save to memory buffer
            buffer = io.BytesIO()
            tts.write_to_fp(buffer)
            buffer.seek(0)
            return True, buffer.read(), "Audio generated successfully"
    
    def _generate_edge_tts(
        self,
        text: str,
        output_path: Optional[str],
        config: AudioConfig
    ) -> Tuple[bool, Optional[bytes], str]:
        """Generate audio using Microsoft Edge TTS - optimized for speed"""
        import asyncio
        import edge_tts
        
        # Select voice based on language and gender
        voice_map = {
            ("en", VoiceGender.FEMALE): "en-US-JennyNeural",
            ("en", VoiceGender.MALE): "en-US-GuyNeural",
            ("en-US", VoiceGender.FEMALE): "en-US-JennyNeural",
            ("en-US", VoiceGender.MALE): "en-US-GuyNeural",
            ("en-GB", VoiceGender.FEMALE): "en-GB-SoniaNeural",
            ("en-GB", VoiceGender.MALE): "en-GB-RyanNeural",
            ("es", VoiceGender.FEMALE): "es-ES-ElviraNeural",
            ("es", VoiceGender.MALE): "es-ES-AlvaroNeural",
            ("fr", VoiceGender.FEMALE): "fr-FR-DeniseNeural",
            ("fr", VoiceGender.MALE): "fr-FR-HenriNeural",
            ("de", VoiceGender.FEMALE): "de-DE-KatjaNeural",
            ("de", VoiceGender.MALE): "de-DE-ConradNeural",
        }
        
        voice = voice_map.get((config.language, config.voice_gender), "en-US-JennyNeural")
        
        # Calculate rate adjustment
        rate_adjustment = f"+{int((config.speed - 1) * 100)}%" if config.speed >= 1 else f"{int((config.speed - 1) * 100)}%"
        
        async def generate():
            communicate = edge_tts.Communicate(text, voice, rate=rate_adjustment)
            
            if output_path:
                await communicate.save(output_path)
                with open(output_path, 'rb') as f:
                    return f.read()
            else:
                # Optimized: collect chunks more efficiently
                chunks = []
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        chunks.append(chunk["data"])
                return b''.join(chunks)
        
        # Optimized: reuse event loop if available, otherwise create new one
        try:
            loop = asyncio.get_running_loop()
            # If we're in an async context, use nest_asyncio or run in thread
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                audio_bytes = pool.submit(asyncio.run, generate()).result()
        except RuntimeError:
            # No running loop, safe to use asyncio.run
            audio_bytes = asyncio.run(generate())
        
        message = f"Audio saved to {output_path}" if output_path else "Audio generated successfully"
        return True, audio_bytes, message
    
    def estimate_duration(self, text: str, speed: float = 1.0) -> float:
        """
        Estimate audio duration in seconds
        
        Args:
            text: Text to estimate duration for
            speed: Speaking speed multiplier
            
        Returns:
            Estimated duration in seconds
        """
        # Average speaking rate is ~150 words per minute
        words = len(text.split())
        minutes = words / (150 * speed)
        return minutes * 60
    
    def get_supported_formats(self) -> list:
        """Get list of supported audio formats"""
        return ["mp3", "wav", "ogg"]


class SummaryAudioExporter:
    """
    High-level interface for exporting summaries as audio
    """
    
    def __init__(self):
        self.generator = AudioGenerator()
    
    def export_summary_audio(
        self,
        summary: str,
        title: Optional[str] = None,
        include_intro: bool = True,
        config: Optional[AudioConfig] = None
    ) -> Tuple[bool, Optional[bytes], str]:
        """
        Export summary as audio file
        
        Args:
            summary: Summary text to convert
            title: Optional title to announce
            include_intro: Whether to include intro announcement
            config: Audio configuration
            
        Returns:
            Tuple of (success, audio_bytes, message)
        """
        # Prepare text with optional intro
        full_text = ""
        
        if include_intro:
            if title:
                full_text = f"Summary of {title}. "
            else:
                full_text = "Here is your summary. "
        
        full_text += summary
        
        # Add closing
        full_text += " End of summary."
        
        return self.generator.text_to_speech(full_text, config=config)
    
    def export_multi_level_audio(
        self,
        multi_level_data: Dict,
        config: Optional[AudioConfig] = None
    ) -> Tuple[bool, Optional[bytes], str]:
        """
        Export multi-level summary as audio
        
        Args:
            multi_level_data: Multi-level summary data
            config: Audio configuration
            
        Returns:
            Tuple of (success, audio_bytes, message)
        """
        sections = []
        
        # Executive summary
        if 'executive_summary' in multi_level_data:
            sections.append("Executive Summary.")
            sections.append(multi_level_data['executive_summary'])
        
        # Key points
        if 'key_points' in multi_level_data and multi_level_data['key_points']:
            sections.append("Key Points.")
            for i, point in enumerate(multi_level_data['key_points'], 1):
                sections.append(f"Point {i}. {point}")
        
        # Key themes
        if 'key_themes' in multi_level_data and multi_level_data['key_themes']:
            themes = ", ".join(multi_level_data['key_themes'])
            sections.append(f"Key themes include: {themes}.")
        
        # Detailed summary
        if 'detailed_summary' in multi_level_data:
            sections.append("Detailed Summary.")
            sections.append(multi_level_data['detailed_summary'])
        
        sections.append("End of summary.")
        
        full_text = " ".join(sections)
        return self.generator.text_to_speech(full_text, config=config)


def generate_audio(
    text: str,
    engine: str = "pyttsx3",
    language: str = "en",
    voice_gender: str = "female",
    speed: float = 1.0
) -> Tuple[bool, Optional[bytes], str]:
    """
    Convenience function to generate audio from text
    
    Args:
        text: Text to convert
        engine: TTS engine to use
        language: Language code
        voice_gender: Voice gender (male/female)
        speed: Speaking speed
        
    Returns:
        Tuple of (success, audio_bytes, message)
    """
    config = AudioConfig(
        engine=TTSEngine(engine) if engine in [e.value for e in TTSEngine] else TTSEngine.PYTTSX3,
        language=language,
        voice_gender=VoiceGender(voice_gender) if voice_gender in [g.value for g in VoiceGender] else VoiceGender.FEMALE,
        speed=speed
    )
    
    generator = AudioGenerator(config)
    return generator.text_to_speech(text)
