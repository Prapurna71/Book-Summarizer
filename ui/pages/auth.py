"""
Authentication Pages for Book Summarizer
Contains login and registration pages.
"""
import streamlit as st

from ..utils import make_request


def login_page():
    """Sleek Modern Login Page with Enhanced UX"""
    
    # Inject clean styles for centered form and hide header
    st.markdown("""
    <style>
        /* HIDE TOP WHITE BAR */
        header, header[data-testid="stHeader"], .stAppHeader,
        [data-testid="stDecoration"], .stDecoration,
        [data-testid="stStatusWidget"], .stApp > header,
        div[data-testid="stToolbar"], div[data-testid="stDecoration"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        .stApp .main .block-container { padding-top: 0.25rem !important; max-width: 100% !important; }
        /* Enhanced form styling */
        [data-testid="stForm"] {
            max-width: 420px !important;
            min-width: 320px !important;
            margin: 0 auto !important;
            padding: 1.25rem 1.25rem !important;
            background: rgba(255, 255, 255, 0.98) !important;
            backdrop-filter: blur(20px) !important;
            border-radius: 20px !important;
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.1) !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
        }
        /* Force column to have proper width */
        [data-testid="stHorizontalBlock"] > div {
            min-width: 0 !important;
        }
        [data-testid="stForm"] .stButton > button {
            margin-bottom: 0.25rem !important;
            padding: 0.7rem 1rem !important;
            font-size: 0.95rem !important;
            border-radius: 12px !important;
        }
        [data-testid="stTextInput"] input {
            padding: 0.6rem 0.9rem !important;
            font-size: 0.9rem !important;
            border-radius: 10px !important;
        }
        /* Reduce gaps between inputs */
        [data-testid="stTextInput"] {
            margin-bottom: 0.1rem !important;
        }
        [data-testid="stTextInput"] label {
            margin-bottom: 0.1rem !important;
        }
        /* Animated background */
        .auth-container {
            animation: fade-in-up 0.4s ease-out;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Back button with better styling
    col_back, col_spacer = st.columns([1, 7])
    with col_back:
        if st.button("← Back", key="login_back", type="secondary"):
            st.session_state.page = 'landing'
            st.rerun()
    
    st.markdown("""
    <div class="auth-container page-transition" style="text-align: center; padding: 0.25rem 0 0.25rem;">
        <div style="display: inline-flex; align-items: center; justify-content: center; width: 50px; height: 50px;
             background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%); border-radius: 14px; margin-bottom: 0.4rem;
             box-shadow: 0 8px 24px rgba(34, 197, 94, 0.25);">
            <span style="font-size: 1.5rem;">👋</span>
        </div>
        <h1 style="font-family: 'Poppins', sans-serif; font-size: 1.75rem; font-weight: 800; 
             color: #1f2937; margin-bottom: 0.1rem;">
            Welcome Back
        </h1>
        <p style="color: #6b7280; font-size: 0.85rem; margin-top: 0.1rem;">
            Sign in to continue
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2.5, 1])
    
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)
            
            submitted = st.form_submit_button("Sign In →", use_container_width=True, type="primary")
            
            if submitted:
                if username and password:
                    response = make_request(
                        "POST",
                        "/api/auth/login",
                        data={"username": username, "password": password}
                    )
                    
                    if response and response.status_code == 200:
                        data = response.json()
                        token = data.get('access_token')
                        st.session_state.token = token
                        
                        # Fetch user info with the new token
                        user_response = make_request("GET", "/api/auth/me")
                        if user_response and user_response.status_code == 200:
                            st.session_state.user = user_response.json()
                        else:
                            # Fallback: create minimal user object from username
                            st.session_state.user = {"username": username, "role": "user"}
                        
                        # Set dashboard tab based on role - admin goes to admin dashboard
                        if st.session_state.user.get('role') == 'admin':
                            st.session_state.dashboard_tab = 'admin'
                        else:
                            st.session_state.dashboard_tab = 'summarize'
                        
                        st.session_state.page = 'dashboard'
                        st.success("✨ Login successful! Redirecting...")
                        st.rerun()
                    else:
                        error_msg = "Invalid credentials"
                        if response:
                            try:
                                error_msg = response.json().get('detail', error_msg)
                            except:
                                pass
                        st.error(f"❌ {error_msg}")
                else:
                    st.warning("⚠️ Please fill in all fields")
        
        # Register link with enhanced styling
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; padding: 0.75rem; background: #fafafa; border-radius: 12px;
             border: 1px solid #e5e7eb; max-width: 420px; margin: 0 auto;">
            <p style="color: #6b7280; margin-bottom: 0; font-size: 0.9rem;">
                Don't have an account?
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<div style='max-width: 420px; margin: 0.5rem auto 0;'>", unsafe_allow_html=True)
        if st.button("Create Account →", use_container_width=True, key="goto_register"):
            st.session_state.page = 'register'
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


