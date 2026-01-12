import streamlit as st
import requests
import os
from dotenv import load_dotenv
from datetime import datetime

# Load variables from .env if present
load_dotenv()

# API Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Book Summarizer", 
    page_icon="📚", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #4F46E5;
        --secondary-color: #06B6D4;
        --accent-color: #F59E0B;
        --success-color: #10B981;
        --danger-color: #EF4444;
        --dark-bg: #1F2937;
        --light-bg: #F9FAFB;
    }
    
    /* Professional Gradient Background */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 50%, #dfe6f0 100%);
        background-attachment: fixed;
    }
    
    /* Subtle animated gradient overlay */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: 
            radial-gradient(ellipse at top left, rgba(102, 126, 234, 0.08) 0%, transparent 50%),
            radial-gradient(ellipse at bottom right, rgba(118, 75, 162, 0.08) 0%, transparent 50%),
            radial-gradient(ellipse at center, rgba(79, 70, 229, 0.03) 0%, transparent 70%);
        pointer-events: none;
        z-index: 0;
    }
    
    /* Ensure content is above gradient */
    .main .block-container {
        position: relative;
        z-index: 1;
    }
    
    /* Remove default padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Custom cards with glass effect */
    .custom-card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #4F46E5;
    }
    
    /* Gradient headers */
    .gradient-text {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    /* Stats cards with glass effect */
    .stat-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 12px;
        color: #1F2937;
        text-align: center;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.5);
    }
    
    /* Metric cards glass effect */
    [data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        padding: 1rem;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.6);
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    
    /* Input fields */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        border-radius: 8px;
        border: 2px solid #E5E7EB;
        transition: border-color 0.3s ease;
    }
    
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: #4F46E5;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
    }
    
    /* Expander with glass effect */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.9) !important;
        backdrop-filter: blur(10px);
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.6);
        font-weight: 600;
    }
    
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.5);
    }
    
    /* Form containers glass effect */
    [data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.6);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
    }
    
    /* Sidebar with gradient */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%) !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background: transparent !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    /* Success/Error messages with glass */
    .stSuccess {
        background: rgba(209, 250, 229, 0.9);
        backdrop-filter: blur(10px);
        border-left: 4px solid #10B981;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stError {
        background: rgba(254, 226, 226, 0.9);
        backdrop-filter: blur(10px);
        border-left: 4px solid #EF4444;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stWarning {
        background: rgba(254, 243, 199, 0.9);
        backdrop-filter: blur(10px);
        border-left: 4px solid #F59E0B;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stInfo {
        background: rgba(219, 234, 254, 0.9);
        backdrop-filter: blur(10px);
        border-left: 4px solid #3B82F6;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Tabs with subtle gradient */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255, 255, 255, 0.6);
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
    }
    
    /* Text inputs glass effect */
    .stTextInput > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 8px;
    }
    
    .stTextArea > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 8px;
    }
    
    /* File uploader glass effect */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 12px;
        padding: 1rem;
        border: 2px dashed rgba(102, 126, 234, 0.3);
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(102, 126, 234, 0.6);
        background: rgba(255, 255, 255, 0.9);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 12px 24px;
        font-weight: 600;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        border: 2px dashed #D1D5DB;
        border-radius: 12px;
        padding: 2rem;
        background: white;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        border-top: 2px solid #E5E7EB;
    }
</style>
""", unsafe_allow_html=True)

# Session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None


def make_request(method: str, endpoint: str, **kwargs):
    """Make authenticated API request"""
    headers = kwargs.pop('headers', {})
    if st.session_state.token:
        headers['Authorization'] = f"Bearer {st.session_state.token}"
    
    url = f"{API_URL}{endpoint}"
    try:
        response = requests.request(method, url, headers=headers, **kwargs)
        return response
    except Exception as e:
        st.error(f"❌ API Error: {str(e)}")
        return None


def login_page():
    """Login page - Professional Design"""
    # Centered container
    st.markdown("""
    <style>
    .login-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<div style='padding: 3rem 0;'></div>", unsafe_allow_html=True)
        
        # Logo and branding
        st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <div style='width: 80px; height: 80px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 20px; margin: 0 auto 1.5rem; display: flex; align-items: center; 
                        justify-content: center; font-size: 2.5rem; box-shadow: 0 10px 30px rgba(102,126,234,0.3);'>📚</div>
            <h1 style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; 
                       -webkit-text-fill-color: transparent; font-size: 2.5rem; margin: 0;'>Book Summarizer</h1>
            <p style='color: #6B7280; font-size: 1rem; margin-top: 0.5rem;'>AI-Powered Book Analysis Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Login card with shadow
        st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 20px; 
                    box-shadow: 0 20px 60px rgba(0,0,0,0.1); border: 1px solid #E5E7EB;'>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<h3 style='text-align: center; color: #1F2937; margin-bottom: 0.5rem;'>Welcome Back</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #6B7280; margin-bottom: 1.5rem;'>Sign in to continue</p>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            st.markdown("<div style='padding: 0.5rem 0;'></div>", unsafe_allow_html=True)
            
            login_btn = st.form_submit_button("🔐 Sign In", use_container_width=True, type="primary")
            
            if login_btn:
                if not username or not password:
                    st.error("Please fill in all fields")
                else:
                    response = make_request(
                        "POST",
                        "/api/auth/login",
                        data={"username": username, "password": password}
                    )
                    
                    if response and response.status_code == 200:
                        data = response.json()
                        st.session_state.token = data['access_token']
                        
                        user_response = make_request("GET", "/api/auth/me")
                        if user_response and user_response.status_code == 200:
                            st.session_state.user = user_response.json()
                            st.success("✅ Login successful!")
                            st.rerun()
                    else:
                        st.error("❌ Invalid credentials")
        
        st.markdown("<div style='text-align: center; padding: 1rem 0;'></div>", unsafe_allow_html=True)
        
        # Register link
        st.markdown("<p style='text-align: center; color: #6B7280;'>Don't have an account?</p>", unsafe_allow_html=True)
        if st.button("📝 Create Account", use_container_width=True):
            st.session_state.show_register = True
            st.rerun()


