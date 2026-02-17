"""
Utility functions for Book Summarizer UI
Contains API helpers and session management.
"""
import streamlit as st
import requests

# API Configuration
API_URL = "http://127.0.0.1:8000"


def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'token': None,
        'user': None,
        'page': 'landing',
        'dashboard_tab': 'summarize',
        'summary_result': None,
        'audio_cache': {},
        'show_update_options': False,
        'admin_view_user_id': None,
        'admin_users_cache': None,
    }
    
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def make_request(method: str, endpoint: str, **kwargs):
    """Make authenticated API request"""
    headers = kwargs.pop('headers', {})
    
    if st.session_state.token:
        headers['Authorization'] = f"Bearer {st.session_state.token}"
    
    # Use longer timeout for summarization endpoints
    default_timeout = 30
    if '/summarize' in endpoint or '/regenerate' in endpoint or '/resummarize' in endpoint:
        default_timeout = 300  # 5 minutes for summarization
    timeout = kwargs.pop('timeout', default_timeout)
    
    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            headers=headers,
            timeout=timeout,
            **kwargs
        )
        return response
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {str(e)}")
        return None


def logout():
    """Clear session and logout user"""
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.page = 'landing'
    st.session_state.dashboard_tab = 'summarize'
    st.session_state.summary_result = None
    st.session_state.admin_view_user_id = None
    st.session_state.admin_users_cache = None
    if 'audio_cache' in st.session_state:
        st.session_state.audio_cache = {}
    st.rerun()