def register_page():
    """Sleek Modern Registration Page with Enhanced UX"""
    
    # Inject clean styles for centered form and hide header
    st.markdown("""
    <style>
        /* HIDE TOP WHITE BAR */
        header, header[data-testid="stHeader"], .stAppHeader,
        [data-testid="stDecoration"], .stDecoration,
        [data-testid="stStatusWidget"], .stApp > header,
        div[data-testid="stToolbar"], div[data-testid="stDecoration"] {
            display: none !important;
            visibility: hidden !important;
            height: 0 !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }
        .stApp .main .block-container { padding-top: 0.25rem !important; max-width: 100% !important; }
        /* Enhanced form styling */
        [data-testid="stForm"] {
            max-width: 580px !important;
            min-width: 480px !important;
            margin: 0 auto !important;
            padding: 1.5rem 1.5rem !important;
            background: rgba(255, 255, 255, 0.98) !important;
            backdrop-filter: blur(20px) !important;
            border-radius: 20px !important;
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.1) !important;
            border: 1px solid rgba(0, 0, 0, 0.08) !important;
        }
        /* Force column to have proper width */
        [data-testid="stHorizontalBlock"] > div {
            min-width: 0 !important;
        }
        [data-testid="stForm"] .stButton > button {
            margin-bottom: 0.5rem !important;
            padding: 0.75rem 1.25rem !important;
            font-size: 0.95rem !important;
            border-radius: 12px !important;
        }
        [data-testid="stTextInput"] input {
            padding: 0.7rem 1rem !important;
            font-size: 0.95rem !important;
            border-radius: 10px !important;
            width: 100% !important;
        }
        /* Reduce gaps between inputs */
        [data-testid="stTextInput"] {
            margin-bottom: 0.15rem !important;
        }
        [data-testid="stTextInput"] label {
            margin-bottom: 0.15rem !important;
            font-size: 0.85rem !important;
        }
        .stCheckbox {
            margin-top: 0.25rem !important;
            margin-bottom: 0.25rem !important;
        }
        /* Animated background */
        .auth-container {
            animation: fade-in-up 0.4s ease-out;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Back button
    col_back, col_spacer = st.columns([1, 7])
    with col_back:
        if st.button("← Back", key="register_back", type="secondary"):
            st.session_state.page = 'landing'
            st.rerun()
    
    st.markdown("""
    <div class="auth-container page-transition" style="text-align: center; padding: 0.2rem 0 0.15rem;">
        <div style="display: inline-flex; align-items: center; justify-content: center; width: 46px; height: 46px;
             background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%); border-radius: 12px; margin-bottom: 0.3rem;
             box-shadow: 0 6px 20px rgba(34, 197, 94, 0.2);">
            <span style="font-size: 1.25rem;">📝</span>
        </div>
        <h1 style="font-family: 'Poppins', sans-serif; font-size: 1.5rem; font-weight: 800; 
             color: #1f2937; margin-bottom: 0.1rem;">
            Create Account
        </h1>
        <p style="color: #6b7280; font-size: 0.8rem; margin-top: 0.05rem;">
            Join and start summarizing today
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([0.5, 4, 0.5])
    
    with col2:
        with st.form("register_form"):
            # Required fields header
            st.markdown("""
            <p style="font-size: 0.85rem; color: #374151; font-weight: 700; margin-bottom: 0.75rem; padding-bottom: 0.5rem; border-bottom: 1px solid #e5e7eb;">
                📋 Required Information
            </p>
            """, unsafe_allow_html=True)
            
            username = st.text_input("Username *", placeholder="Choose a username")
            email = st.text_input("Email *", placeholder="your@email.com")
            
            col_c, col_d = st.columns(2)
            with col_c:
                password = st.text_input("Password *", type="password", placeholder="Min. 6 characters")
            with col_d:
                confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Confirm password")
            
            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            
            # Optional fields header
            st.markdown("""
            <p style="font-size: 0.85rem; color: #374151; font-weight: 700; margin-bottom: 0.75rem; padding-bottom: 0.5rem; border-bottom: 1px solid #e5e7eb;">
                👤 Optional Details
            </p>
            """, unsafe_allow_html=True)
            
            full_name = st.text_input("Full Name", placeholder="Your full name")
            
            col_e, col_f = st.columns(2)
            with col_e:
                phone = st.text_input("Phone", placeholder="+1-555-123-4567")
            with col_f:
                place = st.text_input("Location", placeholder="Your location")
            
            pincode = st.text_input("Pincode/ZIP", placeholder="Postal code")
            
            st.markdown("<div style='height: 0.25rem;'></div>", unsafe_allow_html=True)
            
            is_admin = st.checkbox("🔐 Register as admin (requires secret key)")
            secret_key = None
            if is_admin:
                secret_key = st.text_input("Admin Secret Key", type="password", placeholder="Enter admin secret key")
            
            st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
            
            submitted = st.form_submit_button("Create Account →", use_container_width=True, type="primary")
            
            if submitted:
                if username and email and password and confirm_password:
                    if password != confirm_password:
                        st.error("❌ Passwords do not match")
                    elif len(password) < 6:
                        st.error("❌ Password must be at least 6 characters")
                    elif is_admin and not secret_key:
                        st.error("❌ Admin registration requires a secret key")
                    else:
                        payload = {
                            "username": username,
                            "email": email,
                            "password": password,
                            "full_name": full_name or username,
                            "phone": phone or None,
                            "city": place or None,
                            "pincode": pincode or None,
                            "role": "admin" if is_admin else "user"
                        }
                        if secret_key:
                            payload['secret_key'] = secret_key
                        
                        response = make_request("POST", "/api/auth/register", json=payload)
                        
                        if response and response.status_code == 201:
                            st.success("✨ Account created successfully! Redirecting to login...")
                            st.session_state.page = 'login'
                            st.rerun()
                        else:
                            error_msg = "Registration failed"
                            if response:
                                try:
                                    error_msg = response.json().get('detail', error_msg)
                                except:
                                    pass
                            st.error(f"❌ {error_msg}")
                else:
                    st.warning("⚠️ Please fill in all required fields")
        
        # Login link with enhanced styling
        st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; padding: 0.75rem; background: #fafafa; border-radius: 12px;
             border: 1px solid #e5e7eb; max-width: 480px; margin: 0 auto;">
            <p style="color: #6b7280; margin-bottom: 0; font-size: 0.85rem;">
                Already have an account?
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<div style='max-width: 480px; margin: 0.5rem auto 0;'>", unsafe_allow_html=True)
        if st.button("Sign In →", use_container_width=True, key="goto_login"):
            st.session_state.page = 'login'
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
