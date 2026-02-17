"""
Enhanced Streamlit components for advanced summarization features
"""
import streamlit as st
from typing import Dict, Optional, Callable
import time
from app.summarizer import SummarizerFactory, SummarizationConfig
from app.audio_generator import SummaryAudioExporter, AudioConfig


class ProgressManager:
    """
    Enhanced progress management with animated status updates
    """
    
    def __init__(self, total_steps: int = 5, title: str = "Processing..."):
        """
        Initialize progress manager
        
        Args:
            total_steps: Total number of steps in the process
            title: Title for the progress section
        """
        self.total_steps = total_steps
        self.current_step = 0
        self.title = title
        
        # Create containers
        self.progress_container = st.container()
        with self.progress_container:
            st.markdown(f"### ⏳ {title}")
            self.progress_bar = st.progress(0)
            self.status_text = st.empty()
            self.step_details = st.empty()
            self.time_estimate = st.empty()
        
        self.start_time = time.time()
        self.step_times = []
    
    def update(self, step: int, message: str, details: str = ""):
        """
        Update progress with step information
        
        Args:
            step: Current step number (1-indexed)
            message: Status message
            details: Additional details
        """
        self.current_step = step
        progress = step / self.total_steps
        self.progress_bar.progress(progress)
        
        # Animated status indicator
        status_icon = self._get_status_icon()
        self.status_text.markdown(f"**{status_icon} Step {step}/{self.total_steps}:** {message}")
        
        if details:
            self.step_details.info(f"ℹ️ {details}")
        
        # Time estimate
        elapsed = time.time() - self.start_time
        if step > 1 and step < self.total_steps:
            avg_time_per_step = elapsed / step
            remaining_steps = self.total_steps - step
            estimated_remaining = avg_time_per_step * remaining_steps
            self.time_estimate.caption(f"⏱️ Estimated time remaining: {int(estimated_remaining)}s")
        
        self.step_times.append(elapsed)
    
    def _get_status_icon(self) -> str:
        """Get animated status icon based on current step"""
        icons = ["🔄", "⚙️", "🔧", "📊", "✨"]
        return icons[self.current_step % len(icons)]
    
    def complete(self, message: str = "Processing complete!"):
        """Mark processing as complete"""
        self.progress_bar.progress(1.0)
        self.status_text.markdown(f"**✅ Complete:** {message}")
        self.step_details.empty()
        
        total_time = time.time() - self.start_time
        self.time_estimate.success(f"⏱️ Total time: {total_time:.1f}s")
    
    def error(self, error_message: str):
        """Display error state"""
        self.status_text.markdown(f"**❌ Error:** {error_message}")
        self.step_details.error(error_message)
        self.time_estimate.empty()


