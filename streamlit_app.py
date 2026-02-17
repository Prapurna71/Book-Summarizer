"""
Book Summarizer - Streamlit App
Main entry point that uses modular UI components
"""
import streamlit as st

# Page configuration - must be first Streamlit command
st.set_page_config(
    page_title="Book Summarizer - AI Powered",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Import modular UI components
from ui.styles import apply_custom_styles
from ui.utils import init_session_state, logout
from ui.components import render_header
from ui.pages import (
    landing_page,
    login_page,
    register_page,
    dashboard_page,
    show_summary_result
)

# Apply custom styles
apply_custom_styles()

# Initialize session state
init_session_state()

# Preload models/resources to avoid first-request cold-start
from app.streamlit_components import preload_resources
preload_resources()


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