def register_page():
    """Registration page - Professional Design"""
    col1, col2, col3 = st.columns([1, 2.5, 1])
    
    with col2:
        st.markdown("<div style='padding: 2rem 0;'></div>", unsafe_allow_html=True)
        
        # Logo and branding
        st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <div style='width: 70px; height: 70px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 16px; margin: 0 auto 1rem; display: flex; align-items: center; 
                        justify-content: center; font-size: 2rem; box-shadow: 0 8px 25px rgba(102,126,234,0.3);'>📚</div>
            <h1 style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; 
                       -webkit-text-fill-color: transparent; font-size: 2rem; margin: 0;'>Create Account</h1>
            <p style='color: #6B7280; font-size: 0.95rem; margin-top: 0.5rem;'>Join the AI-Powered Reading Platform</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Progress indicator
        st.markdown("""
        <div style='display: flex; justify-content: center; gap: 2rem; margin-bottom: 1.5rem;'>
            <div style='text-align: center;'>
                <div style='width: 35px; height: 35px; background: #667eea; border-radius: 50%; color: white; 
                            display: inline-flex; align-items: center; justify-content: center; font-weight: 600;'>1</div>
                <p style='font-size: 0.75rem; color: #6B7280; margin: 0.3rem 0 0;'>Personal</p>
            </div>
            <div style='text-align: center;'>
                <div style='width: 35px; height: 35px; background: #E5E7EB; border-radius: 50%; color: #6B7280; 
                            display: inline-flex; align-items: center; justify-content: center; font-weight: 600;'>2</div>
                <p style='font-size: 0.75rem; color: #6B7280; margin: 0.3rem 0 0;'>Account</p>
            </div>
            <div style='text-align: center;'>
                <div style='width: 35px; height: 35px; background: #E5E7EB; border-radius: 50%; color: #6B7280; 
                            display: inline-flex; align-items: center; justify-content: center; font-weight: 600;'>3</div>
                <p style='font-size: 0.75rem; color: #6B7280; margin: 0.3rem 0 0;'>Role</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("register_form"):
            # Tabbed interface
            tab1, tab2, tab3 = st.tabs(["👤 Personal", "🔐 Account", "🎯 Role"])
            
            with tab1:
                full_name = st.text_input("Full Name", placeholder="Enter your full name")
                
                col1, col2 = st.columns(2)
                with col1:
                    age = st.number_input("Age", min_value=13, max_value=120, step=1, value=25)
                    city = st.text_input("City", placeholder="Your city")
                with col2:
                    phone = st.text_input("Phone", placeholder="+1234567890")
                    occupation = st.text_input("Occupation", placeholder="Your profession")
                
                email = st.text_input("Email", placeholder="your.email@example.com")
            
            with tab2:
                username = st.text_input("Username", placeholder="Choose a unique username")
                password = st.text_input("Password", type="password", placeholder="Min 6 characters")
                confirm_password = st.text_input("Confirm Password", type="password")
            
            with tab3:
                role = st.selectbox(
                    "Account Type",
                    options=["User", "Admin"],
                    help="Select 'Admin' if you have an admin passcode"
                )
                
                admin_passcode = None
                if role == "Admin":
                    admin_passcode = st.text_input(
                        "Admin Passcode",
                        type="password",
                        help="Enter the admin passcode"
                    )
                    st.info("🔑 Contact administrator for passcode")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_submit, col_back = st.columns(2)
            submit_btn = col_submit.form_submit_button("✅ Create Account", use_container_width=True, type="primary")
            back_btn = col_back.form_submit_button("← Back to Login", use_container_width=True)
            
            if submit_btn:
                errors = []
                if not all([username, email, password, full_name, city, phone, occupation]):
                    errors.append("Please fill in all required fields")
                if password != confirm_password:
                    errors.append("Passwords do not match")
                if len(password) < 6:
                    errors.append("Password must be at least 6 characters")
                if age < 13:
                    errors.append("You must be at least 13 years old")
                
                if role == "Admin":
                    if not admin_passcode:
                        errors.append("Admin passcode is required")
                    elif admin_passcode != "admin@1234":
                        errors.append("Invalid admin passcode")
                
                if errors:
                    for error in errors:
                        st.error(f"❌ {error}")
                else:
                    reg_data = {
                        "username": username,
                        "email": email,
                        "password": password,
                        "full_name": full_name,
                        "age": age,
                        "city": city,
                        "phone": phone,
                        "occupation": occupation,
                        "role": role.lower()
                    }
                    
                    if role == "Admin":
                        reg_data["admin_passcode"] = admin_passcode
                    
                    response = make_request(
                        "POST",
                        "/api/auth/register",
                        json=reg_data
                    )
                    
                    if response and response.status_code == 201:
                        st.success("✅ Account created! Please login.")
                        st.session_state.show_register = False
                        st.rerun()
                    else:
                        error_msg = response.json().get('detail', 'Registration failed') if response else 'Registration failed'
                        st.error(f"❌ {error_msg}")
            
            if back_btn:
                st.session_state.show_register = False
                st.rerun()


def dashboard_page():
    """Main dashboard - Professional UI"""
    # Safety check for user data
    if st.session_state.user is None:
        st.session_state.token = None
        st.rerun()
        return
    
    # Check if user is admin
    is_admin = st.session_state.user.get('role') == 'admin'
    
    # Professional Global Styles
    st.markdown("""
    <style>
    /* Clean Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        color: rgba(255,255,255,0.9) !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.2) !important;
    }
    
    /* Sidebar Navigation Buttons */
    [data-testid="stSidebar"] .stButton button {
        background: rgba(255,255,255,0.1) !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        color: white !important;
        transition: all 0.3s ease;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: rgba(255,255,255,0.2) !important;
        transform: translateX(5px);
    }
    
    /* Main Content Area */
    .main .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
    
    /* Cards and Containers */
    .profile-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border: 1px solid #E5E7EB;
    }
    
    /* Smooth Animations */
    .stButton button {
        transition: all 0.3s ease !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Professional Sidebar
    with st.sidebar:
        # User Profile Section
        st.markdown(f"""
        <div style='text-align: center; padding: 1.5rem 0;'>
            <div style='width: 80px; height: 80px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        border-radius: 50%; margin: 0 auto 1rem; display: flex; align-items: center; 
                        justify-content: center; font-size: 2rem; box-shadow: 0 4px 15px rgba(102,126,234,0.4);'>👤</div>
            <h3 style='margin: 0; font-size: 1.2rem;'>{st.session_state.user.get('full_name', 'User')}</h3>
            <p style='margin: 0.3rem 0 0; opacity: 0.7; font-size: 0.9rem;'>{st.session_state.user.get('role', 'user').title()}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation Menu - Different for Admin vs User
        st.markdown("<p style='font-size: 0.8rem; opacity: 0.6; margin-bottom: 0.5rem;'>NAVIGATION</p>", unsafe_allow_html=True)
        
        if is_admin:
            nav_items = [
                ("👥 Manage Users", "manage_users"),
                ("👤 My Profile", "profile")
            ]
        else:
            nav_items = [
                ("📚 My Books", "my_books"),
                ("📤 Upload Book", "upload"),
                ("👤 My Profile", "profile")
            ]
        
        # Set default page if not set
        if 'current_page' not in st.session_state:
            st.session_state.current_page = nav_items[0][1]
        
        for label, page_key in nav_items:
            is_active = st.session_state.current_page == page_key
            if st.button(
                label, 
                use_container_width=True,
                type="primary" if is_active else "secondary",
                key=f"nav_{page_key}"
            ):
                st.session_state.current_page = page_key
                st.rerun()
        
        st.markdown("---")
        
        # Logout Button at Bottom
        st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True, key="sidebar_logout"):
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.current_page = None
            st.rerun()
    
    # Main Content Header
    if is_admin:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 16px; margin-bottom: 2rem; color: white;'>
            <h1 style='margin: 0; color: white; font-size: 2rem;'>🔑 Admin Dashboard</h1>
            <p style='margin: 0.5rem 0 0; opacity: 0.9;'>Manage users and system settings</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 16px; margin-bottom: 2rem; color: white;'>
            <h1 style='margin: 0; color: white; font-size: 2rem;'>📚 Book Summarizer</h1>
            <p style='margin: 0.5rem 0 0; opacity: 0.9;'>Welcome back, {st.session_state.user.get('full_name', 'User')}!</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Route based on current page
    current = st.session_state.get('current_page', nav_items[0][1])
    
    if current == "profile":
        profile_page()
    elif current == "manage_users" and is_admin:
        admin_panel()
    elif current == "my_books":
        my_books_tab()
    elif current == "upload":
        upload_tab()
    else:
        # Default to first item
        if is_admin:
            admin_panel()
        else:
            my_books_tab()


def profile_page():
    """User profile page - Professional Design"""
    user = st.session_state.user
    
    # Check if in edit mode
    if st.session_state.get('edit_profile_mode', False):
        # EDIT MODE - Clean Card Design
        st.markdown("""
        <div style='background: white; padding: 2rem; border-radius: 16px; 
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #E5E7EB;'>
            <h2 style='margin: 0 0 0.5rem; color: #1F2937;'>✏️ Edit Profile</h2>
            <p style='color: #6B7280; margin: 0;'>Update your personal information</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        with st.form("edit_profile_form"):
            st.markdown("""
            <div style='background: #F9FAFB; padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;'>
                <h4 style='margin: 0 0 1rem; color: #374151;'>👤 Personal Information</h4>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("Full Name", value=user.get('full_name', ''), placeholder="Enter your full name")
                age = st.number_input("Age", min_value=13, max_value=120, value=user.get('age', 25))
            with col2:
                city = st.text_input("City", value=user.get('city', ''), placeholder="Enter your city")
                occupation = st.text_input("Occupation", value=user.get('occupation', ''), placeholder="Enter your occupation")
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
            <div style='background: #F9FAFB; padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;'>
                <h4 style='margin: 0 0 1rem; color: #374151;'>📞 Contact Details</h4>
            </div>
            """, unsafe_allow_html=True)
            
            col3, col4 = st.columns(2)
            with col3:
                phone = st.text_input("Phone Number", value=user.get('phone', ''), placeholder="Enter phone number")
            with col4:
                st.text_input("Email", value=user.get('email', 'N/A'), disabled=True, help="Email cannot be changed")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col_save, col_cancel = st.columns(2)
            save_btn = col_save.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
            cancel_btn = col_cancel.form_submit_button("Cancel", use_container_width=True)
            
            if save_btn:
                if not all([full_name, city, phone, occupation]):
                    st.error("Please fill in all required fields")
                else:
                    update_data = {
                        "full_name": full_name,
                        "age": age,
                        "city": city,
                        "phone": phone,
                        "occupation": occupation
                    }
                    
                    response = make_request(
                        "PUT",
                        f"/api/users/{user.get('id')}/profile",
                        json=update_data
                    )
                    
                    if response and response.status_code == 200:
                        updated_user = response.json()
                        st.session_state.user.update(updated_user)
                        st.session_state.edit_profile_mode = False
                        st.success("✅ Profile updated successfully!")
                        st.rerun()
                    else:
                        error_msg = response.json().get('detail', 'Update failed') if response else 'Update failed'
                        st.error(f"❌ {error_msg}")
            
            if cancel_btn:
                st.session_state.edit_profile_mode = False
                st.rerun()
    
    else:
        # VIEW MODE - Professional Card Layout with All Details
        
        # Profile Header with Avatar
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2.5rem; border-radius: 20px; margin-bottom: 2rem; color: white;
                    box-shadow: 0 10px 40px rgba(102,126,234,0.3);'>
            <div style='display: flex; align-items: center;'>
                <div style='width: 120px; height: 120px; background: rgba(255,255,255,0.2); 
                            border-radius: 50%; display: flex; align-items: center; justify-content: center; 
                            font-size: 4rem; margin-right: 2rem; border: 4px solid rgba(255,255,255,0.3);'>👤</div>
                <div>
                    <h1 style='margin: 0; color: white; font-size: 2.2rem;'>{user.get('full_name', 'User')}</h1>
                    <p style='margin: 0.5rem 0; color: rgba(255,255,255,0.9); font-size: 1.1rem;'>
                        {user.get('occupation', 'N/A')} • {user.get('city', 'N/A')}
                    </p>
                    <span style='background: rgba(255,255,255,0.2); color: white; 
                                padding: 0.4rem 1.2rem; border-radius: 20px; font-size: 0.9rem; 
                                border: 1px solid rgba(255,255,255,0.3);'>
                        🔑 {user.get('role', 'user').title()} Account
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Edit Button
        if st.button("✏️ Edit Profile", type="primary"):
            st.session_state.edit_profile_mode = True
            st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Personal Information Card
        st.markdown(f"""
        <div style='background: white; padding: 2rem; border-radius: 16px; 
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #E5E7EB; margin-bottom: 1.5rem;'>
            <h3 style='margin: 0 0 1.5rem; color: #1F2937; border-bottom: 2px solid #E5E7EB; padding-bottom: 0.8rem;'>
                👤 Personal Information
            </h3>
            <div style='display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem;'>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>Full Name</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('full_name', 'N/A')}</p>
                </div>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>Username</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>@{user.get('username', 'N/A')}</p>
                </div>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>Age</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('age', 'N/A')} years old</p>
                </div>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>City</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('city', 'N/A')}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Contact Information Card
        st.markdown(f"""
        <div style='background: white; padding: 2rem; border-radius: 16px; 
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #E5E7EB; margin-bottom: 1.5rem;'>
            <h3 style='margin: 0 0 1.5rem; color: #1F2937; border-bottom: 2px solid #E5E7EB; padding-bottom: 0.8rem;'>
                📞 Contact Information
            </h3>
            <div style='display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.5rem;'>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>📧 Email Address</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('email', 'N/A')}</p>
                </div>
                <div>
                    <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>📱 Phone Number</p>
                    <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('phone', 'N/A')}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Work Information Card
        st.markdown(f"""
        <div style='background: white; padding: 2rem; border-radius: 16px; 
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #E5E7EB; margin-bottom: 1.5rem;'>
            <h3 style='margin: 0 0 1.5rem; color: #1F2937; border-bottom: 2px solid #E5E7EB; padding-bottom: 0.8rem;'>
                💼 Work Information
            </h3>
            <div>
                <p style='color: #6B7280; margin: 0; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;'>Occupation / Profession</p>
                <p style='color: #1F2937; margin: 0.3rem 0 0; font-size: 1.1rem; font-weight: 600;'>{user.get('occupation', 'N/A')}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Account Statistics
        response = make_request("GET", "/api/books/")
        books_count = len(response.json()) if response and response.status_code == 200 else 0
        
        st.markdown(f"""
        <div style='background: white; padding: 2rem; border-radius: 16px; 
                    box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #E5E7EB;'>
            <h3 style='margin: 0 0 1.5rem; color: #1F2937; border-bottom: 2px solid #E5E7EB; padding-bottom: 0.8rem;'>
                📊 Account Statistics
            </h3>
            <div style='display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem;'>
                <div style='text-align: center; padding: 1.2rem; background: linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%); border-radius: 12px;'>
                    <p style='color: #6B7280; margin: 0; font-size: 0.8rem;'>Total Books</p>
                    <p style='color: #4F46E5; margin: 0.5rem 0 0; font-size: 2rem; font-weight: 700;'>{books_count}</p>
                </div>
                <div style='text-align: center; padding: 1.2rem; background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); border-radius: 12px;'>
                    <p style='color: #6B7280; margin: 0; font-size: 0.8rem;'>Account Status</p>
                    <p style='color: #10B981; margin: 0.5rem 0 0; font-size: 1.2rem; font-weight: 600;'>✅ Active</p>
                </div>
                <div style='text-align: center; padding: 1.2rem; background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%); border-radius: 12px;'>
                    <p style='color: #6B7280; margin: 0; font-size: 0.8rem;'>Account Type</p>
                    <p style='color: #D97706; margin: 0.5rem 0 0; font-size: 1.2rem; font-weight: 600;'>{user.get('role', 'user').title()}</p>
                </div>
                <div style='text-align: center; padding: 1.2rem; background: linear-gradient(135deg, #FCE7F3 0%, #FBCFE8 100%); border-radius: 12px;'>
                    <p style='color: #6B7280; margin: 0; font-size: 0.8rem;'>Member Since</p>
                    <p style='color: #DB2777; margin: 0.5rem 0 0; font-size: 1rem; font-weight: 600;'>{user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A'}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)


def my_books_tab():
    """Display user's books"""
    st.header("📚 My Books Library")
    
    # Welcome section with card-like styling
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 20px; border-radius: 10px; margin-bottom: 20px; color: white;'>
        <h3 style='margin: 0; color: white;'>👋 Welcome, {st.session_state.user.get('full_name', st.session_state.user.get('username', 'User'))}!</h3>
        <p style='margin: 5px 0 0 0; color: white;'>Manage and view all your uploaded books</p>
    </div>
    """, unsafe_allow_html=True)
    
    response = make_request("GET", "/api/books/")
    
    if response and response.status_code == 200:
        books = response.json()
        
        if not books:
            st.info("📭 No books uploaded yet. Go to 'Upload Book' to add your first book!")
            st.markdown("""
            ### Getting Started:
            1. Click on **'Upload Book'** in the sidebar
            2. Choose to upload a file or paste text
            3. Your books will appear here
            """)
        else:
            # Stats card - simplified
            st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); 
                        display: flex; justify-content: center; margin-bottom: 1.5rem;'>
                <div style='text-align: center;'>
                    <p style='color: #6B7280; margin: 0; font-size: 0.9rem;'>Total Books</p>
                    <p style='color: #4F46E5; margin: 0; font-size: 2.5rem; font-weight: 700;'>{len(books)}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Display books as clean cards
            for idx, book in enumerate(books, 1):
                with st.container():
                    st.markdown(f"""
                    <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                                box-shadow: 0 2px 8px rgba(0,0,0,0.05); border: 1px solid #E5E7EB;
                                margin-bottom: 1rem;'>
                        <div style='display: flex; justify-content: space-between; align-items: center;'>
                            <div>
                                <h3 style='margin: 0; color: #1F2937;'>📖 {book['title']}</h3>
                                <p style='margin: 0.3rem 0 0; color: #6B7280; font-size: 0.9rem;'>
                                    📅 {book.get('upload_date', 'N/A')[:10] if book.get('upload_date') else 'N/A'} • 
                                    💾 {(book.get('file_type', 'text') or 'text').upper()}
                                </p>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Action buttons in a row
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("🤖 Summarize", key=f"sum_{book['id']}", use_container_width=True, type="primary"):
                            st.warning("⚠️ Summarizer coming soon!")
                    
                    with col2:
                        if st.button("👁️ View", key=f"view_{book['id']}", use_container_width=True):
                            # Show content preview
                            content_response = make_request("GET", f"/api/books/{book['id']}/content")
                            if content_response and content_response.status_code == 200:
                                content_data = content_response.json()
                                raw_text = content_data.get('raw_text', '')
                                word_count = content_data.get('word_count', 0)
                                st.info(f"📊 **{word_count:,}** words")
                                preview_text = raw_text[:800] + "..." if len(raw_text) > 800 else raw_text
                                st.text_area("Content", preview_text, height=200, disabled=True, key=f"content_{book['id']}")
                    
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_{book['id']}", use_container_width=True):
                            del_response = make_request("DELETE", f"/api/books/{book['id']}")
                            if del_response and del_response.status_code == 204:
                                st.markdown("<div style='background: #D1FAE5; padding: 0.5rem; border-radius: 8px;'><span style='color: #065F46;'>✅ Deleted!</span></div>", unsafe_allow_html=True)
                                st.rerun()
                            else:
                                    st.error("❌ Failed to delete book")
    else:
        st.error("❌ Failed to load books. Please refresh the page.")


def upload_tab():
    """Upload a new book"""
    st.header("📤 Upload Book")
    
    # Method selection with tabs
    tab1, tab2 = st.tabs(["📁 Upload File", "📝 Paste Text"])
    
    # FILE UPLOAD TAB
    with tab1:
        st.markdown("""
        ### Upload a PDF or Text File
        Upload your book files directly from your computer.
        """)
        
        uploaded_file = st.file_uploader(
            "Select a file to upload", 
            type=['txt', 'pdf'],
            help="Upload a text or PDF file (max 50MB)"
        )
        
        if uploaded_file:
            st.success(f"✅ File selected: **{uploaded_file.name}** ({uploaded_file.size / 1024:.2f} KB)")
            
            # Optional metadata
            with st.expander("⚙️ Optional: Add Book Details"):
                col1, col2 = st.columns(2)
                with col1:
                    title = st.text_input("Book Title", value=uploaded_file.name.rsplit('.', 1)[0])
                    author = st.text_input("Author Name", placeholder="e.g., John Doe")
                with col2:
                    chapter = st.text_input("Chapter", placeholder="e.g., Chapter 1")
                    tags = st.text_input("Tags (comma separated)", placeholder="e.g., fiction, adventure")
            
            col_upload, col_summarize = st.columns(2)
            
            with col_upload:
                if st.button("🚀 Upload Book", use_container_width=True, type="primary"):
                    with st.spinner("🔄 Uploading..."):
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                        params = {
                            "title": title if 'title' in locals() else uploaded_file.name.rsplit('.', 1)[0],
                            "author": author if 'author' in locals() and author else None,
                            "chapter": chapter if 'chapter' in locals() and chapter else None,
                            "tags": tags if 'tags' in locals() and tags else None
                        }
                        
                        response = make_request(
                            "POST",
                            "/api/books/upload",
                            files=files,
                            params=params
                        )
                        
                        if response and response.status_code == 201:
                            st.markdown("<div style='background: #D1FAE5; padding: 1rem; border-radius: 8px; border-left: 4px solid #10B981;'><span style='color: #065F46; font-weight: 600;'>✅ Book uploaded successfully!</span></div>", unsafe_allow_html=True)
                        else:
                            error_msg = response.json().get('detail', 'Upload failed') if response else 'Upload failed'
                            st.error(f"❌ {error_msg}")
            
            with col_summarize:
                if st.button("🤖 Summarize", use_container_width=True, type="secondary"):
                    with st.spinner("🔄 Generating summary..."):
                        st.warning("⚠️ Summarizer feature coming soon!")
    
    # TEXT PASTE TAB
    with tab2:
        st.markdown("""
        ### Paste Your Book Content
        Copy and paste your book content directly into the text area below.
        """)
        
        paste_title = st.text_input("📚 Book Title *", placeholder="Enter book title", key="paste_title_input")
        
        paste_content = st.text_area(
            "📝 Paste Book Content Here *",
            height=350,
            placeholder="Paste your book content here...\n\nYou can paste text from any source.",
            help="Paste the full text content of your book",
            key="paste_content_input"
        )
        
        # Show character count
        if paste_content:
            char_count = len(paste_content)
            word_count = len(paste_content.split())
            st.info(f"📊 **Characters:** {char_count:,} | **Words:** {word_count:,}")
        
        # Action buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Upload Book", use_container_width=True, type="primary", key="upload_paste_btn"):
                if not paste_title or not paste_content:
                    st.error("❌ Please fill in the title and content fields")
                else:
                    with st.spinner("🔄 Processing your book..."):
                        response = make_request(
                            "POST",
                            "/api/books/",
                            json={
                                "title": paste_title,
                                "author": None,
                                "chapter": None,
                                "content": paste_content,
                                "tags": []
                            }
                        )
                        
                        if response and response.status_code == 201:
                            st.markdown("<div style='background: #D1FAE5; padding: 1rem; border-radius: 8px; border-left: 4px solid #10B981;'><span style='color: #065F46; font-weight: 600;'>✅ Book created successfully!</span></div>", unsafe_allow_html=True)
                        else:
                            error_msg = response.json().get('detail', 'Upload failed') if response else 'Upload failed'
                            st.error(f"❌ {error_msg}")
        
        with col2:
            if st.button("🤖 Summarize Text", use_container_width=True, type="secondary", key="summarize_paste_btn"):
                if not paste_content:
                    st.warning("⚠️ Please paste some content first")
                else:
                    with st.spinner("🔄 Generating summary..."):
                        st.warning("⚠️ Summarizer feature is not working right now. Coming soon!")


def search_tab():
    """Search books"""
    st.header("🔍 Search Books")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_query = st.text_input("Search", placeholder="Search by title or author...")
    
    with col2:
        search_btn = st.button("🔍 Search", use_container_width=True)
    
    if search_query or search_btn:
        response = make_request("GET", f"/api/books/search?query={search_query}")
        
        if response and response.status_code == 200:
            books = response.json()
            
            if not books:
                st.info("No books found matching your search.")
            else:
                st.write(f"Found {len(books)} book(s)")
                
                for book in books:
                    with st.expander(f"📖 {book['title']} - {book.get('author', 'Unknown')}"):
                        st.write(f"**Author:** {book.get('author', 'Unknown')}")
                        st.write(f"**Chapter:** {book.get('chapter', 'N/A')}")
                        st.write(f"**File:** {book.get('file_name', 'N/A')}")


def admin_panel():
    """Admin panel to manage users"""
    st.header("👥 Admin Panel - User Management")
    
    # Header with gradient
    st.markdown("""
    <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                padding: 20px; border-radius: 10px; margin-bottom: 20px; color: white;'>
        <h3 style='margin: 0; color: white;'>🔐 Administrator Dashboard</h3>
        <p style='margin: 5px 0 0 0; color: white;'>Manage users, roles, and access</p>
    </div>
    """, unsafe_allow_html=True)
    
    response = make_request("GET", "/api/admin/users")
    
    if response and response.status_code == 200:
        all_users = response.json()
        
        # Separate admins and regular users
        admins = [u for u in all_users if u.get('role') == 'admin']
        regular_users = [u for u in all_users if u.get('role') != 'admin']
        
        # Statistics - only count regular users
        col1, col2 = st.columns(2)
        with col1:
            st.metric("👥 Total Users", len(regular_users))
        with col2:
            total_books = sum(len(u.get('books', [])) for u in regular_users)
            st.metric("📚 Total Books", total_books)
        
        st.divider()
        
        # ADMINS SECTION
        st.subheader(f"🔑 Administrators ({len(admins)})")
        
        if not admins:
            st.info("No administrators found")
        else:
            for admin in admins:
                is_current_user = admin['id'] == st.session_state.user.get('id')
                with st.expander(f"🔑 {admin['username']} {'(You)' if is_current_user else ''} - ADMIN", expanded=False):
                    col_info, col_actions = st.columns([3, 1])
                    
                    with col_info:
                        st.markdown("#### 📋 Admin Details")
                        
                        detail_col1, detail_col2 = st.columns(2)
                        with detail_col1:
                            st.write(f"**🆔 User ID:** {admin['id']}")
                            st.write(f"**👤 Username:** {admin['username']}")
                            st.write(f"**📧 Email:** {admin['email']}")
                            st.write(f"**📛 Full Name:** {admin.get('full_name', 'N/A')}")
                        
                        with detail_col2:
                            st.write(f"**🔑 Role:** {admin.get('role', 'admin').upper()}")
                            st.write(f"**✅ Status:** {'Active' if admin.get('is_active', True) else 'Inactive'}")
                            st.write(f"**📅 Created:** {admin.get('created_at', 'N/A')[:10] if admin.get('created_at') else 'N/A'}")
                            st.write(f"**📚 Books:** {len(admin.get('books', []))} book(s)")
                    
                    with col_actions:
                        st.markdown("#### ⚙️ Actions")
                        
                        if not is_current_user:
                            if st.button("👤 Demote to User", key=f"demote_{admin['id']}", use_container_width=True, type="secondary"):
                                role_response = make_request("PUT", f"/api/admin/users/{admin['id']}/role?role=user")
                                if role_response and role_response.status_code == 200:
                                    st.success(f"Demoted {admin['username']} to user!")
                                    st.rerun()
                                else:
                                    st.error("Failed to change role")
                        else:
                            st.info("👤 Current Admin")
        
        st.divider()
        
        # REGULAR USERS SECTION
        st.subheader(f"👤 Regular Users ({len(regular_users)})")
        
        if not regular_users:
            st.info("No regular users found")
        else:
            # Search filter
            search_user = st.text_input("🔍 Search users by username or email", placeholder="Type to search...")
            
            # Filter users based on search
            if search_user:
                filtered_users = [u for u in regular_users if 
                                search_user.lower() in u['username'].lower() or 
                                search_user.lower() in u['email'].lower()]
            else:
                filtered_users = regular_users
            
            st.write(f"Showing {len(filtered_users)} user(s)")
            
            for user in filtered_users:
                with st.expander(f"👤 {user['username']} - {user['email']}", expanded=False):
                    col_info, col_actions = st.columns([3, 1])
                    
                    with col_info:
                        st.markdown("#### 📋 User Details")
                        
                        detail_col1, detail_col2 = st.columns(2)
                        with detail_col1:
                            st.write(f"**🆔 User ID:** {user['id']}")
                            st.write(f"**👤 Username:** {user['username']}")
                            st.write(f"**📧 Email:** {user['email']}")
                            st.write(f"**📛 Full Name:** {user.get('full_name', 'N/A')}")
                        
                        with detail_col2:
                            st.write(f"**🔑 Role:** {user.get('role', 'user').upper()}")
                            status = '✅ Active' if user.get('is_active', True) else '❌ Inactive'
                            st.write(f"**Status:** {status}")
                            st.write(f"**📅 Joined:** {user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A'}")
                            updated = user.get('updated_at', 'N/A')[:10] if user.get('updated_at') else 'N/A'
                            st.write(f"**🔄 Last Updated:** {updated}")
                        
                        st.markdown("---")
                        
                        # User's books
                        st.markdown("#### 📚 Uploaded Books")
                        if user.get('books'):
                            st.success(f"Total: {len(user['books'])} book(s)")
                            for idx, book in enumerate(user['books'], 1):
                                book_col1, book_col2 = st.columns([3, 1])
                                with book_col1:
                                    st.write(f"{idx}. **{book['title']}**")
                                    st.write(f"   📄 {book.get('file_name', 'N/A')} | 📅 {book.get('upload_date', 'N/A')[:10] if book.get('upload_date') else 'N/A'}")
                                with book_col2:
                                    st.write(f"🔄 {book.get('processing_status', 'pending')}")
                        else:
                            st.info("📭 No books uploaded")
                    
                    with col_actions:
                        st.markdown("#### ⚙️ Actions")
                        
                        # Promote to Admin
                        if st.button("🔑 Make Admin", key=f"promote_{user['id']}", use_container_width=True, type="primary"):
                            role_response = make_request("PUT", f"/api/admin/users/{user['id']}/role?role=admin")
                            if role_response and role_response.status_code == 200:
                                st.success(f"Promoted {user['username']} to admin!")
                                st.rerun()
                            else:
                                st.error("Failed to promote user")
                        
                        st.write("")
                        
                        # Toggle Active/Inactive (placeholder - would need backend endpoint)
                        current_status = user.get('is_active', True)
                        status_btn_label = "🚫 Deactivate" if current_status else "✅ Activate"
                        if st.button(status_btn_label, key=f"status_{user['id']}", use_container_width=True):
                            st.warning("⚠️ User status toggle coming soon!")
                        
                        st.write("")
                        
                        # View User Details
                        if st.button("📊 View Details", key=f"details_{user['id']}", use_container_width=True):
                            st.info(f"Detailed view for {user['username']} - Coming soon!")
                        
                        st.write("")
                        
                        # Delete User (placeholder - dangerous operation)
                        if st.button("🗑️ Delete User", key=f"delete_{user['id']}", use_container_width=True, type="secondary"):
                            st.error("⚠️ User deletion requires confirmation. Feature coming soon!")
    else:
        st.error("❌ Failed to load users. Please check your admin permissions.")


# Main app logic
def main():
    if 'show_register' not in st.session_state:
        st.session_state.show_register = False
    
    if not st.session_state.token:
        if st.session_state.show_register:
            register_page()
        else:
            login_page()
    else:
        # Verify token and fetch user data if not present
        if st.session_state.user is None:
            user_response = make_request("GET", "/api/auth/me")
            if user_response and user_response.status_code == 200:
                st.session_state.user = user_response.json()
            else:
                # Token invalid, reset session
                st.session_state.token = None
                st.session_state.user = None
                st.rerun()
                return
        
        dashboard_page()


if __name__ == "__main__":
    main()