def render_summarization_controls(key_prefix: str = "") -> Dict:
    """
    Render advanced summarization controls
    
    Args:
        key_prefix: Unique prefix for element keys to avoid duplicates
    
    Returns:
        Dictionary with user-selected configuration
    """
    st.markdown("### ⚙️ Summarization Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Model selection - huggingface with DistilBART is fastest meaningful option
        model_type = st.selectbox(
            "Model Type",
            options=["huggingface", "fast_hybrid", "simple"],
            index=0,
            help="huggingface (DistilBART) = best quality+speed | fast_hybrid = extractive | simple = TF-IDF only",
            key=f"{key_prefix}_model_type"
        )
        
        if model_type == "huggingface":
            model_name = st.selectbox(
                "Model",
                options=[
                    "sshleifer/distilbart-cnn-12-6",  # Fastest, good quality
                    "facebook/bart-large-cnn",        # Best quality, slower
                    "google/pegasus-xsum",
                    "t5-base",
                    "t5-large",
                ],
                index=0,
                help="DistilBART is 40% faster than BART with similar quality",
                key=f"{key_prefix}_model_name"
            )
        else:
            # Fast hybrid or simple
            model_name = model_type
        
        # Summary length
        summary_length = st.selectbox(
            "Summary Length",
            options=["short", "medium", "long", "custom"],
            index=1,
            help="Desired length of summary",
            key=f"{key_prefix}_summary_length"
        )
        
        custom_length = None
        if summary_length == "custom":
            custom_length = st.slider(
                "Custom Max Length (words)",
                min_value=50,
                max_value=500,
                value=150,
                step=10,
                key=f"{key_prefix}_custom_length"
            )
    
    with col2:
        # Output style
        style = st.selectbox(
            "Output Style",
            options=["paragraph", "bullets", "numbered"],
            index=0,
            help="Format of the summary output",
            key=f"{key_prefix}_style"
        )
        
        # Combine method
        combine_method = st.selectbox(
            "Combine Method",
            options=["concatenate", "summarize_again"],
            index=0,
            help="How to combine chunk summaries",
            key=f"{key_prefix}_combine_method"
        )
        
        # Chunk size
        chunk_size = st.slider(
            "Chunk Size (words)",
            min_value=100,
            max_value=2000,
            value=1000,
            step=100,
            help="Size of text chunks for processing",
            key=f"{key_prefix}_chunk_size"
        )
        
        # Chunk overlap
        chunk_overlap = st.slider(
            "Chunk Overlap (words)",
            min_value=0,
            max_value=min(500, chunk_size - 100),
            value=100,
            step=10,
            help="Overlap between consecutive chunks",
            key=f"{key_prefix}_chunk_overlap"
        )
    
    return {
        "model_type": model_type,
        "model_name": model_name,
        "summary_length_preset": summary_length,
        "custom_max_length": custom_length,
        "style": style,
        "combine_method": combine_method,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap
    }


def render_tone_controls(key_prefix: str = "") -> Dict:
    """
    Render tone customization controls
    
    Args:
        key_prefix: Unique prefix for element keys to avoid duplicates
    
    Returns:
        Dictionary with tone settings
    """
    st.markdown("### 🎨 Tone & Style Customization")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Tone selection
        tone = st.selectbox(
            "Summary Tone",
            options=["neutral", "academic", "casual", "professional", "creative", "technical", "simple"],
            index=0,
            help="Choose the writing style for your summary",
            key=f"{key_prefix}_tone"
        )
        
        # Tone descriptions
        tone_descriptions = {
            "neutral": "📝 Balanced, objective tone suitable for general audiences",
            "academic": "🎓 Formal, scholarly language for research contexts",
            "casual": "💬 Conversational and approachable for easy reading",
            "professional": "💼 Business-appropriate for corporate contexts",
            "creative": "✨ Engaging, narrative style with vivid language",
            "technical": "⚙️ Precise language with domain-specific terminology",
            "simple": "📖 Plain language for maximum comprehension"
        }
        
        st.info(tone_descriptions.get(tone, ""))
    
    with col2:
        # Formality level indicator
        formality_map = {
            "neutral": 3, "academic": 5, "casual": 1, 
            "professional": 4, "creative": 2, "technical": 4, "simple": 2
        }
        formality = formality_map.get(tone, 3)
        
        st.markdown("**Formality Level**")
        st.progress(formality / 5)
        st.caption(f"{'Casual' if formality <= 2 else 'Moderate' if formality == 3 else 'Formal'}")
        
        # Vocabulary complexity
        complexity_map = {
            "neutral": 3, "academic": 5, "casual": 2,
            "professional": 4, "creative": 4, "technical": 5, "simple": 1
        }
        complexity = complexity_map.get(tone, 3)
        
        st.markdown("**Vocabulary Complexity**")
        st.progress(complexity / 5)
        st.caption(f"{'Simple' if complexity <= 2 else 'Moderate' if complexity == 3 else 'Advanced'}")
    
    return {
        "tone": tone,
        "formality_level": formality,
        "vocabulary_complexity": complexity
    }


def render_audio_controls(key_prefix: str = "") -> Dict:
    """
    Render audio/TTS controls
    
    Args:
        key_prefix: Unique prefix for element keys to avoid duplicates
    
    Returns:
        Dictionary with audio settings
    """
    st.markdown("### 🔊 Audio Export Settings")
    
    enable_audio = st.checkbox("Enable Audio Export", value=False, help="Convert summary to speech", key=f"{key_prefix}_enable_audio")
    
    if not enable_audio:
        return {"enabled": False}
    
    col1, col2 = st.columns(2)
    
    with col1:
        # TTS Engine selection
        engine = st.selectbox(
            "TTS Engine",
            options=["pyttsx3", "gtts", "edge_tts"],
            format_func=lambda x: {
                "pyttsx3": "🔇 Offline (pyttsx3)",
                "gtts": "🌐 Google TTS",
                "edge_tts": "🎙️ Microsoft Edge TTS (Best Quality)"
            }.get(x, x),
            index=0,
            help="Select text-to-speech engine",
            key=f"{key_prefix}_tts_engine"
        )
        
        # Language
        language = st.selectbox(
            "Language",
            options=["en-US", "en-GB", "en-AU", "es", "fr", "de", "it", "pt"],
            format_func=lambda x: {
                "en-US": "🇺🇸 English (US)",
                "en-GB": "🇬🇧 English (UK)",
                "en-AU": "🇦🇺 English (Australian)",
                "es": "🇪🇸 Spanish",
                "fr": "🇫🇷 French",
                "de": "🇩🇪 German",
                "it": "🇮🇹 Italian",
                "pt": "🇵🇹 Portuguese"
            }.get(x, x),
            index=0,
            help="Audio language",
            key=f"{key_prefix}_audio_language"
        )
    
    with col2:
        # Voice gender
        voice_gender = st.radio(
            "Voice",
            options=["female", "male"],
            format_func=lambda x: "👩 Female" if x == "female" else "👨 Male",
            horizontal=True,
            key=f"{key_prefix}_voice_gender"
        )
        
        # Speed
        speed = st.slider(
            "Speaking Speed",
            min_value=0.5,
            max_value=2.0,
            value=1.3,
            step=0.1,
            help="Adjust speaking rate",
            key=f"{key_prefix}_audio_speed"
        )
        
        # Speed label
        speed_label = "Slow" if speed < 0.8 else "Normal" if speed <= 1.2 else "Fast"
        st.caption(f"Speed: {speed_label} ({speed}x)")
    
    return {
        "enabled": True,
        "engine": engine,
        "language": language,
        "voice_gender": voice_gender,
        "speed": speed
    }


def render_audio_player(audio_bytes: bytes, filename: str = "summary_audio.mp3"):
    """
    Render audio player
    
    Args:
        audio_bytes: Audio content as bytes
        filename: Filename for download
    """
    # Audio player
    st.audio(audio_bytes, format="audio/mp3")
    
    # Duration estimate (rough)
    import struct
    try:
        size_bytes = len(audio_bytes)
        # Assume ~128kbps average
        duration_seconds = size_bytes / (128 * 1024 / 8)
        minutes = int(duration_seconds // 60)
        seconds = int(duration_seconds % 60)
        st.caption(f"⏱️ ~{minutes}:{seconds:02d}")
    except:
        pass


def render_tone_preview(original_text: str, adapted_text: str, tone: str):
    """
    Render side-by-side preview of original vs tone-adapted text
    
    Args:
        original_text: Original summary
        adapted_text: Tone-adapted summary
        tone: Applied tone name
    """
    st.markdown(f"### 🔄 Tone Preview: {tone.title()}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background: #F1F5F9; padding: 1rem; border-radius: 8px; 
                    border-left: 4px solid #64748B;">
            <div style="color: #475569; font-weight: 600; margin-bottom: 0.5rem;">
                📝 Original
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.text_area("Original", original_text[:500] + "..." if len(original_text) > 500 else original_text, 
                     height=200, label_visibility="collapsed", disabled=True)
    
    with col2:
        tone_colors = {
            "academic": "#6366F1",
            "casual": "#22C55E", 
            "professional": "#0EA5E9",
            "creative": "#F59E0B",
            "technical": "#8B5CF6",
            "simple": "#10B981",
            "neutral": "#64748B"
        }
        color = tone_colors.get(tone, "#64748B")
        
        st.markdown(f"""
        <div style="background: #F0FDF4; padding: 1rem; border-radius: 8px; 
                    border-left: 4px solid {color};">
            <div style="color: {color}; font-weight: 600; margin-bottom: 0.5rem;">
                ✨ {tone.title()} Tone
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.text_area("Adapted", adapted_text[:500] + "..." if len(adapted_text) > 500 else adapted_text,
                     height=200, label_visibility="collapsed", disabled=True)


@st.cache_resource(show_spinner="Loading summarization model...")
def _get_cached_summarizer(device: str = "cpu"):
    """Load and cache the summarizer model globally (shared across all sessions)."""
    cfg = SummarizationConfig()
    cfg.model_name = "sshleifer/distilbart-cnn-12-6"
    cfg.max_length = 130
    cfg.min_length = 40
    cfg.num_beams = 1  # Greedy for max speed
    return SummarizerFactory.create_summarizer("huggingface", config=cfg, device=device)


@st.cache_resource(show_spinner="Loading audio exporter...")
def _get_cached_audio_exporter():
    """Load and cache audio exporter globally."""
    return SummaryAudioExporter()


def preload_resources(device: str = "cpu", force: bool = False):
    """Preload summarizer and audio exporter into Streamlit session state.

    Uses @st.cache_resource for global model caching - model loads ONCE
    and is shared across all sessions/users.
    """
    if 'summarizer' in st.session_state and not force:
        return

    # Get globally cached summarizer (loads once, shared across sessions)
    try:
        summarizer = _get_cached_summarizer(device)
        st.session_state['summarizer'] = summarizer
    except Exception as e:
        st.warning(f"Could not preload summarizer: {e}")

    # Get globally cached audio exporter
    try:
        audio_exporter = _get_cached_audio_exporter()
        st.session_state['audio_exporter'] = audio_exporter
        st.session_state['audio_cfg_defaults'] = AudioConfig(speed=1.3)
    except Exception as e:
        st.warning(f"Could not preload audio exporter: {e}")


def render_progress_tracker(message: str = "", progress: float = 0.0):
    """
    Render progress tracker for long-running operations
    
    Args:
        message: Status message
        progress: Progress value (0.0 to 1.0)
    """
    progress_bar = st.progress(progress)
    status_text = st.empty()
    status_text.text(message)
    
    return progress_bar, status_text


def render_animated_processing():
    """
    Render an animated processing indicator with stages
    """
    stages = [
        ("📖 Reading document...", "Parsing and extracting text"),
        ("✂️ Chunking text...", "Splitting into manageable sections"),
        ("🤖 AI Processing...", "Generating summaries with NLP model"),
        ("🔗 Combining results...", "Merging chunk summaries"),
        ("✨ Finalizing...", "Preparing output")
    ]
    
    placeholder = st.empty()
    
    return placeholder, stages


def render_quality_metrics(metrics: Dict):
    """
    Render quality metrics with visual indicators
    
    Args:
        metrics: Dictionary containing quality metrics
    """
    st.markdown("### 📊 Quality Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    # Coherence score
    with col1:
        coherence = metrics.get('coherence_score', 0)
        color = "#22C55E" if coherence > 0.7 else "#F59E0B" if coherence > 0.4 else "#EF4444"
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 8px; text-align: center; border: 1px solid #E2E8F0;">
            <div style="font-size: 2rem; color: {color}; font-weight: 700;">{coherence:.0%}</div>
            <div style="color: #64748B; font-size: 0.9rem;">Coherence</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Coverage score
    with col2:
        coverage = metrics.get('coverage_score', 0)
        color = "#22C55E" if coverage > 0.7 else "#F59E0B" if coverage > 0.4 else "#EF4444"
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 8px; text-align: center; border: 1px solid #E2E8F0;">
            <div style="font-size: 2rem; color: {color}; font-weight: 700;">{coverage:.0%}</div>
            <div style="color: #64748B; font-size: 0.9rem;">Coverage</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Brevity score
    with col3:
        brevity = metrics.get('brevity_score', 0)
        color = "#22C55E" if brevity > 0.7 else "#F59E0B" if brevity > 0.4 else "#EF4444"
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 8px; text-align: center; border: 1px solid #E2E8F0;">
            <div style="font-size: 2rem; color: {color}; font-weight: 700;">{brevity:.0%}</div>
            <div style="color: #64748B; font-size: 0.9rem;">Brevity</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ROUGE scores if available
    if 'rouge_1' in metrics or 'rouge_2' in metrics:
        st.markdown("#### ROUGE Scores")
        rouge_cols = st.columns(3)
        
        with rouge_cols[0]:
            st.metric("ROUGE-1", f"{metrics.get('rouge_1', 0):.3f}")
        with rouge_cols[1]:
            st.metric("ROUGE-2", f"{metrics.get('rouge_2', 0):.3f}")
        with rouge_cols[2]:
            st.metric("ROUGE-L", f"{metrics.get('rouge_l', 0):.3f}")


def render_error_message(error: str, suggestions: list = None):
    """
    Render a professional error message with suggestions
    
    Args:
        error: Error message
        suggestions: List of suggestions to fix the error
    """
    st.markdown(f"""
    <div style="background: #FEF2F2; border: 1px solid #FECACA; border-radius: 8px; padding: 1rem; margin: 1rem 0;">
        <div style="color: #DC2626; font-weight: 600; margin-bottom: 0.5rem;">
            ❌ Error
        </div>
        <div style="color: #7F1D1D;">
            {error}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if suggestions:
        st.markdown("**💡 Suggestions:**")
        for suggestion in suggestions:
            st.markdown(f"- {suggestion}")


def render_success_message(message: str, details: str = None):
    """
    Render a professional success message
    
    Args:
        message: Success message
        details: Additional details
    """
    st.markdown(f"""
    <div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 8px; padding: 1rem; margin: 1rem 0;">
        <div style="color: #16A34A; font-weight: 600; margin-bottom: 0.5rem;">
            ✅ Success
        </div>
        <div style="color: #166534;">
            {message}
        </div>
        {f'<div style="color: #4ADE80; font-size: 0.9rem; margin-top: 0.5rem;">{details}</div>' if details else ''}
    </div>
    """, unsafe_allow_html=True)


def render_multi_level_summary(multi_level_data: Dict):
    """
    Render multi-level summary with tabs
    
    Args:
        multi_level_data: Dictionary containing multi-level summary data
    """
    st.markdown("### 📚 Multi-Level Summary")
    
    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Executive Summary", "📝 Detailed Summary", "🔑 Key Points", "🏷️ Themes"])
    
    with tab1:
        exec_summary = multi_level_data.get('executive_summary', 'No executive summary available.')
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%); 
                    padding: 1.5rem; border-radius: 12px; border-left: 4px solid #6366F1;">
            <p style="font-size: 1.1rem; line-height: 1.7; color: #1E293B; margin: 0;">{exec_summary}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with tab2:
        detailed = multi_level_data.get('detailed_summary', 'No detailed summary available.')
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                    box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
            {detailed.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)
    
    with tab3:
        key_points = multi_level_data.get('key_points', [])
        if key_points:
            for i, point in enumerate(key_points, 1):
                st.markdown(f"""
                <div style="background: #f0fdf4; padding: 0.75rem 1rem; border-radius: 8px; 
                            margin-bottom: 0.5rem; border-left: 3px solid #22c55e;">
                    <span style="color: #16a34a; font-weight: 600;">{i}.</span> {point}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No key points extracted.")
    
    with tab4:
        themes = multi_level_data.get('key_themes', [])
        if themes:
            theme_tags = " ".join([f'<span style="background: #dcfce7; color: #166534; padding: 0.25rem 0.75rem; border-radius: 999px; font-size: 0.9rem; margin-right: 0.5rem; display: inline-block; margin-bottom: 0.5rem;">🏷️ {theme}</span>' for theme in themes])
            st.markdown(f"""
            <div style="padding: 1rem;">
                {theme_tags}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("No themes identified.")


def render_summary_result(result: Dict, book_info: Optional[Dict] = None):
    """
    Render summary results with enhanced display
    
    Args:
        result: Summary result dictionary
        book_info: Optional book information
    """
    st.markdown("## 📋 Summary Result")
    
    # Metadata section
    if book_info:
        with st.expander("📚 Book Information", expanded=False):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Title", book_info.get('title', 'N/A'))
            with col2:
                st.metric("Author", book_info.get('author', 'N/A'))
            with col3:
                st.metric("Language", result.get('metadata', {}).get('language', 'N/A'))
    
    # Statistics
    stats = result.get('statistics', {})
    if stats:
        st.markdown("### 📊 Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Original Length",
                f"{stats.get('original_length', 0):,} words"
            )
        with col2:
            st.metric(
                "Summary Length",
                f"{stats.get('summary_length', 0):,} words"
            )
        with col3:
            compression = stats.get('compression_ratio', 0)
            st.metric(
                "Compression Ratio",
                f"{compression:.1f}x"
            )
        with col4:
            st.metric(
                "Chunks Processed",
                stats.get('total_chunks', 0)
            )
    
    # Main summary
    st.markdown("### 📝 Final Summary")
    summary_container = st.container()
    with summary_container:
        # Clean and sanitize summary text
        summary_text = result.get('final_summary', 'No summary available')
        # Remove problematic unicode characters and normalize
        import unicodedata
        summary_text = unicodedata.normalize('NFKD', summary_text)
        # Replace common problematic characters
        replacements = {
            '\u2018': "'", '\u2019': "'",  # Smart quotes to regular
            '\u201c': '"', '\u201d': '"',  # Smart double quotes
            '\u2013': '-', '\u2014': '-',  # En/em dashes
            '\u2026': '...',  # Ellipsis
            '\u00a0': ' ',    # Non-breaking space
            '\u00b7': ' ',    # Middle dot
            '\ufffd': '',     # Replacement character
        }
        for old, new in replacements.items():
            summary_text = summary_text.replace(old, new)
        # Remove any remaining non-printable characters
        summary_text = ''.join(char for char in summary_text if char.isprintable() or char in '\n\r\t')
        
        st.markdown(
            f"""
            <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); 
                        border-left: 4px solid #22c55e;
                        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        font-size: 1rem;
                        line-height: 1.7;
                        color: #1f2937;
                        letter-spacing: 0.01em;">
                {summary_text.replace(chr(10), '<br>')}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Copy to clipboard button
    if st.button("📋 Copy to Clipboard", key="copy_summary"):
        st.write("✅ Summary copied to clipboard!")
        st.code(result.get('final_summary', ''), language=None)
    
    # Chunk summaries (expandable)
    chunk_summaries = result.get('chunk_summaries', [])
    if chunk_summaries:
        with st.expander(f"🔍 View Chunk Summaries ({len(chunk_summaries)} chunks)", expanded=False):
            for i, chunk in enumerate(chunk_summaries):
                st.markdown(f"**Chunk {i+1}**")
                st.markdown(f"*Position: {chunk.get('start_position', 0)} - {chunk.get('end_position', 0)}*")
                st.markdown(f"*Length: {chunk.get('original_length', 0)} → {chunk.get('summary_length', 0)} words*")
                st.text_area(
                    f"Chunk {i+1} Summary",
                    chunk.get('summary', ''),
                    height=100,
                    key=f"chunk_{i}",
                    label_visibility="collapsed"
                )
                if i < len(chunk_summaries) - 1:
                    st.divider()


def render_export_options(book_id: int, api_url: str, token: str):
    """
    Render export options for summaries
    
    Args:
        book_id: ID of the book
        api_url: API base URL
        token: Authentication token
    """
    st.markdown("### 💾 Export Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        export_format = st.selectbox(
            "Export Format",
            options=["txt", "pdf"],
            index=0,
            help="Choose export format"
        )
    
    with col2:
        include_metadata = st.checkbox("Include Metadata", value=True)
        include_chunks = st.checkbox("Include Chunk Summaries", value=False)
    
    if st.button("📥 Download Summary", type="primary"):
        import requests
        
        # Make export request
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "book_id": book_id,
            "format": export_format,
            "include_metadata": include_metadata,
            "include_chunk_summaries": include_chunks
        }
        
        try:
            response = requests.post(
                f"{api_url}/api/books/export",
                json=payload,
                headers=headers
            )
            
            if response.status_code == 200:
                # Create download button
                filename = f"summary_{book_id}.{export_format}"
                st.download_button(
                    label=f"⬇️ Download {export_format.upper()}",
                    data=response.content,
                    file_name=filename,
                    mime="application/pdf" if export_format == "pdf" else "text/plain"
                )
                st.success("✅ Export ready for download!")
            else:
                st.error(f"❌ Export failed: {response.text}")
        except Exception as e:
            st.error(f"❌ Error during export: {str(e)}")


def render_model_info_card():
    """Render information card about available models"""
    with st.expander("ℹ️ Model Information", expanded=False):
        st.markdown("""
        ### Available Summarization Models
        
        **BART Large CNN** (Default)
        - Best for: News articles and general text
        - Speed: Medium | Quality: High
        
        **PEGASUS XSum**
        - Best for: Extreme summarization (very short summaries)
        - Speed: Medium | Quality: High
        
        **T5 Base**
        - Best for: Balanced performance
        - Speed: Fast | Quality: Medium
        
        **T5 Large**
        - Best for: High-quality summaries
        - Speed: Slow | Quality: High
        
        **DistilBART CNN**
        - Best for: Fast processing
        - Speed: Fast | Quality: Medium
        
        **Simple Extractive**
        - Best for: Quick previews, no model download needed
        - Speed: Very Fast | Quality: Low
        """)


def render_quick_tips():
    """Render quick tips for users"""
    with st.expander("💡 Quick Tips", expanded=False):
        st.markdown("""
        ### Tips for Best Results
        
        1. **Choose the right model**: 
           - Use BART for general content
           - Use PEGASUS for very concise summaries
           - Use Simple mode for quick previews
        
        2. **Adjust chunk size**:
           - Larger chunks (1500-2000 words): Better context, slower processing
           - Smaller chunks (500-1000 words): Faster, may lose some context
        
        3. **Summary length**:
           - Short: Quick overview (~100 words)
           - Medium: Balanced detail (~150 words)
           - Long: Comprehensive (~250 words)
        
        4. **Output style**:
           - Paragraph: Traditional reading format
           - Bullets: Easy scanning of key points
           - Numbered: Sequential information
        
        5. **Combine method**:
           - Concatenate: Faster, preserves all chunk information
           - Summarize again: Slower, more coherent final summary
        """)


def render_upload_area():
    """
    Render an enhanced upload area with drag-and-drop styling
    """
    st.markdown("""
    <div style="border: 2px dashed #CBD5E1; border-radius: 12px; padding: 2rem; text-align: center; 
                background: #F8FAFC; margin: 1rem 0; transition: all 0.2s;">
        <div style="font-size: 3rem; margin-bottom: 0.5rem;">📤</div>
        <div style="color: #64748B; font-weight: 500;">Drag and drop your file here</div>
        <div style="color: #94A3B8; font-size: 0.9rem; margin-top: 0.5rem;">
            Supports PDF, TXT, DOCX files up to 10MB
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_processing_animation():
    """
    Render processing animation with custom styling
    """
    st.markdown("""
    <style>
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    .processing-dot {
        animation: pulse 1.5s ease-in-out infinite;
    }
    </style>
    <div style="text-align: center; padding: 2rem;">
        <div style="font-size: 4rem;" class="processing-dot">🤖</div>
        <div style="color: #1E40AF; font-weight: 600; font-size: 1.2rem; margin-top: 1rem;">
            AI is processing your document...
        </div>
        <div style="color: #64748B; margin-top: 0.5rem;">
            This may take a few moments depending on document size
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_comparison_view(original_text: str, summary_text: str):
    """
    Render side-by-side comparison of original and summary
    
    Args:
        original_text: Original text (truncated)
        summary_text: Summary text
    """
    st.markdown("### 📊 Comparison View")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background: #FEF3C7; padding: 0.5rem 1rem; border-radius: 8px 8px 0 0; 
                    border-bottom: 2px solid #F59E0B;">
            <span style="color: #92400E; font-weight: 600;">📄 Original Text (Preview)</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Truncate original for preview
        preview = original_text[:500] + "..." if len(original_text) > 500 else original_text
        st.text_area("Original", preview, height=300, label_visibility="collapsed", disabled=True)
    
    with col2:
        st.markdown("""
        <div style="background: #D1FAE5; padding: 0.5rem 1rem; border-radius: 8px 8px 0 0; 
                    border-bottom: 2px solid #10B981;">
            <span style="color: #065F46; font-weight: 600;">📝 AI Summary</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.text_area("Summary", summary_text, height=300, label_visibility="collapsed", disabled=True)


def render_stats_cards(stats: Dict):
    """
    Render statistics cards with visual appeal
    
    Args:
        stats: Dictionary of statistics
    """
    cols = st.columns(4)
    
    card_data = [
        ("Original Words", stats.get('original_length', 0), "📄", "#22c55e"),
        ("Summary Words", stats.get('summary_length', 0), "📝", "#16a34a"),
        ("Compression", f"{stats.get('compression_ratio', 0):.1f}x", "📉", "#F59E0B"),
        ("Chunks", stats.get('total_chunks', 1), "🧩", "#8B5CF6")
    ]
    
    for i, (label, value, icon, color) in enumerate(card_data):
        with cols[i]:
            st.markdown(f"""
            <div style="background: white; padding: 1.25rem; border-radius: 12px; 
                        box-shadow: 0 1px 3px rgba(0,0,0,0.1); text-align: center;
                        border-top: 3px solid {color};">
                <div style="font-size: 1.5rem; margin-bottom: 0.25rem;">{icon}</div>
                <div style="font-size: 1.75rem; font-weight: 700; color: {color};">
                    {value:,} if isinstance(value, int) else {value}
                </div>
                <div style="color: #64748B; font-size: 0.85rem; margin-top: 0.25rem;">{label}</div>
            </div>
            """.replace("{value:,}", f"{value:,}" if isinstance(value, int) else str(value)), unsafe_allow_html=True)


def render_feature_badge(feature: str, enabled: bool = True):
    """
    Render a feature badge
    
    Args:
        feature: Feature name
        enabled: Whether feature is enabled
    """
    if enabled:
        return f'<span style="background: #DCFCE7; color: #166534; padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.75rem; margin-right: 0.25rem;">✓ {feature}</span>'
    else:
        return f'<span style="background: #FEE2E2; color: #991B1B; padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.75rem; margin-right: 0.25rem;">✗ {feature}</span>'


def create_download_section(summary: str, metadata: Dict, api_url: str, token: str, book_id: int):
    """
    Create a professional download section
    
    Args:
        summary: Summary text
        metadata: Summary metadata
        api_url: API base URL
        token: Auth token
        book_id: Book ID
    """
    st.markdown("""
    <div style="background: linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%); 
                padding: 1.5rem; border-radius: 12px; margin: 1rem 0;">
        <h4 style="color: #3730A3; margin: 0 0 1rem 0;">💾 Export Your Summary</h4>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Download TXT", use_container_width=True):
            st.download_button(
                label="⬇️ Save as TXT",
                data=summary,
                file_name=f"summary_{book_id}.txt",
                mime="text/plain"
            )
    
    with col2:
        st.button("📑 Download PDF", use_container_width=True, disabled=False)
    
    with col3:
        st.button("📋 Copy to Clipboard", use_container_width=True)
