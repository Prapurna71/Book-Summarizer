"""
Dashboard Pages for Book Summarizer
Contains main dashboard and user-facing tabs: summarize, documents, profile.
"""
import streamlit as st
import time
import hashlib
import unicodedata

from ..utils import make_request, logout
from ..components import render_header

# Import audio components from app module
from app.streamlit_components import render_audio_player
from app.tone_adapter import ToneAdapter
from app.audio_generator import AudioGenerator, AudioConfig, TTSEngine, VoiceGender


@st.cache_data(show_spinner=False, ttl=3600)
def generate_cached_audio(text_hash: str, text: str, engine: str, language: str, voice_gender: str, speed: float):
    """
    Generate audio with caching to avoid regenerating on every page load.
    Uses text_hash as cache key for efficiency.
    """
    try:
        config = AudioConfig(
            engine=TTSEngine(engine),
            language=language,
            voice_gender=VoiceGender(voice_gender),
            speed=speed
        )
        generator = AudioGenerator(config)
        success, audio_bytes, message = generator.text_to_speech(text)
        if success and audio_bytes:
            return audio_bytes
        return None
    except Exception as e:
        return None


def dashboard_page():
    """Sleek Modern Dashboard with Enhanced Navigation"""
    
    # Clean styles for dashboard - hide top bar
    st.markdown("""
    <style>
        .stApp .main .block-container { max-width: 1200px !important; padding: 1rem 2rem !important; }
        hr { display: none !important; }
        /* Hide top white bar */
        header, header[data-testid="stHeader"], .stAppHeader,
        [data-testid="stDecoration"], .stDecoration,
        [data-testid="stStatusWidget"], .stApp > header {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            max-height: 0 !important;
        }
        /* Remove any top borders/shadows */
        .stApp, .stApp > div, .main, .block-container {
            border-top: none !important;
            box-shadow: none !important;
        }
        /* Enhanced navigation styling */
        .dashboard-nav {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(255, 255, 255, 0.9);
            padding: 0.5rem;
            border-radius: 16px;
            backdrop-filter: blur(10px);
            border: 1px solid var(--brand-200);
            margin-bottom: 1rem;
        }
        .nav-item {
            padding: 0.6rem 1.25rem;
            border-radius: 12px;
            font-weight: 600;
            font-size: 0.9rem;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            color: var(--text-secondary);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .nav-item:hover {
            background: var(--brand-50);
            color: var(--brand-700);
        }
        .nav-item.active {
            background: var(--brand-gradient);
            color: white;
            box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
        }
        /* Page transition animation */
        .dashboard-content {
            animation: fade-in-up 0.4s ease-out;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Get username for welcome message
    username = st.session_state.user.get('username', 'User') if st.session_state.user else 'User'
    
    # Enhanced Header with Welcome message
    st.markdown(f"""
    <div class="page-transition" style="display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0 1rem; 
         border-bottom: 1px solid #e5e7eb; margin-bottom: 1rem;">
        <div style="display: flex; align-items: center; gap: 0.65rem;">
            <div style="width: 40px; height: 40px; background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%); border-radius: 10px; 
                 display: flex; align-items: center; justify-content: center; font-size: 1.25rem;
                 box-shadow: 0 2px 8px rgba(34, 197, 94, 0.2);">📚</div>
            <div>
                <span style="font-family: 'Poppins', sans-serif; font-size: 1.2rem; font-weight: 700; 
                      color: #1f2937;">
                    Book Summarizer
                </span>
            </div>
        </div>
        <div style="display: flex; align-items: center; gap: 1rem;">
            <div style="background: #f9fafb; padding: 0.4rem 0.85rem; border-radius: 50px; 
                 border: 1px solid #e5e7eb;">
                <span style="font-family: 'Inter', sans-serif; font-size: 0.85rem; color: #6b7280;">
                    Welcome back, <strong style="color: #1f2937;">{username}</strong> 👋
                </span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Import admin_tab here to avoid circular import
    from .admin import admin_tab
    
    # Navigation tabs - minimal with styled logout
    if st.session_state.user and st.session_state.user.get('role') == 'admin':
        nav_items = [
            ("⚙️ Admin", 'admin'),
            ("👤 Profile", 'profile'),
            ("🚪 Logout", 'logout'),
        ]
    else:
        nav_items = [
            ("📄 Summarize", 'summarize'),
            ("📚 Documents", 'documents'),
            ("👤 Profile", 'profile'),
            ("🚪 Logout", 'logout'),
        ]

    # Inject logout button styling - red color for the last nav button
    st.markdown('''
    <style>
        /* Red logout button styling - target by button text/key */
        button[kind="secondary"]:has(p:contains("Logout")),
        div[data-testid="stHorizontalBlock"] > div:last-child button[kind="secondary"] {
            background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
            color: white !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.25) !important;
        }
        div[data-testid="stHorizontalBlock"] > div:last-child button[kind="secondary"]:hover {
            background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 16px rgba(239, 68, 68, 0.35) !important;
        }
    </style>
    ''', unsafe_allow_html=True)
    
    # Create columns for tabs with better spacing
    nav_cols = st.columns(len(nav_items), gap="small")
    for i, (label, tab) in enumerate(nav_items):
        with nav_cols[i]:
            current_tab = st.session_state.get('dashboard_tab', 'summarize')
            if tab == 'logout':
                if st.button(label, key=f"nav_{tab}", use_container_width=True, type="secondary"):
                    logout()
            else:
                btn_type = "primary" if current_tab == tab else "secondary"
                if st.button(label, key=f"nav_{tab}", use_container_width=True, type=btn_type):
                    st.session_state.dashboard_tab = tab
                    st.rerun()
    
    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)
    
    # Content area with transition
    st.markdown('<div class="dashboard-content">', unsafe_allow_html=True)
    default_tab = 'admin' if (st.session_state.user and st.session_state.user.get('role') == 'admin') else 'summarize'
    current_tab = st.session_state.get('dashboard_tab', default_tab)
    
    if current_tab == 'summarize':
        summarize_tab()
    elif current_tab == 'documents':
        documents_tab()
    elif current_tab == 'profile':
        profile_tab()
    elif current_tab == 'admin':
        admin_tab()
    
    st.markdown('</div>', unsafe_allow_html=True)



