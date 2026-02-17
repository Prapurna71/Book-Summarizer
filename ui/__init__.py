# UI Module for Book Summarizer
# This module contains all UI-related code organized for easier maintenance

from .styles import apply_custom_styles, CUSTOM_CSS
from .utils import make_request, logout, init_session_state, API_URL
from .components import render_header, render_nav_bar, render_user_avatar, render_stat_card, render_feature_card

__all__ = [
    'apply_custom_styles',
    'CUSTOM_CSS',
    'make_request', 
    'logout',
    'init_session_state',
    'API_URL',
    'render_header',
    'render_nav_bar',
    'render_user_avatar',
    'render_stat_card',
    'render_feature_card',
]
