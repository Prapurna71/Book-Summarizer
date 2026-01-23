import streamlit as st
import requests
import os
import time
import base64
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# API Configuration
API_URL = "http://127.0.0.1:8000"

# Page configuration
st.set_page_config(
    page_title="AI Summarizer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============ CUSTOM CSS FOR NEW DESIGN ============
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: #F8FAFC;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Remove default padding */
    .block-container {
        padding: 0 !important;
        max-width: 100% !important;
    }

    /* ===== SIDEBAR ===== */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    
    [data-testid="stSidebarNav"] {
        padding-top: 1rem;
    }
    
    .sidebar-logo {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1E40AF;
        padding: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 2rem;
        border-bottom: 2px solid #F1F5F9;
    }
    
    /* ===== HEADER STYLES ===== */
    .main-header {
        background: white;
        padding: 1rem 3rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        position: sticky;
        top: 0;
        z-index: 1000;
    }
    
    .logo {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 1.5rem;
        font-weight: 700;
        color: #1E40AF;
    }
    
    .logo-icon {
        font-size: 1.8rem;
    }
    
    .nav-links {
        display: flex;
        gap: 2rem;
        align-items: center;
    }
    
    .nav-link {
        color: #64748B;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.95rem;
        transition: color 0.15s, background 0.15s;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0.4rem 0.9rem;
        border-radius: 8px;
        min-height: 40px;
    }
    
    .nav-link:hover {
        color: #1E40AF;
        background: #EFF6FF;
    }
    
    .nav-buttons {
        display: flex;
        gap: 1rem;
        align-items: center;
    }
    
    /* ===== BUTTON STYLES ===== */
    .btn-primary {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: none;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s;
        text-decoration: none;
        display: inline-block;
    }
    
    .btn-primary:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4);
    }
    
    .btn-secondary {
        background: white;
        color: #1E40AF;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: 2px solid #1E40AF;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s;
        text-decoration: none;
        display: inline-block;
    }
    
    .btn-secondary:hover {
        background: #EFF6FF;
    }
    
    /* ===== HERO SECTION ===== */
    .landing-hero {
        background: linear-gradient(180deg,#f8fafc 0%, #eef2ff 55%);
        padding: 6rem 2rem;
        display: flex;
        justify-content: center;
        align-items: center;
        flex-direction: column;
    }

    .hero-card {
        background: linear-gradient(180deg, rgba(255,255,255,0.9), rgba(255,255,255,0.95));
        border-radius: 20px;
        padding: 2.5rem;
        max-width: 1100px;
        width: 100%;
        display: flex;
        gap: 2rem;
        align-items: center;
        box-shadow: 0 10px 30px rgba(2,6,23,0.08);
    }

    .hero-content {
        max-width: 640px;
    }

    .hero-title {
        font-size: 3.6rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.05;
        margin-bottom: 0.6rem;
    }

    .hero-subtitle {
        font-size: 1.125rem;
        color: #475569;
        margin-bottom: 1.4rem;
        line-height: 1.7;
    }

    .feature-list { list-style: none; padding: 0; margin-bottom: 1rem; }

    .feature-card {
        background: white;
        border-radius: 14px;
        padding: 1.1rem;
        box-shadow: 0 6px 18px rgba(15,23,42,0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .feature-card:hover { transform: translateY(-6px); box-shadow: 0 14px 30px rgba(15,23,42,0.12); }

    .feature-icon-decor {
        background: linear-gradient(135deg,#60a5fa 0%,#7c3aed 100%);
        color: white;
        border-radius: 12px;
        padding: 0.6rem;
        font-size: 1.25rem;
        display:inline-flex;
        align-items:center;
        justify-content:center;
        margin-right:0.75rem;
    }

    .cta-large .stButton > button {
        padding: 0.95rem 2rem;
        font-size: 1.05rem;
        border-radius: 12px;
        box-shadow: 0 8px 24px rgba(37,99,235,0.18);
    }
    
    /* ===== CARD STYLES ===== */
    .card {
        background: white;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
        padding: 2rem;
        margin: 1rem 0;
    }
    
    .card-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1E293B;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    
    /* ===== TAB STYLES ===== */
    .tab-container {
        display: flex;
        gap: 0;
        margin-bottom: 1.5rem;
        background: #F1F5F9;
        border-radius: 12px;
        padding: 0.25rem;
    }
    
    .tab-btn {
        flex: 1;
        padding: 1rem 1.5rem;
        border: none;
        background: transparent;
        border-radius: 10px;
        font-weight: 500;
        color: #64748B;
        cursor: pointer;
        transition: all 0.2s;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
    }
    
    .tab-btn.active {
        background: white;
        color: #1E293B;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    /* ===== UPLOAD AREA ===== */
    .upload-area {
        border: 2px dashed #CBD5E1;
        border-radius: 12px;
        padding: 3rem 2rem;
        text-align: center;
        background: #F8FAFC;
        transition: all 0.2s;
        cursor: pointer;
    }
    
    .upload-area:hover {
        border-color: #2563EB;
        background: #EFF6FF;
    }
    
    .upload-icon {
        font-size: 3rem;
        color: #94A3B8;
        margin-bottom: 1rem;
    }
    
    .upload-text {
        color: #64748B;
        font-size: 1rem;
        margin-bottom: 1rem;
    }
    
    /* ===== TEXT AREA ===== */
    .text-input-area {
        width: 100%;
        min-height: 200px;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem;
        font-size: 1rem;
        resize: vertical;
        transition: border-color 0.2s;
    }
    
    .text-input-area:focus {
        outline: none;
        border-color: #2563EB;
    }
    
    /* ===== SUMMARY RESULT ===== */
    .result-card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
    }
    
    .result-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    
    .success-badge {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        background: #DCFCE7;
        color: #166534;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 500;
    }
    
    .summary-box {
        background: #F8FAFC;
        border-radius: 12px;
        padding: 1.5rem;
        color: #334155;
        line-height: 1.8;
        font-size: 1rem;
        margin-bottom: 1.5rem;
        white-space: pre-wrap; /* This ensures newlines are respected */
        font-family: inherit;
    }
    
    .action-buttons {
        display: flex;
        gap: 1rem;
        justify-content: center;
    }
    
    .btn-copy {
        background: #2563EB;
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: none;
        font-weight: 500;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .btn-download {
        background: #10B981;
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: none;
        font-weight: 500;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* ===== SLIDER ===== */
    .length-slider-container {
        margin-top: 2rem;
        padding: 1.5rem;
        background: #F8FAFC;
        border-radius: 12px;
    }
    
    .slider-label {
        text-align: center;
        color: #64748B;
        font-weight: 500;
        margin-bottom: 1rem;
    }
    
    .slider-labels {
        display: flex;
        justify-content: space-between;
        color: #94A3B8;
        font-size: 0.875rem;
    }
    
    /* ===== ADMIN DASHBOARD ===== */
    .dashboard-header {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 1.75rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 2rem;
    }
    
    .stat-cards {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1.5rem;
        margin-bottom: 2rem;
    }
    
    .stat-card {
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
    }
    
    .stat-card.blue { background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%); }
    .stat-card.purple { background: linear-gradient(135deg, #7C3AED 0%, #6D28D9 100%); }
    .stat-card.green { background: linear-gradient(135deg, #10B981 0%, #059669 100%); }
    .stat-card.orange { background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%); }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    
    .stat-label {
        font-size: 0.875rem;
        opacity: 0.9;
    }
    
    /* ===== TABLE STYLES ===== */
    .data-table {
        width: 100%;
        border-collapse: collapse;
        background: white;
        border-radius: 12px;
        overflow: hidden;
    }
    
    .data-table th {
        background: #F8FAFC;
        padding: 1rem;
        text-align: left;
        font-weight: 600;
        color: #475569;
        font-size: 0.875rem;
    }
    
    .data-table td {
        padding: 1rem;
        border-top: 1px solid #E2E8F0;
        color: #334155;
    }
    
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    
    .status-active {
        background: #DCFCE7;
        color: #166534;
    }
    
    .status-inactive {
        background: #FEF3C7;
        color: #92400E;
    }
    
    .action-link {
        color: #2563EB;
        text-decoration: none;
        font-size: 0.875rem;
        margin-right: 0.75rem;
    }
    
    .action-link.delete {
        color: #DC2626;
    }
    
    /* ===== PROFILE DROPDOWN ===== */
    .profile-menu {
        position: relative;
        display: inline-block;
    }
    
    .profile-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 600;
        cursor: pointer;
    }
    
    .dropdown-menu {
        position: absolute;
        right: 0;
        top: 100%;
        background: white;
        border-radius: 12px;
        box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
        padding: 0.5rem 0;
        min-width: 180px;
        z-index: 1000;
    }
    
    .dropdown-item {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.75rem 1rem;
        color: #475569;
        text-decoration: none;
        transition: background 0.2s;
    }
    
    .dropdown-item:hover {
        background: #F1F5F9;
    }
    
    /* ===== FORM STYLES ===== */
    .form-group {
        margin-bottom: 1.5rem;
    }
    
    .form-label {
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 500;
        color: #374151;
    }
    
    .form-input {
        width: 100%;
        padding: 0.75rem 1rem;
        border: 1px solid #D1D5DB;
        border-radius: 8px;
        font-size: 1rem;
        transition: border-color 0.2s, box-shadow 0.2s;
    }
    
    .form-input:focus {
        outline: none;
        border-color: #2563EB;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
    }
    
    /* ===== RESPONSIVE STREAMLIT OVERRIDES ===== */
    .stButton > button {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.15s;
        min-height: 40px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4);
    }
    
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #D1D5DB;
        padding: 0.75rem 1rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #2563EB;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
    }
    
    .stTextArea > div > div > textarea {
        border-radius: 12px;
        border: 1px solid #D1D5DB;
        padding: 1rem;
    }
    
    .stSelectbox > div > div {
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: #F1F5F9;
        border-radius: 12px;
        padding: 0.25rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: white;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    /* Hide sidebar completely on landing */
    [data-testid="stSidebar"] {
        display: none;
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
    }
    
    /* Metrics styling */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1E293B;
    }
    
    [data-testid="stMetricLabel"] {
        color: #64748B;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 2px dashed #CBD5E1;
        border-radius: 12px;
        padding: 2rem;
        background: #F8FAFC;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #2563EB;
        background: #EFF6FF;
    }
</style>
""", unsafe_allow_html=True)

# ============ SESSION STATE INITIALIZATION ============
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'landing'
if 'summary_result' not in st.session_state:
    st.session_state.summary_result = None

# ============ API HELPER FUNCTIONS ============
def make_request(method: str, endpoint: str, **kwargs):
    """Make authenticated API request"""
    headers = kwargs.pop('headers', {})
    if st.session_state.token:
        headers['Authorization'] = f"Bearer {st.session_state.token}"
    
    if 'timeout' not in kwargs:
        kwargs['timeout'] = 300
    
    url = f"{API_URL}{endpoint}"
    try:
        response = requests.request(method, url, headers=headers, **kwargs)
        return response
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to server. Please ensure the backend is running.")
        return None
    except requests.exceptions.Timeout:
        st.error("❌ Request timed out. Try with a smaller text.")
        return None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None

def logout():
    """Clear session and logout"""
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.page = 'landing'
    st.rerun()

# ============ HEADER COMPONENT ============
def render_header(logged_in=False, show_links=False):
    """Render the main header. Set `show_links=True` to display landing page links."""
    links_html = ''
    if show_links:
        links_html = (
            '<a href="#" class="nav-link">Home</a>'
            '<a href="#" class="nav-link">Features</a>'
            '<a href="#" class="nav-link">Pricing</a>'
        )

    welcome_html = ''
    if logged_in and st.session_state.user:
        user_name = st.session_state.user.get("full_name") or st.session_state.user.get("username") or "User"
        welcome_html = f'<span class="nav-link" style="background:transparent; color:#64748B;">Welcome, {user_name}</span>'

    header_html = (
        '<div class="main-header">'
            '<div class="logo">'
                '<span class="logo-icon">📄</span>'
                '<span>AI Summarizer</span>'
            '</div>'
            f'<div class="nav-links">{links_html}{welcome_html}</div>'
        '</div>'
    )

    st.markdown(header_html, unsafe_allow_html=True)

# ============ LANDING PAGE ============
def landing_page():
    """Modern landing page with Feature Hero Section"""
    # Custom CSS for Landing Page
    st.markdown("""
    <style>
        .landing-container {
            padding: 4rem 2rem;
            max-width: 1200px;
            margin: 0 auto;
        }
        .hero-title {
            font-size: 3.5rem;
            font-weight: 800;
            color: #1E293B;
            margin-bottom: 0.5rem;
            text-align: center;
        }
        .hero-subtitle {
            font-size: 1.5rem;
            color: #475569;
            text-align: center;
            margin-bottom: 4rem;
        }
        .feature-item {
            display: flex;
            align-items: flex-start;
            gap: 1rem;
            margin-bottom: 2rem;
        }
        .feature-icon {
            color: #2563EB;
            font-size: 1.5rem;
            margin-top: -0.2rem;
        }
        .feature-title {
            font-size: 1.25rem;
            font-weight: 600;
            color: #1E293B;
            margin-bottom: 0.25rem;
        }
        .feature-desc {
            color: #64748B;
            font-size: 1rem;
            line-height: 1.5;
        }
        .hero-image-placeholder {
            background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
            border-radius: 20px;
            padding: 2rem;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 400px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="landing-container">', unsafe_allow_html=True)
    
    # Title Section
    st.markdown('<h1 class="hero-title">AI Summarizer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="hero-subtitle">Summarize Your Text and Documents <strong>Instantly</strong>.</p>', unsafe_allow_html=True)
    
    # Features as a row
    c1, c2, c3 = st.columns(3, gap="medium")
    
    with c1:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); height: 100%;">
            <div style="color: #2563EB; font-size: 2rem; margin-bottom: 1rem;">⚡</div>
            <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 0.5rem; color: #1E293B;">Quick & Accurate</div>
            <div style="color: #64748B; font-size: 0.95rem;">Generate concise summaries of your text and documents with precision.</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); height: 100%;">
            <div style="color: #2563EB; font-size: 2rem; margin-bottom: 1rem;">🎚️</div>
            <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 0.5rem; color: #1E293B;">Adjustable Length</div>
            <div style="color: #64748B; font-size: 0.95rem;">Control the length of your summary to be short, medium, or long.</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c3:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: white; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); height: 100%;">
            <div style="color: #2563EB; font-size: 2rem; margin-bottom: 1rem;">📄</div>
            <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 0.5rem; color: #1E293B;">text & PDF Support</div>
            <div style="color: #64748B; font-size: 0.95rem;">Upload text files or PDFs and let our AI summarize the content for you.</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin-top: 4rem;'></div>", unsafe_allow_html=True)
    
    # Centered CTA
    c_left, c_center, c_right = st.columns([1, 0.6, 1])
    with c_center:
        if st.button("Get Started", key="hero_cta_center", type="primary", use_container_width=True):
            st.session_state.page = 'login'
            st.rerun()
        
    st.markdown('</div>', unsafe_allow_html=True)

# ============ LOGIN PAGE ============
def login_page():
    """Modern login page"""
    render_header(logged_in=False, show_links=False)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("<div style='padding: 3rem 0; text-align:center;'><h2 style='color: #1E293B; font-size:1.75rem; margin-bottom:0.25rem;'>Welcome Back</h2><p style='color:#64748B; margin-top:0.25rem;'>Sign in to your account</p></div>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col_submit, col_back = st.columns(2)
            with col_submit:
                submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")
            with col_back:
                back = st.form_submit_button("← Back", use_container_width=True)
            
            if back:
                st.session_state.page = 'landing'
                st.rerun()
            
            if submitted:
                if username and password:
                    response = make_request(
                        "POST",
                        "/api/auth/login",
                        data={"username": username, "password": password}
                    )
                    
                    if response and response.status_code == 200:
                        token_data = response.json()
                        st.session_state.token = token_data["access_token"]
                        
                        # Get user info
                        user_response = make_request("GET", "/api/auth/me")
                        if user_response and user_response.status_code == 200:
                            st.session_state.user = user_response.json()
                            st.session_state.page = 'dashboard'
                            st.rerun()
                    else:
                        st.error("Invalid username or password")
                else:
                    st.warning("Please fill in all fields")
        
        st.markdown("<div style='text-align: center; margin-top: 1rem;'>", unsafe_allow_html=True)
        st.markdown("<p style='color: #64748B;'>Don't have an account?</p>", unsafe_allow_html=True)
        if st.button("Create Account", key="to_register"):
            st.session_state.page = 'register'
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# ============ REGISTER PAGE ============
def register_page():
    """Modern registration page"""
    render_header(logged_in=False, show_links=False)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("<div style='padding: 2rem 0;'></div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <div style='font-size: 3rem; margin-bottom: 0.5rem;'>📄</div>
            <h2 style='color: #1E293B; font-size: 1.75rem; margin-bottom: 0.5rem;'>Create Account</h2>
            <p style='color: #64748B;'>Join AI Summarizer today</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("register_form"):
            col_a, col_b = st.columns(2)
            with col_a:
                username = st.text_input("Username *")
                email = st.text_input("Email *")
                password = st.text_input("Password *", type="password")
                phone_number = st.text_input("Phone Number *", placeholder="e.g. +1234567890")
            with col_b:
                full_name = st.text_input("Full Name *")
                city = st.text_input("City")
                confirm_password = st.text_input("Confirm Password *", type="password")
                pincode = st.text_input("Pincode *", placeholder="Postal / ZIP code")
                role = st.selectbox("Role", ["user", "admin"], index=0)
            
            col_submit, col_back = st.columns(2)
            with col_submit:
                submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
            with col_back:
                back = st.form_submit_button("← Back", use_container_width=True)
            
            if back:
                st.session_state.page = 'landing'
                st.rerun()
            
            if submitted:
                if not all([username, email, password, full_name, confirm_password, phone_number, pincode]):
                    st.error("Please fill in all required fields")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                else:
                    response = make_request(
                        "POST",
                        "/api/auth/register",
                        json={
                            "username": username,
                            "email": email,
                            "password": password,
                            "full_name": full_name,
                            "city": city,
                            "phone_number": phone_number,
                            "pincode": pincode,
                            "role": role
                        }
                    )
                    
                    if response and response.status_code == 201:
                        st.success("✅ Account created successfully! Please login.")
                        time.sleep(1)
                        st.session_state.page = 'login'
                        st.rerun()
                    elif response:
                        error = response.json().get('detail', 'Registration failed')
                        st.error(f"❌ {error}")

# ============ DASHBOARD PAGE ============
def dashboard_page():
    """Main dashboard after login"""
    render_header(logged_in=True)
    
    # Navigation tabs
    # Admins see only admin dashboard + profile + logout
    if st.session_state.user and st.session_state.user.get('role') == 'admin':
        nav_items = [
            ("⚙️ Admin", 'admin'),
            ("👤 Profile", 'profile'),
            ("🚪 Logout", 'logout')
        ]
    else:
        nav_items = [
            ("📄 Summarize", 'summarize'),
            ("📚 My Documents", 'documents'),
            ("👤 Profile", 'profile'),
            ("🚪 Logout", 'logout')
        ]

    nav_cols = st.columns(len(nav_items), gap="small")
    for i, (label, tab) in enumerate(nav_items):
        btn_style = "background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%); color: white; border: none; border-radius: 8px; padding: 0.75rem 0; font-weight: 600; font-size: 1rem; width: 100%;" if tab != 'logout' else "background: #F87171; color: white; border: none; border-radius: 8px; padding: 0.75rem 0; font-weight: 600; font-size: 1rem; width: 100%;"
        with nav_cols[i]:
            if tab == 'logout':
                if st.button(label, key=f"nav_{tab}", help="Logout", use_container_width=True):
                    logout()
            else:
                if st.button(label, key=f"nav_{tab}", help=label, use_container_width=True):
                    st.session_state.dashboard_tab = tab
    st.markdown("<hr style='margin: 1rem 0; border: none; border-top: 1px solid #E2E8F0;'>", unsafe_allow_html=True)
    
    # Get current tab - default to admin for admins, otherwise summarize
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

# ============ SUMMARIZE TAB ============
def summarize_tab():
    """Upload or paste content to summarize"""
    st.markdown("<h2 style='text-align: center; color: #1E293B; margin: 2rem 0;'>Upload or Paste Your Content</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Tabs for Upload/Paste
        tab1, tab2 = st.tabs(["📤 Upload Document", "📝 Paste Text"])
        
        with tab1:
            st.markdown("<div style='padding: 1rem 0;'></div>", unsafe_allow_html=True)
            uploaded_file = st.file_uploader(
                "Drop your file here or click to browse",
                type=['txt', 'pdf'],
                help="Supports TXT and PDF files"
            )
            
            if uploaded_file:
                st.success(f"✅ File uploaded: {uploaded_file.name}")
                
                # Summary length slider
                st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
                summary_length = st.select_slider(
                    "Summary Length",
                    options=["Short", "Medium", "Long"],
                    value="Medium"
                )
                
                if st.button("✨ Summarize", key="summarize_upload", use_container_width=True, type="primary"):
                    with st.spinner("Uploading and processing..."):
                        # First upload the file
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                        params = {
                            "title": uploaded_file.name.rsplit('.', 1)[0],
                            "summary_length": summary_length.lower()
                        }
                        
                        upload_response = make_request(
                            "POST",
                            "/api/books/upload",
                            files=files,
                            params=params
                        )
                        
                        if upload_response and upload_response.status_code == 201:
                            book_data = upload_response.json()
                            book_id = book_data.get('book_id')
                            
                            # Now summarize
                            with st.spinner("Generating summary..."):
                                payload = {
                                    "book_id": book_id,
                                    "model_type": "simple",
                                    "model_name": "simple",
                                    "summary_length_preset": summary_length.lower(),
                                    "style": "paragraph",
                                    "chunk_size": 1000,
                                    "chunk_overlap": 50
                                }
                                
                                summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                                
                                if summary_response and summary_response.status_code == 200:
                                    st.session_state.summary_result = summary_response.json()
                                    st.session_state.dashboard_tab = 'result'
                                    st.rerun()
                                else:
                                    st.error("Failed to generate summary")
                        else:
                            st.error("Failed to upload file")
        
        with tab2:
            st.markdown("<div style='padding: 1rem 0;'></div>", unsafe_allow_html=True)
            
            text_input = st.text_area(
                "Enter your text here...",
                height=250,
                placeholder="Paste or type the text you want to summarize..."
            )
            
            title = st.text_input("Document Title (optional)", placeholder="My Document")
            
            # Summary length slider
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            summary_length = st.select_slider(
                "Summary Length",
                options=["Short", "Medium", "Long"],
                value="Medium",
                key="paste_length"
            )
            
            if st.button("✨ Summarize", key="summarize_paste", use_container_width=True, type="primary"):
                if text_input.strip():
                    with st.spinner("Processing..."):
                        # Create book from pasted text
                        create_response = make_request(
                            "POST",
                            "/api/books/",
                            json={
                                "title": title or "Pasted Text",
                                "content": text_input,
                                "summary_length": summary_length.lower(),
                                "summary_format": "paragraphs"
                            }
                        )
                        
                        if create_response and create_response.status_code == 201:
                            book_data = create_response.json()
                            book_id = book_data.get('id')
                            
                            # Now summarize
                            with st.spinner("Generating summary..."):
                                payload = {
                                    "book_id": book_id,
                                    "model_type": "simple",
                                    "model_name": "simple",
                                    "summary_length_preset": summary_length.lower(),
                                    "style": "paragraph",
                                    "chunk_size": 1000,
                                    "chunk_overlap": 50
                                }
                                
                                summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                                
                                if summary_response and summary_response.status_code == 200:
                                    st.session_state.summary_result = summary_response.json()
                                    st.session_state.dashboard_tab = 'result'
                                    st.rerun()
                                else:
                                    st.error("Failed to generate summary")
                        else:
                            st.error("Failed to create document")
                else:
                    st.warning("Please enter some text to summarize")
    
    # Show result if available
    if st.session_state.get('dashboard_tab') == 'result' and st.session_state.summary_result:
        show_summary_result()

def show_summary_result():
    """Display summary result with Dynamic Adjustment"""
    result = st.session_state.summary_result
    
    st.markdown("<h2 style='color: #1E293B; margin-bottom: 2rem;'>Summary Result</h2>", unsafe_allow_html=True)
    
    # Metadata/Stats Row
    stats = result.get('statistics', {})
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Original Words", f"{stats.get('original_length', 0):,}")
    with col2:
        st.metric("Summary Words", f"{stats.get('summary_length', 0):,}")
    with col3:
        ratio = stats.get('compression_ratio', 1) or 1
        st.metric("Compression", f"{ratio:.1f}x")
    with col4:
        st.metric("Chunks", f"{result.get('metadata', {}).get('num_chunks', 1)}")

    st.markdown("---")

    # Main Content Area
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("Generated Summary")
        summary_text = result.get('final_summary', 'No summary available')
        st.markdown(f'<div class="summary-box">{summary_text}</div>', unsafe_allow_html=True)
        
    with c2:
        st.subheader("Controls")
        st.markdown('<div class="css-card">', unsafe_allow_html=True)
        
        # Dynamic Slider
        st.markdown("**Adjust Summary**")
        
        # Style selector
        new_style = st.selectbox("Style", ["paragraph", "bullets", "numbered"], index=0, key="resum_style")
        
        # Length/Size selector
        # Note: We pass this but our backend logic for 'recombine' might need to respect it if we implement filtering
        # Current backend uses it for full summarization. For recombination we can try to filter sentences again? 
        # Actually, let's just pass it in payload if backend supports it or just keep style for now as requested.
        # User explicitly asked for "size and style".
        new_size = st.select_slider("Size", options=["Short", "Medium", "Long"], value="Medium", key="resum_size")
        
        # Hardcoded method
        combine_method = "summarize_again"
        
        if st.button("🔄 Update Summary", key="btn_resummarize", use_container_width=True):
            with st.spinner("Updating..."):
                payload = {
                    "book_id": result.get('book_id'),
                    "style": new_style,
                    "combine_method": combine_method,
                    # Pass size as preset
                    "summary_length_preset": new_size.lower(),
                    # Fallback values
                    "model_type": "simple",
                    "model_name": "simple"
                }
                
                # Check if we have chunk_summaries in result, otherwise we might fail if we rely only on DB
                # But our endpoint relies on DB.
                
                resp = make_request("POST", "/api/books/resummarize", json=payload)
                if resp and resp.status_code == 200:
                    st.session_state.summary_result = resp.json()
                    st.success("Updated!")
                    st.rerun()
                else:
                    st.error("Update failed. Run full summary first.")
                    
        st.markdown("---")
        
        # Actions
        if st.button("📋 Copy to Clipboard", use_container_width=True):
            st.code(summary_text, language=None)
            st.success("Copied!")
            
        st.download_button(
            "⬇️ Download .txt",
            summary_text,
            file_name="summary.txt",
            mime="text/plain",
            use_container_width=True
        )
        
        st.markdown("---")
        if st.button("✨ New Summary", use_container_width=True):
            st.session_state.summary_result = None
            st.session_state.dashboard_tab = 'summarize'
            st.rerun()
            
        st.markdown('</div>', unsafe_allow_html=True)

# ============ DOCUMENTS TAB ============
def documents_tab():
    """My documents list"""
    st.markdown("<h2 style='color: #1E293B; margin: 1rem 0;'>📚 My Documents</h2>", unsafe_allow_html=True)
    
    # Fetch documents
    response = make_request("GET", "/api/books/")
    
    if response and response.status_code == 200:
        books = response.json()
        
        if books:
            for book in books:
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"""
                        <div style='padding: 1rem; background: white; border-radius: 8px; margin-bottom: 0.5rem;'>
                            <div style='font-weight: 600; color: #1E293B;'>{book.get('title', 'Untitled')}</div>
                            <div style='font-size: 0.875rem; color: #64748B;'>
                                {book.get('author', 'Unknown')} • {book.get('processing_status', 'pending')}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        if st.button("📖 View", key=f"view_{book['id']}", use_container_width=True):
                            # Summarize if not done
                            payload = {
                                "book_id": book['id'],
                                "model_type": "simple",
                                "model_name": "simple",
                                "summary_length_preset": "medium",
                                "style": "paragraph",
                                "chunk_size": 1000,
                                "chunk_overlap": 50
                            }
                            summary_response = make_request("POST", "/api/books/summarize/advanced", json=payload)
                            if summary_response and summary_response.status_code == 200:
                                st.session_state.summary_result = summary_response.json()
                                st.session_state.dashboard_tab = 'result'
                                st.rerun()
                    
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_{book['id']}", use_container_width=True):
                            del_response = make_request("DELETE", f"/api/books/{book['id']}")
                            if del_response and del_response.status_code == 204:
                                st.success("Deleted!")
                                st.rerun()
        else:
            st.info("No documents yet. Upload or paste some text to get started!")
    else:
        st.error("Failed to load documents")

# ============ PROFILE TAB ============
def profile_tab():
    """User profile"""
    st.markdown("<h2 style='color: #1E293B; margin: 1rem 0;'>👤 My Profile</h2>", unsafe_allow_html=True)
    
    user = st.session_state.user or {}
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        initial = (user.get('full_name') or 'U')
        first_char = initial[0].upper() if initial else 'U'
        st.markdown(f"""
        <div style='text-align: center; padding: 2rem; background: white; border-radius: 12px;'>
            <div style='width: 100px; height: 100px; border-radius: 50%; background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%); 
                        display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; font-size: 2.5rem; color: white;'>
                {first_char}
            </div>
            <h3 style='color: #1E293B; margin-bottom: 0.5rem;'>{user.get('full_name', 'User')}</h3>
            <p style='color: #64748B;'>@{user.get('username', 'user')}</p>
            <span style='background: {"#DCFCE7" if user.get("is_active") else "#FEF3C7"}; 
                         color: {"#166534" if user.get("is_active") else "#92400E"}; 
                         padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.875rem;'>
                {"Active" if user.get("is_active") else "Inactive"}
            </span>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("<div style='background: white; padding: 2rem; border-radius: 12px;'>", unsafe_allow_html=True)

        # Display non-editable account fields
        st.text_input("Username", value=user.get('username', ''), disabled=True)
        st.text_input("Email", value=user.get('email', ''), disabled=True)
        st.text_input("Role", value=user.get('role', 'user').title(), disabled=True)

        st.markdown("<hr style='margin: 1rem 0;'>", unsafe_allow_html=True)

        # Editable profile fields (allowed by backend)
        with st.form("profile_form"):
            full_name = st.text_input("Full Name", value=user.get('full_name', '') or '')
            city = st.text_input("City", value=user.get('city', '') or '')
            phone = st.text_input("Phone", value=user.get('phone', '') or '')
            pincode = st.text_input("Pincode", value=user.get('pincode', '') or '')

            col_submit, col_cancel = st.columns([1, 1])
            with col_submit:
                save = st.form_submit_button("Save Changes", use_container_width=True, type="primary")
            with col_cancel:
                cancel = st.form_submit_button("Cancel", use_container_width=True)

            if cancel:
                st.session_state.dashboard_tab = 'profile'
                st.rerun()

            if save:
                # Build payload with allowed fields
                payload = {
                    "full_name": full_name,
                    "city": city,
                    "phone": phone,
                    "pincode": pincode
                }

                user_id = user.get('id')
                if not user_id:
                    st.error("Unable to determine user id. Please re-login.")
                else:
                    resp = make_request("PUT", f"/api/users/{user_id}/profile", json=payload)
                    if resp and resp.status_code == 200:
                        st.success("Profile updated")
                        # Update session user with returned data
                        st.session_state.user = resp.json()
                        st.rerun()
                    elif resp:
                        err = resp.json().get('detail', 'Failed to update profile')
                        st.error(err)

        st.markdown("</div>", unsafe_allow_html=True)

# ============ ADMIN TAB ============
def admin_tab():
    """Admin dashboard"""
    st.markdown("""
    <div style='display: flex; align-items: center; gap: 0.75rem; margin-bottom: 2rem;'>
        <span style='font-size: 1.5rem;'>⚙️</span>
        <span style='font-size: 1.75rem; font-weight: 700; color: #1E293B;'>Admin Dashboard</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats cards - only show totals we want (exclude admin users from total)
    col1, col2 = st.columns(2)

    # Fetch stats (admin endpoint)
    users_response = make_request("GET", "/api/admin/users")
    books_response = make_request("GET", "/api/books/")

    # Filter out admin users from counts and listing
    users_list_all = users_response.json() if users_response and users_response.status_code == 200 else []
    non_admin_users = [u for u in users_list_all if u.get('role') != 'admin']

    users_count = len(non_admin_users)
    books_count = len(books_response.json()) if books_response and books_response.status_code == 200 else 0

    with col1:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%); padding: 1.5rem; border-radius: 12px; color: white;'>
            <div style='font-size: 2.5rem; font-weight: 700;'>{users_count}</div>
            <div style='font-size: 0.875rem; opacity: 0.9;'>Total Users (excluding admins)</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #7C3AED 0%, #6D28D9 100%); padding: 1.5rem; border-radius: 12px; color: white;'>
            <div style='font-size: 2.5rem; font-weight: 700;'>{books_count}</div>
            <div style='font-size: 0.875rem; opacity: 0.9;'>Documents Uploaded</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
    
    # Users table + activity
    st.markdown("<h3 style='color: #1E293B; margin-bottom: 1rem;'>Manage Users</h3>", unsafe_allow_html=True)
    if users_response and users_response.status_code == 200:
        users = non_admin_users
        # Simple header
        head_c1, head_c2, head_c3, head_c4 = st.columns([3, 3, 1, 1])
        with head_c1:
            st.markdown("**Full Name**")
        with head_c2:
            st.markdown("**Email**")
        with head_c3:
            st.markdown("**Status**")
        with head_c4:
            st.markdown("**Actions**")

        for user in users:
            # Show an expandable card with all user details
            user_title = f"{user.get('full_name','N/A')} (@{user.get('username','')})"
            with st.expander(user_title, expanded=False):
                # Left column: basic info; Right column: contact & meta
                left, right = st.columns([2, 3])
                with left:
                    st.markdown(f"**Full Name:** {user.get('full_name','N/A')}")
                    st.markdown(f"**Username:** @{user.get('username','')}")
                    st.markdown(f"**Email:** {user.get('email','N/A')}")
                    st.markdown(f"**Role:** {user.get('role', 'user').title()}")
                    st.markdown(f"**Status:** {'Active' if user.get('is_active') else 'Inactive'}")
                with right:
                    st.markdown(f"**City:** {user.get('city','') or 'N/A'}")
                    st.markdown(f"**Phone:** {user.get('phone','') or 'N/A'}")
                    st.markdown(f"**Pincode:** {user.get('pincode','') or 'N/A'}")
                    st.markdown(f"**User ID:** {user.get('id')}")

                # Actions row
                act1, act2 = st.columns([1, 1])
                with act1:
                    if st.button("View Activity", key=f"view_user_{user.get('id')}"):
                        st.session_state.admin_view_user_id = user.get('id')
                        st.session_state.admin_users_cache = users
                        st.rerun()
                with act2:
                    col_edit, col_delete = st.columns([1,1])
                    with col_edit:
                        if st.button("Edit", key=f"edit_user_{user.get('id')}"):
                            st.session_state.admin_edit_user_id = user.get('id')
                            # cache original data to prefill
                            st.session_state.admin_edit_user_data = user.copy()
                            st.session_state.admin_users_cache = users
                            st.rerun()
                    with col_delete:
                        if st.button("Delete", key=f"delete_user_{user.get('id')}"):
                            # Call admin delete endpoint
                            resp = make_request("DELETE", f"/api/admin/users/{user.get('id')}")
                            if resp is None:
                                st.error("Failed to contact server")
                            elif resp.status_code == 204:
                                st.success("User deleted")
                                # Refresh page
                                st.session_state.admin_users_cache = None
                                st.rerun()
                            else:
                                try:
                                    err = resp.json().get('detail', resp.text)
                                except Exception:
                                    err = resp.text
                                st.error(f"Failed to delete user: {err}")

                # If admin clicked Edit for this user, show edit form
                edit_id = st.session_state.get('admin_edit_user_id')
                if edit_id == user.get('id'):
                    edit_data = st.session_state.get('admin_edit_user_data', {})
                    with st.form(f"admin_edit_form_{user.get('id')}"):
                        e_full = st.text_input("Full Name", value=edit_data.get('full_name','') or '')
                        e_username = st.text_input("Username", value=edit_data.get('username','') or '')
                        e_email = st.text_input("Email", value=edit_data.get('email','') or '')
                        e_city = st.text_input("City", value=edit_data.get('city','') or '')
                        e_phone = st.text_input("Phone", value=edit_data.get('phone','') or '')
                        e_pincode = st.text_input("Pincode", value=edit_data.get('pincode','') or '')
                        e_active = st.checkbox("Active", value=bool(edit_data.get('is_active', True)))
                        col_save, col_cancel = st.columns([1,1])
                        with col_save:
                            save = st.form_submit_button("Save")
                        with col_cancel:
                            cancel = st.form_submit_button("Cancel")

                        if cancel:
                            st.session_state.admin_edit_user_id = None
                            st.session_state.admin_edit_user_data = None
                            st.rerun()

                        if save:
                            payload = {
                                "full_name": e_full,
                                "username": e_username,
                                "email": e_email,
                                "city": e_city,
                                "phone": e_phone,
                                "pincode": e_pincode,
                                "is_active": e_active
                            }
                            resp = make_request("PUT", f"/api/admin/users/{user.get('id')}", json=payload)
                            if resp and resp.status_code == 200:
                                st.success("User updated")
                                # Update cache and clear edit state
                                st.session_state.admin_edit_user_id = None
                                st.session_state.admin_edit_user_data = None
                                st.session_state.admin_users_cache = None
                                st.rerun()
                            elif resp:
                                err = resp.json().get('detail', 'Failed to update')
                                st.error(err)

        # If an admin selected a user to view, show that user's books and summaries
        view_id = st.session_state.get('admin_view_user_id')
        if view_id:
            users_list = st.session_state.get('admin_users_cache', users)
            view_user = next((u for u in users_list if u.get('id') == view_id), None)
            if view_user:
                st.markdown("<hr style='margin: 1rem 0;'>", unsafe_allow_html=True)
                st.markdown(f"<h4 style='color:#1E293B;'>Activity for: {view_user.get('full_name')} (@{view_user.get('username')})</h4>", unsafe_allow_html=True)

                # Gather books and summaries
                books = view_user.get('books', [])
                if not books:
                    st.info("This user has not uploaded any books yet.")
                else:
                    book_stats = []
                    for b in books:
                        b_id = b.get('id')
                        book_detail_resp = make_request("GET", f"/api/books/{b_id}")
                        if book_detail_resp and book_detail_resp.status_code == 200:
                            bd = book_detail_resp.json()
                            word_count = bd.get('word_count') or 0
                            summary_text = bd.get('summary') or ''
                            summary_words = len(summary_text.split()) if summary_text else 0
                            compression = (word_count / summary_words) if summary_words > 0 else None
                            book_stats.append({
                                'id': b_id,
                                'title': bd.get('title') or b.get('title'),
                                'word_count': word_count,
                                'summary_words': summary_words,
                                'compression': compression,
                                'summary': summary_text
                            })

                    # Show simple metrics
                    total_books = len(book_stats)
                    total_words = sum(bs['word_count'] for bs in book_stats)
                    total_summary_words = sum(bs['summary_words'] for bs in book_stats)
                    st.markdown(f"**Books:** {total_books} — **Total words:** {total_words:,} — **Summary words:** {total_summary_words:,}")

                    # Chart: words per book
                    chart_data = {bs['title'][:40]: bs['word_count'] for bs in book_stats}
                    if chart_data:
                        st.bar_chart(list(chart_data.values()))

                    # List books & summaries
                    for bs in book_stats:
                        st.markdown(f"### {bs['title']}")
                        st.markdown(f"- Words: {bs['word_count']:,} — Summary words: {bs['summary_words']:,} — Compression: {bs['compression']:.1f}x" if bs['compression'] else f"- Words: {bs['word_count']:,} — No summary yet")
                        if bs['summary']:
                            st.markdown(f"<div style='background:#F8FAFC; padding:0.75rem; border-radius:8px;'>{bs['summary']}</div>", unsafe_allow_html=True)
                            st.download_button(f"Download summary_{bs['id']}", bs['summary'], file_name=f"summary_{bs['id']}.txt")
                    
                    if st.button("← Back to Users List"):
                        st.session_state.admin_view_user_id = None
                        st.session_state.admin_users_cache = None
                        st.rerun()

# ============ MAIN APP ROUTER ============
def main():
    """Main application router"""
    # Check if logged in
    if st.session_state.token and st.session_state.user:
        # Check if showing result
        if st.session_state.get('dashboard_tab') == 'result' and st.session_state.summary_result:
            render_header(logged_in=True)
            col_nav1, col_spacer, col_logout = st.columns([1, 5, 1])
            with col_nav1:
                if st.button("← Back to Dashboard"):
                    st.session_state.dashboard_tab = 'summarize'
                    st.session_state.summary_result = None
                    st.rerun()
            with col_logout:
                if st.button("🚪 Logout"):
                    logout()
            show_summary_result()
        else:
            dashboard_page()
    else:
        # Not logged in - show appropriate page
        page = st.session_state.get('page', 'landing')
        
        if page == 'landing':
            landing_page()
        elif page == 'login':
            login_page()
        elif page == 'register':
            register_page()
        else:
            landing_page()

if __name__ == "__main__":
    main()
