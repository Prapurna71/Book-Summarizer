"""
Reusable UI Components for Book Summarizer
Contains header, navigation, cards, and other reusable elements.
"""
import streamlit as st


def render_header(logged_in: bool = False):
    """Render the navigation header"""
    nav_content = """
    <nav class="nav-container">
        <div class="brand">
            <div class="brand-icon">📚</div>
            <div class="brand-name">Book Summarizer</div>
        </div>
    </nav>
    """
    st.markdown(nav_content, unsafe_allow_html=True)


def render_nav_bar(items: list, current: str = None):
    """Render navigation buttons
    
    Args:
        items: List of tuples (label, key)
        current: Currently active item key
    """
    cols = st.columns(len(items), gap="small")
    for i, (label, key) in enumerate(items):
        with cols[i]:
            btn_type = "primary" if key == current else "secondary"
            if st.button(label, key=f"nav_{key}", use_container_width=True, type=btn_type):
                return key
    return None


def render_user_avatar(name: str, size: int = 120):
    """Render a user avatar with initials
    
    Args:
        name: User's full name
        size: Avatar size in pixels
    """
    initial = name[0].upper() if name else 'U'
    st.markdown(f"""
    <div style="width: {size}px; height: {size}px; background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 50%, #c084fc 100%); 
                border-radius: 50%; display: flex; align-items: center; justify-content: center; 
                margin: 0 auto; font-size: {size // 3}px; color: white; font-weight: 900; 
                box-shadow: 0 12px 36px rgba(139, 92, 246, 0.45); text-shadow: 0 3px 6px rgba(0,0,0,0.2);">
        {initial}
    </div>
    """, unsafe_allow_html=True)


def render_stat_card(value: str, label: str, bg_color: str = "var(--pastel-lavender)", 
                     text_color: str = "#6d28d9"):
    """Render a statistics card
    
    Args:
        value: The stat value to display
        label: Label for the stat
        bg_color: Background color CSS value
        text_color: Text color for the value
    """
    st.markdown(f"""
    <div style="background: {bg_color}; padding: 1rem; border-radius: 12px; text-align: center; 
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);">
        <div style="font-size: 1.5rem; font-weight: 900; color: {text_color};">{value}</div>
        <div style="font-size: 0.75rem; color: var(--text-secondary); font-weight: 600; 
                    text-transform: uppercase;">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_feature_card(icon: str, title: str, description: str):
    """Render a feature card
    
    Args:
        icon: Emoji icon for the feature
        title: Feature title
        description: Feature description
    """
    st.markdown(f"""
    <div class="feature-card">
        <div style="font-size: 2.5rem; margin-bottom: 1rem;">{icon}</div>
        <h3 style="font-family: 'Outfit', sans-serif; font-size: 1.25rem; font-weight: 700; 
                   color: var(--text-primary); margin-bottom: 0.5rem;">{title}</h3>
        <p style="color: var(--text-secondary); font-size: 0.95rem; line-height: 1.6;">{description}</p>
    </div>
    """, unsafe_allow_html=True)
