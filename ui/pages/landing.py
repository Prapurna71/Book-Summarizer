"""
Landing Page for Book Summarizer
Contains the main marketing/welcome page for unauthenticated users.
"""
import streamlit as st

from ..components import render_header


def landing_page():
    """Stunning Modern Landing Page - Premium Design"""
    
    # Inject landing page specific styles - Emerald Green Theme (SIMPLIFIED)
    st.markdown("""
    <style>
        /* Import Premium Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Poppins:wght@400;500;600;700;800;900&display=swap');
        
        /* Hide Streamlit defaults */
        #MainMenu, footer, .stDeployButton, [data-testid="stToolbar"],
        header[data-testid="stHeader"], [data-testid="stDecoration"] {
            display: none !important;
        }
        
        /* Full width layout */
        .stApp .main .block-container { 
            padding: 0 !important; 
            max-width: 100% !important;
        }
        
        /* Subtle gradient background - less green */
        .stApp {
            background: linear-gradient(180deg, #ffffff 0%, #f8fffe 25%, #f5fef9 50%, #f0fdf8 75%, #ffffff 100%) !important;
        }
        
        .stButton > button {
            display: inline-flex !important;
            visibility: visible !important;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%) !important;
            color: white !important;
            font-family: 'Poppins', sans-serif !important;
            font-weight: 700 !important;
            font-size: 1.15rem !important;
            padding: 1rem 3rem !important;
            border-radius: 50px !important;
            border: none !important;
            box-shadow: 0 10px 30px rgba(34, 197, 94, 0.4) !important;
            cursor: pointer !important;
            transition: all 0.3s ease !important;
            z-index: 100 !important;
            position: relative !important;
        }
        
        .stButton > button:hover {
            transform: translateY(-3px) scale(1.03) !important;
            box-shadow: 0 15px 40px rgba(34, 197, 94, 0.5) !important;
        }
        
        /* Force feature cards visibility */
        .feature-premium, .feature-premium h3, .feature-premium p,
        .feature-emoji, .step-premium, .step-num, .step-title, .step-desc,
        .testimonial-premium, .testimonial-author, .author-avatar, .author-name, .author-role {
            display: block !important;
            visibility: visible !important;
            opacity: 1 !important;
        }
        
        /* Make columns visible */
        [data-testid="column"], .stColumn {
            display: flex !important;
            visibility: visible !important;
        }
        
        /* Premium Animations */
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-15px); }
        }
        
        @keyframes pulse-glow {
            0%, 100% { box-shadow: 0 0 20px rgba(34, 197, 94, 0.3); }
            50% { box-shadow: 0 0 50px rgba(34, 197, 94, 0.6); }
        }
        
        @keyframes gradient-shift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        @keyframes shimmer {
            0% { background-position: -200% 0; }
            100% { background-position: 200% 0; }
        }
        
        @keyframes fade-in-up {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes scale-in {
            from { opacity: 0; transform: scale(0.9); }
            to { opacity: 1; transform: scale(1); }
        }
        
        @keyframes bounce-soft {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-8px); }
        }
        
        @keyframes rotate-slow {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        
        /* Enhanced landing page styles - Emerald Green */
        .landing-nav-premium {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 3rem;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(240, 253, 244, 0.9) 100%);
            backdrop-filter: blur(20px);
            border: none;
            position: sticky;
            top: 0;
            z-index: 100;
        }
        
        .nav-brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            animation: fade-in-up 0.6s ease-out;
        }
        
        .nav-brand-icon {
            width: 48px;
            height: 48px;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
            background-size: 200% 200%;
            animation: gradient-shift 3s ease infinite, pulse-glow 2s ease-in-out infinite;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.6rem;
            box-shadow: 0 8px 24px rgba(34, 197, 94, 0.4);
        }
        
        .nav-brand-text {
            font-family: 'Poppins', sans-serif;
            font-size: 1.5rem;
            font-weight: 800;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradient-shift 4s ease infinite;
        }
        
        .hero-premium {
            background: linear-gradient(180deg, #f0fdf4 0%, #ecfdf5 25%, #d1fae5 50%, #a7f3d0 75%, #bbf7d0 100%);
            padding: 3rem 1.5rem 2rem;
            text-align: center !important;
            position: relative;
            overflow: hidden;
        }
        
        .hero-premium * {
            text-align: center !important;
        }
        
        .hero-premium::before {
            content: '';
            position: absolute;
            top: -50%;
            left: 50%;
            transform: translateX(-50%);
            width: 1000px;
            height: 1000px;
            background: radial-gradient(circle, rgba(34, 197, 94, 0.2) 0%, rgba(20, 184, 166, 0.1) 30%, transparent 60%);
            animation: float 8s ease-in-out infinite;
            pointer-events: none;
        }
        
        .hero-premium::after {
            content: '';
            position: absolute;
            bottom: -30%;
            right: -10%;
            width: 600px;
            height: 600px;
            background: radial-gradient(circle, rgba(132, 204, 22, 0.15) 0%, transparent 50%);
            animation: float 6s ease-in-out infinite reverse;
            pointer-events: none;
        }
        
        .hero-title-premium {
            font-family: 'Poppins', sans-serif;
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 900;
            color: #052e16;
            line-height: 1.1;
            margin-bottom: 1rem;
            letter-spacing: -1px;
            position: relative;
            z-index: 1;
            animation: fade-in-up 0.8s ease-out;
        }
        
        .hero-gradient {
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 40%, #15803d 70%, #14532d 100%);
            background-size: 300% 300%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradient-shift 4s ease infinite;
        }
        
        .hero-desc {
            font-family: 'Inter', sans-serif !important;
            font-size: 1.1rem !important;
            color: #166534 !important;
            max-width: 600px !important;
            margin: 0 auto 1.5rem auto !important;
            line-height: 1.8 !important;
            position: relative;
            z-index: 1;
            animation: fade-in-up 1s ease-out;
            text-align: center !important;
            display: block !important;
            width: 100% !important;
            padding: 0 1.5rem !important;
            box-sizing: border-box !important;
        }
        
        /* Force center alignment on all Streamlit markdown in hero */
        .hero-premium p,
        .hero-premium .stMarkdown,
        .hero-premium .stMarkdown p {
            text-align: center !important;
            margin-left: auto !important;
            margin-right: auto !important;
        }
        
        .stats-premium {
            background: transparent;
            padding: 1rem 0.75rem;
        }
        
        .stats-grid-premium {
            display: flex;
            justify-content: center;
            gap: 0.25rem;
            flex-wrap: wrap;
            max-width: 700px;
            margin: 0 auto;
        }
        
        .stat-item-premium {
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(10px);
            border-radius: 16px;
            padding: 0.9rem 1.1rem;
            text-align: center;
            min-width: 120px;
            max-width: 160px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            animation: scale-in 0.55s ease-out;
        }
        
        .stat-item-premium:hover {
            transform: translateY(-8px) scale(1.02);
            background: rgba(255, 255, 255, 0.85);
            box-shadow: 0 20px 50px rgba(34, 197, 94, 0.2);
        }
        
        .stat-emoji {
            font-size: 1.6rem;
            margin-bottom: 0.35rem;
            animation: bounce-soft 2s ease infinite;
        }
        
        .stat-number {
            font-family: 'Poppins', sans-serif;
            font-size: 1.75rem;
            font-weight: 900;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
            background-size: 200% 200%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradient-shift 3s ease infinite;
        }
        
        .stat-text {
            font-family: 'Inter', sans-serif;
            color: #166534;
            font-size: 0.75rem;
            font-weight: 600;
            margin-top: 0.2rem;
        }
        
        /* Responsive tightening for small screens */
        @media (max-width: 600px) {
            .stats-grid-premium { gap: 0.35rem !important; max-width: 420px; }
            .stat-item-premium { padding: 0.6rem 0.75rem !important; min-width: 90px; max-width: 120px; }
            .stat-number { font-size: 1.25rem !important; }
        }
        
        .features-premium {
            background: transparent;
            padding: 0.5rem 0.25rem 0.5rem;
        }
        
        .section-heading {
            text-align: center;
            margin-bottom: 0.5rem;
            animation: fade-in-up 0.45s ease-out;
        }
        
        .section-heading h2 {
            font-family: 'Poppins', sans-serif;
            font-size: 1.4rem;
            font-weight: 800;
            color: #052e16;
            margin-bottom: 0.15rem;
        }
        
        .section-heading p {
            font-family: 'Inter', sans-serif;
            color: #15803d;
            font-size: 0.95rem;
        }
        
        .feature-premium {
            background: rgba(255, 255, 255, 0.78);
            backdrop-filter: blur(10px);
            border-radius: 14px;
            padding: 1.5rem 1.25rem;
            text-align: center;
            height: 100%;
            max-width: 400px;
            margin: 0 auto;
            transition: all 0.28s cubic-bezier(0.3, 0, 0.2, 1);
        }
        
        .feature-premium:hover {
            transform: translateY(-5px);
            background: rgba(255, 255, 255, 0.9);
            box-shadow: 0 12px 30px rgba(34, 197, 94, 0.15);
        }
        
        .feature-emoji {
            font-size: 3rem;
            margin-bottom: 0.6rem;
            animation: bounce-soft 3s ease infinite;
        }
        
        .feature-premium h3 {
            font-family: 'Poppins', sans-serif;
            font-size: 1.2rem;
            font-weight: 700;
            color: #052e16;
            margin-bottom: 0.4rem;
        }
        
        .feature-premium p {
            font-family: 'Inter', sans-serif;
            color: #166534;
            font-size: 1rem;
            line-height: 1.45;
        }
        
        .steps-premium {
            background: transparent;
            padding: 0.5rem 1rem 0.5rem;
        }
        
        .step-premium {
            background: rgba(255, 255, 255, 0.78);
            backdrop-filter: blur(10px);
            border-radius: 14px;
            text-align: center;
            padding: 1.15rem;
            max-width: 240px;
            margin: 0.12rem auto;
            animation: fade-in-up 0.6s ease-out;
            transition: all 0.3s ease;
            box-shadow: 0 4px 20px rgba(34, 197, 94, 0.1);
        }
        
        .step-premium:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 25px rgba(34, 197, 94, 0.2);
        }
        
        .step-num {
            width: 52px;
            height: 52px;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
            background-size: 200% 200%;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 0.5rem;
            font-family: 'Poppins', sans-serif;
            font-size: 1.1rem;
            color: white;
            font-weight: 800;
            box-shadow: 0 8px 20px rgba(34, 197, 94, 0.35);
            animation: gradient-shift 3s ease infinite;
            transition: all 0.3s ease;
        }
        
        .step-num:hover {
            transform: scale(1.1);
        }
        
        .step-premium h4 {
            font-family: 'Poppins', sans-serif;
            font-size: 0.9rem;
            font-weight: 700;
            color: #052e16;
            margin-bottom: 0.25rem;
        }
        
        .step-premium p {
            font-family: 'Inter', sans-serif;
            color: #166534;
            font-size: 0.75rem;
        }
        
        .testimonials-premium {
            background: transparent;
            padding: 1rem 1rem 1.25rem;
        }
        
        .testimonial-premium {
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(10px);
            border-radius: 14px;
            padding: 1.4rem 1.1rem;
            height: 100%;
            max-width: 380px;
            margin: 0.28rem auto;
            transition: all 0.32s cubic-bezier(0.2,0.8,0.2,1);
            box-shadow: 0 8px 28px rgba(34, 197, 94, 0.12);
        }
        
        .testimonial-premium:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 24px rgba(34, 197, 94, 0.18);
        }
        
        .testimonial-premium p {
            font-family: 'Inter', sans-serif;
            color: #166534;
            font-size: 1rem;
            line-height: 1.6;
            font-style: italic;
            margin-bottom: 0.8rem;
        }
        
        .testimonial-author {
            display: flex !important;
            flex-direction: row !important;
            align-items: center !important;
            gap: 0.6rem !important;
            margin-top: 0.6rem;
        }
        
        .author-avatar {
            width: 42px !important;
            height: 42px !important;
            min-width: 42px !important;
            background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
            border-radius: 50% !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            color: white !important;
            font-size: 1rem !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 14px rgba(34, 197, 94, 0.18);
            flex-shrink: 0 !important;
        }
        
        .author-name {
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            font-size: 0.75rem;
            color: #052e16;
        }
        
        .author-role {
            font-family: 'Inter', sans-serif;
            color: #15803d;
            font-size: 0.65rem;
        }
        
        /* Use Cases Section */
        .usecases-premium {
            background: transparent;
            padding: 0.5rem 1rem;
        }
        
        /* Reduce gap between columns in sections */
        .usecases-premium + div [data-testid="stHorizontalBlock"],
        .steps-premium + div [data-testid="stHorizontalBlock"],
        .features-premium + div [data-testid="stHorizontalBlock"] {
            gap: 0.25rem !important;
        }
        
        [data-testid="stHorizontalBlock"] {
            gap: 0.5rem !important;
        }
        
        .usecase-card {
            background: rgba(255, 255, 255, 0.78);
            backdrop-filter: blur(10px);
            border-radius: 14px;
            padding: 1rem;
            text-align: center;
            max-width: 200px;
            margin: 0.18rem auto;
            transition: all 0.28s ease;
            border: 1px solid rgba(34, 197, 94, 0.12);
        }
        
        .usecase-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(34, 197, 94, 0.15);
        }
        
        .usecase-icon {
            font-size: 2.2rem;
            margin-bottom: 0.45rem;
        }
        
        .usecase-card h4 {
            font-family: 'Poppins', sans-serif;
            font-size: 0.9rem;
            font-weight: 700;
            color: #052e16;
            margin-bottom: 0.25rem;
        }
        
        .usecase-card p {
            font-family: 'Inter', sans-serif;
            color: #166534;
            font-size: 0.7rem;
            line-height: 1.4;
        }
        
        /* Technology Section */
        .tech-premium {
            background: linear-gradient(135deg, rgba(34, 197, 94, 0.08) 0%, rgba(20, 184, 166, 0.05) 100%);
            padding: 2rem 2rem;
            border-radius: 20px;
            margin: 1rem 2rem;
        }
        
        .tech-grid {
            display: flex;
            justify-content: center;
            gap: 1.5rem;
            flex-wrap: wrap;
            max-width: 800px;
            margin: 1rem auto 0;
        }
        
        .tech-item {
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 12px;
            padding: 0.75rem 1.25rem;
            text-align: center;
            min-width: 100px;
            transition: all 0.3s ease;
            border: 1px solid rgba(34, 197, 94, 0.2);
        }
        
        .tech-item:hover {
            transform: scale(1.05);
            box-shadow: 0 6px 20px rgba(34, 197, 94, 0.15);
        }
        
        .tech-icon {
            font-size: 1.5rem;
            margin-bottom: 0.25rem;
        }
        
        .tech-name {
            font-family: 'Poppins', sans-serif;
            font-size: 0.75rem;
            font-weight: 600;
            color: #052e16;
        }
        
        .footer-premium {
            background: linear-gradient(135deg, #052e16 0%, #14532d 50%, #166534 100%);
            color: white;
            padding: 4rem 2rem;
            text-align: center;
        }
        
        .footer-brand {
            font-family: 'Poppins', sans-serif;
            font-size: 1.75rem;
            font-weight: 800;
            margin-bottom: 1rem;
            background: linear-gradient(135deg, #4ade80 0%, #86efac 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .footer-text {
            color: #86efac;
            font-size: 0.95rem;
            margin-bottom: 1.25rem;
        }
        
        .footer-links {
            display: flex;
            justify-content: center;
            gap: 1.5rem;
            color: #4ade80;
            font-size: 0.9rem;
        }
        
        .footer-links span {
            transition: all 0.3s ease;
        }
        
        .footer-links span:hover {
            color: #bbf7d0;
            cursor: pointer;
            text-shadow: 0 0 10px rgba(134, 239, 172, 0.5);
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Add nav button styling
    st.markdown("""
    <style>
        /* Position nav buttons at top right */
        .nav-buttons-container {
            position: absolute;
            top: 1rem;
            right: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Premium Navigation Header with inline Login button
    nav_col1, nav_col2 = st.columns([5, 1])
    with nav_col1:
        st.markdown("""
        <nav class="landing-nav-premium" style="padding: 0.5rem 0;">
            <div class="nav-brand">
                <div class="nav-brand-icon">📚</div>
                <span class="nav-brand-text">Book Summarizer</span>
            </div>
        </nav>
        """, unsafe_allow_html=True)
    with nav_col2:
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        if st.button("🔑 Login", key="nav_login", use_container_width=True, type="primary"):
            st.session_state.page = 'login'
            st.rerun()
    
    # Hero Section
    st.markdown("""
    <section class="hero-premium" style="text-align: center;">
        <h1 class="hero-title-premium" style="text-align: center;">
            Transform Books into<br>
            <span class="hero-gradient">Brilliant Summaries</span>
        </h1>
        <p class="hero-desc" style="text-align: center; margin-left: auto; margin-right: auto;">
            Harness the power of AI to distill complex books into clear, concise summaries. 
            Save hours of reading while retaining all the key insights.
        </p>
    </section>
    """, unsafe_allow_html=True)
    
    # CTA Button
    col1, col2, col3 = st.columns([3, 2, 3])
    with col2:
        if st.button("🚀 Get Started Free", use_container_width=True, type="primary", key="hero_cta"):
            st.session_state.page = 'login'
            st.rerun()
    
    # Stats Section
    st.markdown("""
    <section class="stats-premium">
        <div class="stats-grid-premium">
            <div class="stat-item-premium">
                <div class="stat-emoji">📖</div>
                <div class="stat-number">10K+</div>
                <div class="stat-text">Books Summarized</div>
            </div>
            <div class="stat-item-premium">
                <div class="stat-emoji">👥</div>
                <div class="stat-number">50K+</div>
                <div class="stat-text">Happy Users</div>
            </div>
            <div class="stat-item-premium">
                <div class="stat-emoji">⭐</div>
                <div class="stat-number">99%</div>
                <div class="stat-text">Satisfaction Rate</div>
            </div>
            <!-- Removed Avg. Summary Time and Countries Served per request -->
        </div>
    </section>
    """, unsafe_allow_html=True)
    
    # Features Section
    st.markdown("""
    <section class="features-premium">
        <div class="section-heading">
            <h2>Why Choose Book Summarizer?</h2>
            <p>Cutting-edge AI technology meets elegant design</p>
        </div>
    </section>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="small")
    
    with col1:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">🎯</div>
            <h3>Precise Summaries</h3>
            <p>Our AI captures the essential points while maintaining context and meaning.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">⚡</div>
            <h3>Lightning Fast</h3>
            <p>Get comprehensive summaries in seconds, not hours. Save time for what matters.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">🎨</div>
            <h3>Multiple Tones</h3>
            <p>Academic, casual, or professional - adapt summaries to your preferred style.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Second row of features (tightened)
    st.markdown("<div style='height: 0.15rem;'></div>", unsafe_allow_html=True)
    col4, col5, col6 = st.columns(3, gap="small")
    
    with col4:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">🔊</div>
            <h3>Audio Playback</h3>
            <p>Listen to your summaries on the go with natural text-to-speech.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">📊</div>
            <h3>Multi-Level Detail</h3>
            <p>Choose from brief, standard, or comprehensive summary depths.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown("""
        <div class="feature-premium">
            <div class="feature-emoji">📥</div>
            <h3>Export Options</h3>
            <p>Download summaries as PDF, Word, or plain text files.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Use Cases Section
    st.markdown("""
    <section class="usecases-premium">
        <div class="section-heading">
            <h2>Perfect For Everyone</h2>
            <p>From students to professionals, we've got you covered</p>
        </div>
    </section>
    """, unsafe_allow_html=True)
    
    uc1, uc2, uc3, uc4, uc5 = st.columns(5, gap="small")
    
    with uc1:
        st.markdown("""
        <div class="usecase-card">
            <div class="usecase-icon">🎓</div>
            <h4>Students</h4>
            <p>Ace exams with quick chapter reviews</p>
        </div>
        """, unsafe_allow_html=True)
    
    with uc2:
        st.markdown("""
        <div class="usecase-card">
            <div class="usecase-icon">👨‍🔬</div>
            <h4>Researchers</h4>
            <p>Extract insights from papers fast</p>
        </div>
        """, unsafe_allow_html=True)
    
    with uc3:
        st.markdown("""
        <div class="usecase-card">
            <div class="usecase-icon">💼</div>
            <h4>Professionals</h4>
            <p>Stay updated with industry books</p>
        </div>
        """, unsafe_allow_html=True)
    
    with uc4:
        st.markdown("""
        <div class="usecase-card">
            <div class="usecase-icon">📚</div>
            <h4>Book Clubs</h4>
            <p>Prepare discussion points easily</p>
        </div>
        """, unsafe_allow_html=True)
    
    with uc5:
        st.markdown("""
        <div class="usecase-card">
            <div class="usecase-icon">✍️</div>
            <h4>Writers</h4>
            <p>Research & reference faster</p>
        </div>
        """, unsafe_allow_html=True)
    
    # How it Works
    st.markdown("""
    <section class="steps-premium">
        <div class="section-heading">
            <h2>How It Works</h2>
        </div>
    </section>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="small")
    
    with col1:
        st.markdown("""
        <div class="step-premium">
            <div class="step-num">1</div>
            <h4>Upload Your Book</h4>
            <p>Drop your PDF or TXT file, or paste text directly</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="step-premium">
            <div class="step-num">2</div>
            <h4>AI Processes</h4>
            <p>Our AI analyzes and extracts key insights</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="step-premium">
            <div class="step-num">3</div>
            <h4>Get Your Summary</h4>
            <p>Download, copy, or listen to your summary</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Testimonials
    st.markdown("""
    <section class="testimonials-premium">
        <div class="section-heading">
            <h2>What Our Users Say</h2>
        </div>
    </section>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="small")
    
    with col1:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"This tool has transformed how I consume books. I review key concepts in minutes!"</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">S</div>
                <div style="display: block;">
                    <div class="author-name">Sarah Chen</div>
                    <div class="author-role">Graduate Student</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"The audio feature is a game-changer. I listen to summaries during my commute."</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="background: linear-gradient(135deg, #14b8a6, #0d9488); width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">M</div>
                <div style="display: block;">
                    <div class="author-name">Michael Torres</div>
                    <div class="author-role">Business Executive</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"Perfect for research. I can quickly extract key insights from academic papers."</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="background: linear-gradient(135deg, #f59e0b, #d97706); width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">A</div>
                <div style="display: block;">
                    <div class="author-name">Aisha Patel</div>
                    <div class="author-role">PhD Researcher</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='height: 0.25rem;'></div>", unsafe_allow_html=True)
    
    col4, col5, col6 = st.columns(3, gap="small")
    
    with col4:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"Saves me hours every week. The multi-level summaries are incredibly detailed."</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="background: linear-gradient(135deg, #8b5cf6, #7c3aed); width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">J</div>
                <div style="display: block;">
                    <div class="author-name">James Wilson</div>
                    <div class="author-role">Book Club Leader</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"As a teacher, I use this to create study guides for my students. Absolute time-saver!"</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="background: linear-gradient(135deg, #ec4899, #db2777); width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">E</div>
                <div style="display: block;">
                    <div class="author-name">Emily Roberts</div>
                    <div class="author-role">High School Teacher</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col6:
        st.markdown("""
        <div class="testimonial-premium">
            <p>"The tone customization is brilliant. I can get professional or casual summaries as needed."</p>
            <div class="testimonial-author" style="display: flex !important; flex-direction: row !important; align-items: center !important; gap: 8px !important;">
                <div class="author-avatar" style="background: linear-gradient(135deg, #06b6d4, #0891b2); width: 28px !important; height: 28px !important; min-width: 28px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important;">D</div>
                <div style="display: block;">
                    <div class="author-name">David Kim</div>
                    <div class="author-role">Content Writer</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("""
    <footer class="footer-premium">
        <div class="footer-brand">📚 Book Summarizer</div>
        <p class="footer-text">Transform your reading experience with AI-powered insights</p>
        <p style="color: #86efac; font-size: 0.8rem; margin-bottom: 1rem;">© 2026 Book Summarizer. All rights reserved.</p>
        <div class="footer-links">
            <span>About</span>
            <span>•</span>
            <span>Features</span>
            <span>•</span>
            <span>Privacy</span>
            <span>•</span>
            <span>Terms</span>
            <span>•</span>
            <span>Support</span>
        </div>
    </footer>
    """, unsafe_allow_html=True)