def summarize_tab():
    """Sleek Summarization Interface with Enhanced UX"""
    st.markdown("""
    <div class="page-transition" style="text-align: center; padding: 0.5rem 0 1.5rem 0;">
        <h2 style="font-family: 'Poppins', sans-serif; font-size: 1.65rem; font-weight: 700; 
             color: #1f2937; margin: 0 0 0.35rem 0;">
            Create Summary
        </h2>
        <p style="color: #6b7280; font-size: 0.95rem; margin-top: 0.15rem;">
            Upload a document or paste text to generate an AI-powered summary
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs for Upload or Paste (show only one at a time)
    input_tab1, input_tab2 = st.tabs(["📤 Upload File", "📝 Paste Text"])
    
    with input_tab1:
        # Two-column layout: Upload on left, controls on right
        upload_col, controls_col = st.columns([1.2, 1], gap="large")
        
        with upload_col:
            st.markdown("<p style='font-weight: 700; font-size: 1rem; color: #374151; margin-bottom: 0.5rem;'>📤 Upload Document</p>", unsafe_allow_html=True)
            uploaded_file = st.file_uploader(
                "Drop your file here or click to browse",
                type=['txt', 'pdf'],
                help="Supports TXT and PDF files"
            )
            
            if uploaded_file:
                st.success(f"✅ File uploaded: {uploaded_file.name}")
                # Show word count
                try:
                    content = uploaded_file.getvalue()
                    if uploaded_file.name.endswith('.txt'):
                        text = content.decode('utf-8', errors='ignore')
                        word_count = len(text.split())
                    else:
                        word_count = len(content) // 6  # Rough estimate for PDFs
                    st.info(f"📊 Estimated words: **{word_count:,}**")
                except:
                    pass
        
        with controls_col:
            st.markdown("<p style='font-weight: 700; font-size: 1rem; color: #374151; margin-bottom: 0.5rem;'>⚙️ Summary Options</p>", unsafe_allow_html=True)
            
            summary_length = st.selectbox(
                "📏 Summary Length",
                options=["Short", "Medium", "Long"],
                index=1,
                format_func=lambda x: {"Short": "📝 Short", "Medium": "📄 Medium", "Long": "📚 Long"}.get(x, x),
                key="upload_length"
            )
            
            tone_choice = st.selectbox(
                "🎨 Summary Tone",
                options=["neutral", "academic", "casual", "professional", "creative", "technical", "simple"],
                format_func=lambda x: {"neutral": "📝 Neutral", "academic": "🎓 Academic", "casual": "💬 Casual",
                                      "professional": "💼 Professional", "creative": "✨ Creative",
                                      "technical": "⚙️ Technical", "simple": "📖 Simple"}.get(x, x),
                key="upload_tone"
            )
            
            style_choice = st.selectbox(
                "📝 Summary Style",
                options=["paragraph", "bullets", "numbered"],
                format_func=lambda x: {"paragraph": "📄 Paragraph", "bullets": "📌 Bullet Points", 
                                      "numbered": "🔢 Numbered List"}.get(x, x),
                key="upload_style"
            )
        
        # Summarize button (centered, not full width)
        if uploaded_file:
            audio_settings = {"enabled": True, "engine": "edge_tts", "language": "en-US", 
                             "voice_gender": "female", "speed": 1.0}
            
            col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
            with col_btn2:
                summarize_clicked = st.button("✨ Summarize", key="summarize_upload", use_container_width=True, type="primary")
            
            if summarize_clicked:
                with st.spinner("Uploading and processing..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                    params = {"title": uploaded_file.name.rsplit('.', 1)[0], "summary_length": summary_length.lower()}
                    
                    upload_response = make_request("POST", "/api/books/upload", files=files, params=params)
                    
                    if upload_response and upload_response.status_code == 201:
                        book_data = upload_response.json()
                        book_id = book_data.get('book_id')
                        
                        with st.spinner("Generating summary..."):
                            payload = {
                                "book_id": book_id, "model_type": "simple", "model_name": "simple",
                                "summary_length_preset": summary_length.lower(), "style": style_choice,
                                "chunk_size": 1000, "chunk_overlap": 50
                            }
                            
                            summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                            
                            if summary_response and summary_response.status_code == 200:
                                result = summary_response.json()
                                result['tone_settings'] = {"tone": tone_choice}
                                result['audio_settings'] = audio_settings
                                
                                # Generate audio immediately with summary
                                if audio_settings.get('enabled', True):
                                    with st.spinner("Generating audio..."):
                                        try:
                                            summary_text = result.get('final_summary', '')
                                            text_hash = hashlib.md5(summary_text.encode()).hexdigest()
                                            audio_bytes = generate_cached_audio(
                                                text_hash,
                                                summary_text,
                                                audio_settings.get('engine', 'edge_tts'),
                                                audio_settings.get('language', 'en-US'),
                                                audio_settings.get('voice_gender', 'female'),
                                                audio_settings.get('speed', 1.0)
                                            )
                                            if audio_bytes:
                                                result['audio_data'] = audio_bytes
                                        except Exception as e:
                                            pass  # Continue without audio if it fails
                                
                                st.session_state.summary_result = result
                                st.session_state.dashboard_tab = 'result'
                                st.rerun()
                            else:
                                st.error("Failed to generate summary")
                    else:
                        st.error("Failed to upload file")
    
    with input_tab2:
        # Paste Text Section - Two column layout
        paste_col1, paste_col2 = st.columns([1.2, 1], gap="large")
        
        with paste_col1:
            st.markdown("<p style='font-weight: 700; font-size: 1rem; color: #374151; margin-bottom: 0.5rem;'>📝 Enter Your Text</p>", unsafe_allow_html=True)
            text_input = st.text_area("Enter your text here...", height=200, placeholder="Paste or type text...")
            title = st.text_input("Document Title (optional)", placeholder="My Document")
            if text_input.strip():
                word_count = len(text_input.split())
                st.info(f"📊 Word count: **{word_count:,}**")
        
        with paste_col2:
            st.markdown("<p style='font-weight: 700; font-size: 1rem; color: #374151; margin-bottom: 0.5rem;'>⚙️ Summary Options</p>", unsafe_allow_html=True)
            
            summary_length_paste = st.selectbox(
                "📏 Summary Length",
                options=["Short", "Medium", "Long"],
                index=1,
                format_func=lambda x: {"Short": "📝 Short", "Medium": "📄 Medium", "Long": "📚 Long"}.get(x, x),
                key="paste_length"
            )
            
            tone_choice_paste = st.selectbox(
                "🎨 Summary Tone",
                options=["neutral", "academic", "casual", "professional", "creative", "technical", "simple"],
                format_func=lambda x: {"neutral": "📝 Neutral", "academic": "🎓 Academic", "casual": "💬 Casual",
                                      "professional": "💼 Professional", "creative": "✨ Creative",
                                      "technical": "⚙️ Technical", "simple": "📖 Simple"}.get(x, x),
                key="paste_tone"
            )
            
            style_choice_paste = st.selectbox(
                "📝 Summary Style",
                options=["paragraph", "bullets", "numbered"],
                format_func=lambda x: {"paragraph": "📄 Paragraph", "bullets": "📌 Bullet Points", 
                                      "numbered": "🔢 Numbered List"}.get(x, x),
                key="paste_style"
            )
        
        if text_input.strip():
            audio_settings_paste = {"enabled": True, "engine": "edge_tts", "language": "en-US",
                                   "voice_gender": "female", "speed": 1.0}
            
            col_pbtn1, col_pbtn2, col_pbtn3 = st.columns([1, 2, 1])
            with col_pbtn2:
                summarize_paste_clicked = st.button("✨ Summarize Text", key="summarize_paste", use_container_width=True, type="primary")
            
            if summarize_paste_clicked:
                with st.spinner("Processing..."):
                    create_response = make_request(
                        "POST", "/api/books/",
                        json={"title": title or "Pasted Text", "content": text_input,
                              "summary_length": summary_length_paste.lower(), "summary_format": "paragraphs"}
                    )
                    
                    if create_response and create_response.status_code == 201:
                        book_data = create_response.json()
                        book_id = book_data.get('id')
                        
                        with st.spinner("Generating summary..."):
                            payload = {
                                "book_id": book_id, "model_type": "simple", "model_name": "simple",
                                "summary_length_preset": summary_length_paste.lower(), "style": style_choice_paste,
                                "chunk_size": 1000, "chunk_overlap": 50
                            }
                            
                            summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                            
                            if summary_response and summary_response.status_code == 200:
                                result = summary_response.json()
                                result['tone_settings'] = {"tone": tone_choice_paste}
                                result['audio_settings'] = audio_settings_paste
                                
                                # Generate audio immediately with summary
                                if audio_settings_paste.get('enabled', True):
                                    with st.spinner("Generating audio..."):
                                        try:
                                            summary_text = result.get('final_summary', '')
                                            text_hash = hashlib.md5(summary_text.encode()).hexdigest()
                                            audio_bytes = generate_cached_audio(
                                                text_hash,
                                                summary_text,
                                                audio_settings_paste.get('engine', 'edge_tts'),
                                                audio_settings_paste.get('language', 'en-US'),
                                                audio_settings_paste.get('voice_gender', 'female'),
                                                audio_settings_paste.get('speed', 1.0)
                                            )
                                            if audio_bytes:
                                                result['audio_data'] = audio_bytes
                                        except Exception as e:
                                            pass  # Continue without audio if it fails
                                
                                st.session_state.summary_result = result
                                st.session_state.dashboard_tab = 'result'
                                st.rerun()
                            else:
                                st.error("Failed to generate summary")
                    else:
                        st.error("Failed to create document")
    
    if st.session_state.get('dashboard_tab') == 'result' and st.session_state.summary_result:
        show_summary_result()


def show_summary_result():
    """Display stunning summary result with modern design"""
    result = st.session_state.summary_result
    
    show_regenerate = st.session_state.get('show_update_options', False)
    
    # Normal summary display
    st.markdown("""
    <div class="page-transition" style="text-align: center; margin-bottom: 1.25rem;">
        <h2 style="font-family: 'Poppins', sans-serif; font-size: 1.65rem; font-weight: 700; 
             color: #1f2937; margin: 0 0 0.25rem 0;">
            ✅ Summary Ready
        </h2>
        <p style="color: #6b7280; font-size: 0.9rem; margin-top: 0.25rem;">
            Your AI-powered summary has been generated
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats Row with enhanced design
    stats = result.get('statistics', {})
    col1, col2, col3 = st.columns(3, gap="small")
    with col1:
        st.markdown(f"""
        <div class="card-elevated" style="background: linear-gradient(135deg, #f3e8ff, #e9d5ff); padding: 1.25rem; text-align: center;">
            <div style="font-size: 1.75rem; font-weight: 900; background: linear-gradient(135deg, #7c3aed, #a855f7);
                 -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{stats.get('original_length', 0):,}</div>
            <div style="font-size: 0.75rem; color: #6b21a8; font-weight: 600; text-transform: uppercase; margin-top: 0.25rem;">
                Original Words
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="card-elevated" style="background: linear-gradient(135deg, #dcfce7, #bbf7d0); padding: 1.25rem; text-align: center;">
            <div style="font-size: 1.75rem; font-weight: 900; background: var(--brand-gradient);
                 -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{stats.get('summary_length', 0):,}</div>
            <div style="font-size: 0.75rem; color: #166534; font-weight: 600; text-transform: uppercase; margin-top: 0.25rem;">
                Summary Words
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        ratio = stats.get('compression_ratio', 1) or 1
        st.markdown(f"""
        <div class="card-elevated" style="background: linear-gradient(135deg, #ffedd5, #fed7aa); padding: 1.25rem; text-align: center;">
            <div style="font-size: 1.75rem; font-weight: 900; background: linear-gradient(135deg, #ea580c, #f97316);
                 -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{ratio:.1f}x</div>
            <div style="font-size: 0.75rem; color: #9a3412; font-weight: 600; text-transform: uppercase; margin-top: 0.25rem;">
                Compression
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # Content layout - side-by-side summary and controls
    summary_col, controls_col = st.columns([2, 1.2], gap="medium")
    
    summary_text = result.get('final_summary', 'No summary available')
    tone_settings = result.get('tone_settings', {})
    selected_tone = tone_settings.get('tone', 'neutral')
    
    @st.cache_data(show_spinner=False)
    def get_adapted_summary(text, tone):
        if tone != 'neutral':
            try:
                adapter = ToneAdapter()
                return adapter.adapt_summary(text, tone)
            except:
                return text
        return text
    
    adapted_summary = get_adapted_summary(summary_text, selected_tone)
    
    # Clean summary text for proper display
    adapted_summary = unicodedata.normalize('NFKD', adapted_summary)
    char_replacements = {
        '\u2018': "'", '\u2019': "'",  # Smart quotes
        '\u201c': '"', '\u201d': '"',  # Smart double quotes
        '\u2013': '-', '\u2014': '-',  # Dashes
        '\u2026': '...',  # Ellipsis
        '\u00a0': ' ', '\u00b7': ' ',  # Spaces
        '\ufffd': '',  # Replacement char
    }
    for old, new in char_replacements.items():
        adapted_summary = adapted_summary.replace(old, new)
    adapted_summary = ''.join(c for c in adapted_summary if c.isprintable() or c in '\n\r\t')
    
    with summary_col:
        tone_badges = {"neutral": "📝 Neutral", "academic": "🎓 Academic", "casual": "💬 Casual",
                      "professional": "💼 Professional", "creative": "✨ Creative", 
                      "technical": "⚙️ Technical", "simple": "📖 Simple"}
        st.markdown(f"<p style='color: var(--text-secondary); font-weight: 700; font-size: 0.9rem;'>Tone: {tone_badges.get(selected_tone, '📝 Neutral')}</p>", unsafe_allow_html=True)
        
        # Convert newlines to <br> for proper bullet/numbered list display
        display_summary = adapted_summary.replace('\n', '<br>')
        
        st.markdown(f"""
        <div style="background: white; border: 1px solid var(--border-subtle); border-radius: 12px; padding: 1.5rem; 
                    line-height: 1.8; color: var(--text-primary); font-size: 1.05rem; max-height: 600px; overflow-y: auto;
                    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    letter-spacing: 0.01em;">
            {display_summary}
        </div>
        """, unsafe_allow_html=True)
    
    with controls_col:
        # Regenerate controls (shown when Regenerate button is clicked)
        if show_regenerate:
            st.markdown("""
            <div style="background: white; border-radius: 12px; border: 1px solid #e5e7eb; padding: 0.75rem; margin-bottom: 0.75rem;">
                <h4 style="font-family: 'Inter', sans-serif; font-size: 1rem; font-weight: 700; color: #1f2937; margin: 0; text-align: center;">
                    🔄 Regenerate Summary
                </h4>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("regenerate_form"):
                new_style = st.selectbox("Style", ["paragraph", "bullets", "numbered"], index=0, format_func=lambda x: {
                    "paragraph": "📄 Paragraph", "bullets": "📌 Bullets", "numbered": "🔢 Numbered"
                }.get(x, x))
                
                new_size = st.selectbox("Length", ["Short", "Medium", "Long"], index=1)
                
                new_tone = st.selectbox("Tone", ["neutral", "academic", "casual", "professional", "simple"],
                    format_func=lambda x: {
                        "neutral": "📝 Neutral", "academic": "🎓 Academic", "casual": "💬 Casual",
                        "professional": "💼 Professional", "simple": "📖 Simple"
                    }.get(x, x))
                
                submitted = st.form_submit_button("✅ Regenerate", use_container_width=True, type="primary")
                cancel = st.form_submit_button("❌ Cancel", use_container_width=True)
                
                if cancel:
                    st.session_state.show_update_options = False
                    st.rerun()
                
                if submitted:
                    with st.spinner("🎨 Regenerating summary..."):
                        payload = {
                            "book_id": result.get('book_id'), "style": new_style,
                            "combine_method": "concatenate", "summary_length_preset": new_size.lower(),
                            "model_type": "simple", "model_name": "simple",
                            "chunk_size": 1000, "chunk_overlap": 50
                        }
                        
                        resp = make_request("POST", "/api/books/summarize/advanced", json=payload)
                        if resp and resp.status_code == 200:
                            updated_result = resp.json()
                            updated_result['tone_settings'] = {'tone': new_tone}
                            updated_result['audio_settings'] = {
                                'enabled': True, 'engine': 'edge_tts',
                                'voice_gender': 'female', 'speed': 1.0, 'language': 'en-US'
                            }
                            
                            with st.spinner("Generating audio..."):
                                try:
                                    summary_text_new = updated_result.get('final_summary', '')
                                    text_hash = hashlib.md5(summary_text_new.encode()).hexdigest()
                                    audio_bytes = generate_cached_audio(
                                        text_hash,
                                        summary_text_new,
                                        'edge_tts',
                                        'en-US',
                                        'female',
                                        1.0
                                    )
                                    if audio_bytes:
                                        updated_result['audio_data'] = audio_bytes
                                except:
                                    pass
                            
                            st.session_state.summary_result = updated_result
                            st.session_state.show_update_options = False
                            st.success("✨ Summary regenerated!")
                            st.rerun()
                        else:
                            error_detail = ""
                            if resp:
                                try:
                                    error_detail = resp.json().get('detail', resp.text[:200])
                                except:
                                    error_detail = resp.text[:200] if resp.text else f"Status: {resp.status_code}"
                            else:
                                error_detail = "Could not connect to backend server"
                            st.error(f"❌ Failed: {error_detail}")
        else:
            # Audio section
            audio_settings = result.get('audio_settings', {})
            if audio_settings.get('enabled', False):
                st.markdown("<p style='font-weight: 700; font-size: 1rem;'>🎧 Audio Summary</p>", unsafe_allow_html=True)
                
                audio_data = result.get('audio_data')
                
                if audio_data:
                    render_audio_player(audio_data, "summary_audio.mp3")
                else:
                    with st.spinner("Generating audio..."):
                        try:
                            text_hash = hashlib.md5(adapted_summary.encode()).hexdigest()
                            audio_bytes = generate_cached_audio(
                                text_hash,
                                adapted_summary,
                                audio_settings.get('engine', 'edge_tts'),
                                audio_settings.get('language', 'en-US'),
                                audio_settings.get('voice_gender', 'female'),
                                audio_settings.get('speed', 1.0)
                            )
                            if audio_bytes:
                                result['audio_data'] = audio_bytes
                                st.session_state.summary_result = result
                                render_audio_player(audio_bytes, "summary_audio.mp3")
                            else:
                                st.warning("Could not generate audio.")
                        except Exception as e:
                            st.error(f"Audio failed: {str(e)}")
            else:
                st.markdown("""
                <div style="background: var(--bg-subtle); border-radius: 12px; padding: 1.5rem; text-align: center; border: 1px dashed var(--border-default);">
                    <p style="color: var(--text-tertiary); font-size: 0.9rem;">🔇 Audio disabled</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Actions section
            st.markdown("<p style='font-weight: 900; font-size: 1.1rem; margin-top: 1rem;'>⚡ Actions</p>", unsafe_allow_html=True)
            
            if st.button("📋 Copy", use_container_width=True, key="copy_btn", type="primary"):
                st.code(adapted_summary, language=None)
                st.success("✨ Use Ctrl+C")
            
            st.download_button("⬇️ Download", adapted_summary, file_name="summary.txt", mime="text/plain",
                              use_container_width=True, key="download_txt", type="primary")
            
            if st.button("🔄 Regenerate", use_container_width=True, type="primary", key="regen_btn"):
                st.session_state.show_update_options = True
                st.rerun()
                
            if st.button("✨ New", use_container_width=True, key="new_btn"):
                st.session_state.summary_result = None
                st.session_state.dashboard_tab = 'summarize'
                if 'audio_generated' in st.session_state:
                    del st.session_state['audio_generated']
                st.rerun()


def documents_tab():
    """Stunning Modern Documents View with Enhanced Cards"""
    
    st.markdown("""
    <div class="page-transition" style="margin-bottom: 1.5rem;">
        <div style="display: flex; align-items: center; gap: 1rem;">
            <div style="width: 48px; height: 48px; background: linear-gradient(135deg, #dbeafe, #bfdbfe);
                 border-radius: 12px; display: flex; align-items: center; justify-content: center;
                 font-size: 1.5rem;">📚</div>
            <div>
                <h2 style="font-family: 'Poppins', sans-serif; font-size: 1.75rem; font-weight: 800; 
                     color: var(--text-primary); margin: 0;">My Documents</h2>
                <p style="color: var(--text-secondary); font-size: 0.9rem; margin: 0.25rem 0 0 0;">
                    View and manage your uploaded documents
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    response = make_request("GET", "/api/books/")
    
    if response and response.status_code == 200:
        books = response.json()
        
        if books:
            # Document count badge
            st.markdown(f"""
            <div style="display: inline-flex; align-items: center; gap: 0.5rem; background: var(--brand-50);
                 padding: 0.5rem 1rem; border-radius: 50px; margin-bottom: 1rem; border: 1px solid var(--brand-200);">
                <span style="font-size: 0.85rem; color: var(--brand-700); font-weight: 600;">
                    📄 {len(books)} document{'s' if len(books) != 1 else ''} found
                </span>
            </div>
            """, unsafe_allow_html=True)
            
            for idx, book in enumerate(books):
                status = book.get('processing_status', 'pending')
                has_summary = status == "completed"
                status_badge = "badge-success" if has_summary else "badge-warning"
                status_text = "✓ Summarized" if has_summary else "⏳ Pending"
                status_color = "#16a34a" if has_summary else "#f59e0b"
                
                title = book.get('title', 'Untitled')
                
                # Animated card with stagger effect
                st.markdown(f"""
                <style>
                    .doc-card-{idx} {{
                        animation: fade-in-up 0.5s ease-out;
                        animation-delay: {idx * 0.1}s;
                        animation-fill-mode: both;
                    }}
                </style>
                """, unsafe_allow_html=True)
                
                with st.container():
                    # Enhanced card header
                    st.markdown(f"""
                    <div class="doc-card-{idx}" style="display: flex; align-items: center; gap: 1rem; margin-bottom: 0.75rem;">
                        <div style="width: 44px; height: 44px; background: linear-gradient(135deg, var(--brand-100), var(--brand-200));
                             border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.25rem;">
                            📄
                        </div>
                        <div style="flex: 1;">
                            <span style="font-family: 'Poppins', sans-serif; font-size: 1.05rem; font-weight: 700; 
                                  color: var(--text-primary);">{title}</span>
                            <div style="display: flex; align-items: center; gap: 0.75rem; margin-top: 0.25rem;">
                                <span style="font-size: 0.8rem; color: var(--text-secondary);">
                                    ✍️ {book.get('author', 'Unknown')}
                                </span>
                                <span style="font-size: 0.75rem; padding: 0.2rem 0.6rem; border-radius: 50px;
                                      background: {'#dcfce7' if has_summary else '#fef3c7'}; 
                                      color: {status_color}; font-weight: 600;">
                                    {status_text}
                                </span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns([1, 1, 2], gap="small")
                    with col1:
                        if st.button("👁️ View", key=f"view_{book['id']}", type="primary", use_container_width=True):
                            payload = {"book_id": book['id'], "model_type": "simple", "model_name": "simple",
                                       "summary_length_preset": "medium", "style": "paragraph",
                                       "chunk_size": 1000, "chunk_overlap": 50}
                            summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                            if summary_response and summary_response.status_code == 200:
                                st.session_state.summary_result = summary_response.json()
                                st.session_state.dashboard_tab = 'result'
                                st.rerun()
                    with col2:
                        if st.button("🗑️ Delete", key=f"del_{book['id']}", type="secondary", use_container_width=True):
                            del_response = make_request("DELETE", f"/api/books/{book['id']}")
                            if del_response and del_response.status_code == 204:
                                st.success("✨ Deleted successfully!")
                                st.rerun()
        else:
            # Enhanced empty state
            st.markdown("""
            <div class="empty-state">
                <div class="empty-state-icon">📭</div>
                <div class="empty-state-title">No Documents Yet</div>
                <div class="empty-state-text">
                    Upload your first document or paste some text to get started with AI-powered summarization!
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("📄 Create Your First Summary", type="primary", use_container_width=True):
                    st.session_state.dashboard_tab = 'summarize'
                    st.rerun()
    else:
        st.error("Failed to load documents. Please try again.")


def profile_tab():
    """Stunning Modern User Profile with Enhanced Design"""
    
    st.markdown("""
    <div class="page-transition" style="margin-bottom: 1.5rem;">
        <div style="display: flex; align-items: center; gap: 1rem;">
            <div style="width: 48px; height: 48px; background: linear-gradient(135deg, #e0e7ff, #c7d2fe);
                 border-radius: 12px; display: flex; align-items: center; justify-content: center;
                 font-size: 1.5rem;">👤</div>
            <div>
                <h2 style="font-family: 'Poppins', sans-serif; font-size: 1.75rem; font-weight: 800; 
                     color: var(--text-primary); margin: 0;">My Profile</h2>
                <p style="color: var(--text-secondary); font-size: 0.9rem; margin: 0.25rem 0 0 0;">
                    Manage your account settings and preferences
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    user = st.session_state.user or {}
    
    col1, col2 = st.columns([1, 2], gap="large")
    
    with col1:
        initial = (user.get('full_name') or user.get('username') or 'U')
        first_char = initial[0].upper() if initial else 'U'
        is_active = user.get("is_active", True)
        status_text = "Active" if is_active else "Inactive"
        status_color = "#16a34a" if is_active else "#f59e0b"
        
        st.markdown(f"""
        <div class="card-elevated" style="text-align: center; padding: 2rem;">
            <div style="position: relative; display: inline-block; margin-bottom: 1.25rem;">
                <div style="width: 110px; height: 110px; background: var(--brand-gradient); border-radius: 50%; 
                     display: flex; align-items: center; justify-content: center; margin: 0 auto; 
                     font-size: 2.75rem; color: white; font-weight: 900; 
                     box-shadow: 0 12px 36px rgba(34, 197, 94, 0.4);
                     animation: pulse-glow 3s ease-in-out infinite;">
                    {first_char}
                </div>
                <div style="position: absolute; bottom: 5px; right: 5px; width: 24px; height: 24px;
                     background: {status_color}; border-radius: 50%; border: 3px solid white;
                     box-shadow: 0 2px 8px rgba(0,0,0,0.1);"></div>
            </div>
            <div style="font-family: 'Poppins', sans-serif; font-size: 1.35rem; font-weight: 800; 
                 color: var(--text-primary); margin-bottom: 0.25rem;">
                {user.get('full_name', 'User')}
            </div>
            <div style="color: var(--text-secondary); font-weight: 600; font-size: 0.95rem; margin-bottom: 1rem;">
                @{user.get('username', 'user')}
            </div>
            <div style="display: flex; justify-content: center; gap: 0.5rem; flex-wrap: wrap;">
                <span class="badge badge-success" style="display: inline-flex; align-items: center; gap: 0.3rem;">
                    <span style="width: 8px; height: 8px; background: {status_color}; border-radius: 50%;"></span>
                    {status_text}
                </span>
                <span class="badge badge-info">
                    👤 {user.get('role', 'user').title()}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="card-elevated" style="margin-bottom: 1rem;">
            <div class="card-header">
                <div class="card-title">🔒 Account Information</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.container():
            col_a, col_b = st.columns(2)
            with col_a:
                st.text_input("Username", value=user.get('username', ''), disabled=True, key="prof_username")
            with col_b:
                st.text_input("Email", value=user.get('email', ''), disabled=True, key="prof_email")
            st.text_input("Role", value=user.get('role', 'user').title(), disabled=True, key="prof_role")

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div class="card-elevated">
            <div class="card-header">
                <div class="card-title">✏️ Edit Profile</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("profile_form"):
            col_c, col_d = st.columns(2)
            with col_c:
                full_name = st.text_input("Full Name", value=user.get('full_name', '') or '', placeholder="Enter your full name")
                phone = st.text_input("Phone", value=user.get('phone', '') or '', placeholder="+1-555-123-4567")
            with col_d:
                city = st.text_input("City", value=user.get('city', '') or '', placeholder="Your city")
                pincode = st.text_input("Pincode", value=user.get('pincode', '') or '', placeholder="Postal code")

            st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
            
            save = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")

            if save:
                payload = {"full_name": full_name, "city": city, "phone": phone, "pincode": pincode}
                user_id = user.get('id')
                if not user_id:
                    st.error("Unable to determine user id. Please re-login.")
                else:
                    resp = make_request("PUT", f"/api/users/{user_id}/profile", json=payload)
                    if resp and resp.status_code == 200:
                        st.success("✨ Profile updated successfully!")
                        st.session_state.user = resp.json()
                        st.rerun()
                    elif resp:
                        err = resp.json().get('detail', 'Failed to update profile')
                        st.error(f"❌ {err}")
