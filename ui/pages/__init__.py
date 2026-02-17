# UI Pages Module
# Contains all page-level components for the app

from .landing import landing_page
from .auth import login_page, register_page
from .dashboard import dashboard_page, summarize_tab, show_summary_result, documents_tab, profile_tab
from .admin import admin_tab, show_user_profile_page

__all__ = [
    'landing_page',
    'login_page',
    'register_page', 
    'dashboard_page',
    'summarize_tab',
    'show_summary_result',
    'documents_tab',
    'profile_tab',
    'admin_tab',
    'show_user_profile_page',
]
