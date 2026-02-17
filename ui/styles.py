"""
Styles module for Book Summarizer UI
Premium Emerald Green Theme with Gradients & Animations
"""
import streamlit as st

CUSTOM_CSS = """
<style>
    /* ═══════════════════════════════════════════════════════════════
       🌿 EMERALD PROFESSIONAL THEME - Premium Design System 2026
       Green Gradients, Smooth Animations, Glass Effects
    ═══════════════════════════════════════════════════════════════ */
    
    /* Premium Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Poppins:wght@400;500;600;700;800;900&display=swap');
    
    /* 🎨 Green Design Tokens */
    :root {
        /* Backgrounds */
        --bg-base: #f0fdf4;
        --bg-surface: #ffffff;
        --bg-subtle: #ecfdf5;
        --bg-elevated: #ffffff;
        --bg-dark: #052e16;
        
        /* Glassmorphism */
        --glass-bg: rgba(255, 255, 255, 0.85);
        --glass-border: rgba(34, 197, 94, 0.2);
        --glass-shadow: 0 8px 32px rgba(34, 197, 94, 0.12);
        
        /* Brand Colors - Emerald Green */
        --brand-50: #f0fdf4;
        --brand-100: #dcfce7;
        --brand-200: #bbf7d0;
        --brand-300: #86efac;
        --brand-400: #4ade80;
        --brand-500: #22c55e;
        --brand-600: #16a34a;
        --brand-700: #15803d;
        --brand-800: #166534;
        --brand-900: #14532d;
        
        /* Secondary - Teal */
        --teal-400: #2dd4bf;
        --teal-500: #14b8a6;
        --teal-600: #0d9488;
        
        /* Accent Colors */
        --accent-lime: #84cc16;
        --accent-emerald: #10b981;
        --accent-cyan: #06b6d4;
        --accent-amber: #f59e0b;
        --accent-red: #ef4444;
        
        /* Text Colors */
        --text-primary: #052e16;
        --text-secondary: #166534;
        --text-tertiary: #15803d;
        --text-muted: #4ade80;
        --text-inverse: #ffffff;
        
        /* Border Colors */
        --border-default: #bbf7d0;
        --border-subtle: #dcfce7;
        --border-focus: #22c55e;
        --border-color: #bbf7d0;
        
        /* Gradients */
        --brand-gradient: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%);
        --brand-gradient-light: linear-gradient(135deg, #4ade80 0%, #22c55e 100%);
        --hero-gradient: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 50%, #a7f3d0 100%);
        --glass-gradient: linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(20, 184, 166, 0.05) 100%);
        --dark-gradient: linear-gradient(135deg, #052e16 0%, #14532d 50%, #166534 100%);
        
        /* Shadows */
        --shadow-xs: 0 1px 2px rgba(22, 101, 52, 0.05);
        --shadow-sm: 0 2px 8px rgba(22, 101, 52, 0.08);
        --shadow-md: 0 4px 16px rgba(22, 101, 52, 0.1);
        --shadow-lg: 0 8px 32px rgba(22, 101, 52, 0.12);
        --shadow-xl: 0 16px 48px rgba(22, 101, 52, 0.15);
        --shadow-brand: 0 8px 24px rgba(34, 197, 94, 0.3);
        --shadow-glow: 0 0 40px rgba(34, 197, 94, 0.4);
    }

    /* ═══════════════ Animations ═══════════════ */
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(34, 197, 94, 0.3); }
        50% { box-shadow: 0 0 40px rgba(34, 197, 94, 0.6); }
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
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slide-in-right {
        from {
            opacity: 0;
            transform: translateX(30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes scale-in {
        from {
            opacity: 0;
            transform: scale(0.9);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    @keyframes bounce-soft {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-5px); }
    }
    
    @keyframes rotate-slow {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    @keyframes wave {
        0%, 100% { transform: rotate(0deg); }
        25% { transform: rotate(10deg); }
        75% { transform: rotate(-10deg); }
    }

    /* ═══════════════ Base Styles ═══════════════ */
    .stApp {
        background: linear-gradient(180deg, #ffffff 0%, #f8fffe 25%, #f0fdf8 50%, #f5fef9 75%, #ffffff 100%) !important;
        background-attachment: fixed !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        min-height: 100vh;
    }
    
    /* Subtle gradient orbs - static for better performance */
    .stApp::before {
        content: '';
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 20% 30%, rgba(34, 197, 94, 0.06) 0%, transparent 40%),
                    radial-gradient(circle at 80% 70%, rgba(20, 184, 166, 0.04) 0%, transparent 40%),
                    radial-gradient(circle at 50% 50%, rgba(132, 204, 22, 0.03) 0%, transparent 50%);
        z-index: -1;
        pointer-events: none;
    }
    
    /* Hide Streamlit Defaults - AGGRESSIVE */
    #MainMenu, header[data-testid="stHeader"], footer, .stDeployButton,
    [data-testid="stDecoration"], .stDecoration, .stAppHeader,
    div[data-testid="stStatusWidget"], header {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        max-height: 0 !important;
        overflow: hidden !important;
    }
    
    /* Remove ALL top lines/bars/borders */
    html, body, .stApp, .stApp > div, .main, .block-container,
    [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    [data-testid="stMainBlockContainer"] {
        border: none !important;
        border-top: none !important;
        box-shadow: none !important;
        margin-top: 0 !important;
        padding-top: 0 !important;
    }
    
    /* Hide white block container backgrounds */
    .stApp > div > div > div > div > div[data-testid="stVerticalBlockBorderWrapper"],
    .block-container {
        background: transparent !important;
    }
    
    /* Main container padding fix */
    .main .block-container,
    .stMainBlockContainer,
    [data-testid="stMainBlockContainer"],
    .stApp .main > div:first-child {
        padding: 0 !important;
        padding-top: 0 !important;
        max-width: 100% !important;
        margin: 0 !important;
    }
    
    .stApp > .main {
        padding: 0 !important;
    }
    
    /* Scrollbar - Green Theme */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--brand-50);
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, var(--brand-400), var(--brand-500));
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, var(--brand-500), var(--brand-600));
    }

    /* ═══════════════ Buttons - Green Theme ═══════════════ */
    .stButton > button {
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 0.5rem 1rem !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        border: none !important;
        font-size: 0.875rem !important;
        letter-spacing: 0.01em !important;
    }
    
    .stButton > button[data-testid="stBaseButton-primary"],
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #22c55e 0%, #16a34a 50%, #15803d 100%) !important;
        color: white !important;
        box-shadow: 0 8px 24px rgba(34, 197, 94, 0.35) !important;
    }
    
    .stButton > button[data-testid="stBaseButton-primary"]:hover,
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 12px 36px rgba(34, 197, 94, 0.45) !important;
    }
    
    .stButton > button[data-testid="stBaseButton-secondary"],
    .stButton > button[kind="secondary"] {
        background: rgba(255, 255, 255, 0.9) !important;
        color: var(--brand-700) !important;
        border: 2px solid var(--brand-300) !important;
        backdrop-filter: blur(10px);
    }
    
    .stButton > button[data-testid="stBaseButton-secondary"]:hover,
    .stButton > button[kind="secondary"]:hover {
        background: var(--brand-50) !important;
        border-color: var(--brand-500) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(34, 197, 94, 0.2) !important;
    }
    
    /* Red Logout Button */
    .logout-btn button,
    .logout-btn .stButton > button {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
        color: white !important;
        box-shadow: 0 4px 16px rgba(239, 68, 68, 0.35) !important;
    }
    
    .logout-btn button:hover,
    .logout-btn .stButton > button:hover {
        background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 24px rgba(239, 68, 68, 0.45) !important;
    }

    /* ═══════════════ Cards - Glass Effect ═══════════════ */
    .glass-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(240, 253, 244, 0.9) 100%);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(34, 197, 94, 0.2);
        border-radius: 24px;
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(34, 197, 94, 0.1);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        animation: fade-in-up 0.6s ease-out;
    }
    
    .glass-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 50px rgba(34, 197, 94, 0.2);
        border-color: rgba(34, 197, 94, 0.4);
    }

    /* ═══════════════ Form Elements ═══════════════ */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        font-family: 'Inter', sans-serif !important;
        border-radius: 14px !important;
        border: 2px solid var(--brand-200) !important;
        padding: 0.875rem 1.25rem !important;
        font-size: 0.95rem !important;
        transition: all 0.3s ease !important;
        background: rgba(255, 255, 255, 0.9) !important;
        color: var(--text-primary) !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--brand-500) !important;
        box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.15), 0 4px 16px rgba(34, 197, 94, 0.1) !important;
        background: white !important;
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        border-radius: 14px !important;
        border: 2px solid var(--brand-200) !important;
        background: rgba(255, 255, 255, 0.9) !important;
    }
    
    .stSelectbox > div > div > div {
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    .stSelectbox [data-baseweb="select"] > div {
        background: rgba(255, 255, 255, 0.9) !important;
        border-radius: 14px !important;
        color: var(--text-primary) !important;
    }
    
    .stSelectbox [data-baseweb="select"] span {
        color: var(--text-primary) !important;
    }
    
    div[data-baseweb="popover"] {
        background: white !important;
        border: 2px solid var(--brand-200) !important;
        border-radius: 14px !important;
        box-shadow: 0 16px 48px rgba(34, 197, 94, 0.2) !important;
    }
    
    div[data-baseweb="popover"] li {
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.2s ease;
    }
    
    div[data-baseweb="popover"] li:hover {
        background: var(--brand-50) !important;
        color: var(--brand-700) !important;
    }
    
    /* Labels */
    .stTextInput > label,
    .stTextArea > label,
    .stSelectbox > label {
        font-weight: 600 !important;
        color: var(--text-primary) !important;
        font-size: 0.9rem !important;
        margin-bottom: 0.5rem !important;
    }

    /* ═══════════════ Tabs ═══════════════ */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(255, 255, 255, 0.8);
        padding: 0.5rem;
        border-radius: 16px;
        backdrop-filter: blur(10px);
        border: 1px solid var(--brand-200);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
        color: var(--text-secondary) !important;
        background: transparent !important;
        transition: all 0.3s ease !important;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: var(--brand-gradient) !important;
        color: white !important;
        box-shadow: var(--shadow-brand) !important;
    }
    
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* ═══════════════ File Uploader ═══════════════ */
    .stFileUploader > div {
        border: 2px dashed #d1d5db !important;
        border-radius: 16px !important;
        background: rgba(255, 255, 255, 0.95) !important;
        padding: 2rem !important;
        transition: all 0.3s ease !important;
    }
    
    .stFileUploader > div:hover {
        border-color: var(--brand-500) !important;
        background: rgba(255, 255, 255, 1) !important;
        transform: scale(1.01);
    }

    /* ═══════════════ Slider ═══════════════ */
    .stSlider > div > div > div {
        background: linear-gradient(90deg, #22c55e 0%, #16a34a 100%) !important;
        height: 6px !important;
        border-radius: 3px !important;
    }
    
    .stSlider > div > div > div > div {
        background: white !important;
        border: 2px solid #22c55e !important;
        box-shadow: 0 2px 6px rgba(34, 197, 94, 0.2) !important;
        width: 18px !important;
        height: 18px !important;
    }
    
    /* Slider labels */
    .stSlider label {
        font-size: 0.9rem !important;
        color: #374151 !important;
    }

    /* ═══════════════ Alerts ═══════════════ */
    .stSuccess {
        background: linear-gradient(135deg, #dcfce7, #bbf7d0) !important;
        border: 1px solid #86efac !important;
        border-radius: 14px !important;
        color: #166534 !important;
        animation: fade-in-up 0.4s ease-out;
    }
    
    .stError {
        background: linear-gradient(135deg, #fee2e2, #fecaca) !important;
        border: 1px solid #fca5a5 !important;
        border-radius: 14px !important;
        color: #991b1b !important;
        animation: fade-in-up 0.4s ease-out;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #fef3c7, #fde68a) !important;
        border: 1px solid #fcd34d !important;
        border-radius: 14px !important;
        color: #92400e !important;
    }
    
    .stInfo {
        background: linear-gradient(135deg, var(--brand-50), var(--brand-100)) !important;
        border: 1px solid var(--brand-200) !important;
        border-radius: 14px !important;
        color: var(--brand-800) !important;
    }

    /* ═══════════════ Progress Bar ═══════════════ */
    .stProgress > div > div > div {
        background: var(--brand-gradient) !important;
        border-radius: 10px !important;
        animation: shimmer 2s linear infinite;
        background-size: 200% 100%;
    }
    
    .stProgress > div > div {
        background: var(--brand-100) !important;
        border-radius: 10px !important;
    }

    /* ═══════════════ Containers ═══════════════ */
    div[data-testid="stVerticalBlock"] > div[data-testid="stContainer"] {
        border-radius: 20px;
        border: 1px solid var(--brand-200);
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
    }

    /* ═══════════════ Spinner ═══════════════ */
    .stSpinner > div {
        border-top-color: var(--brand-500) !important;
    }

    /* ═══════════════ Audio Player ═══════════════ */
    audio {
        width: 100%;
        border-radius: 14px;
        outline: none;
    }
    
    audio::-webkit-media-controls-panel {
        background: linear-gradient(135deg, var(--brand-50), var(--brand-100));
    }

    /* ═══════════════ Enhanced Loading & Skeleton States ═══════════════ */
    @keyframes skeleton-loading {
        0% { background-position: -200px 0; }
        100% { background-position: calc(200px + 100%) 0; }
    }
    
    .skeleton {
        background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
        background-size: 200px 100%;
        animation: skeleton-loading 1.5s ease-in-out infinite;
        border-radius: 8px;
    }
    
    .skeleton-text {
        height: 1rem;
        margin-bottom: 0.5rem;
        border-radius: 4px;
    }
    
    .skeleton-title {
        height: 1.5rem;
        width: 60%;
        margin-bottom: 0.75rem;
    }
    
    .skeleton-avatar {
        width: 48px;
        height: 48px;
        border-radius: 50%;
    }

    /* ═══════════════ Smooth Page Transitions ═══════════════ */
    .page-transition {
        animation: fade-in-up 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .slide-in-left {
        animation: slide-in-left 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    @keyframes slide-in-left {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .stagger-1 { animation-delay: 0.1s; }
    .stagger-2 { animation-delay: 0.2s; }
    .stagger-3 { animation-delay: 0.3s; }
    .stagger-4 { animation-delay: 0.4s; }

    /* ═══════════════ Enhanced Empty States ═══════════════ */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, rgba(255,255,255,0.9), rgba(240,253,244,0.85));
        border-radius: 20px;
        border: 2px dashed var(--brand-300);
        animation: fade-in-up 0.5s ease-out;
    }
    
    .empty-state-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        animation: bounce-soft 2s ease infinite;
    }
    
    .empty-state-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    
    .empty-state-text {
        color: var(--text-secondary);
        font-size: 1rem;
        max-width: 400px;
        margin: 0 auto;
    }

    /* ═══════════════ Enhanced Card Styles ═══════════════ */
    .card-elevated {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(34, 197, 94, 0.08);
        border: 1px solid var(--brand-100);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .card-elevated:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(34, 197, 94, 0.15);
        border-color: var(--brand-300);
    }
    
    .card-interactive {
        cursor: pointer;
    }
    
    .card-interactive:hover {
        transform: translateY(-6px) scale(1.01);
    }
    
    .card-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid var(--brand-100);
    }
    
    .card-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text-primary);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* ═══════════════ Micro-interactions ═══════════════ */
    .ripple {
        position: relative;
        overflow: hidden;
    }
    
    .ripple::after {
        content: '';
        position: absolute;
        width: 100%;
        height: 100%;
        top: 0;
        left: 0;
        pointer-events: none;
        background-image: radial-gradient(circle, rgba(34, 197, 94, 0.2) 10%, transparent 10.01%);
        background-repeat: no-repeat;
        background-position: 50%;
        transform: scale(10, 10);
        opacity: 0;
        transition: transform 0.5s, opacity 1s;
    }
    
    .ripple:active::after {
        transform: scale(0, 0);
        opacity: 0.3;
        transition: 0s;
    }

    /* ═══════════════ Badge & Tag Styles ═══════════════ */
    .badge {
        display: inline-flex;
        align-items: center;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.02em;
    }
    
    .badge-success {
        background: linear-gradient(135deg, #dcfce7, #bbf7d0);
        color: #166534;
    }
    
    .badge-warning {
        background: linear-gradient(135deg, #fef3c7, #fde68a);
        color: #92400e;
    }
    
    .badge-info {
        background: linear-gradient(135deg, #dbeafe, #bfdbfe);
        color: #1e40af;
    }
    
    .badge-error {
        background: linear-gradient(135deg, #fee2e2, #fecaca);
        color: #991b1b;
    }

    /* ═══════════════ Tooltip Styles ═══════════════ */
    .tooltip-wrapper {
        position: relative;
        display: inline-block;
    }
    
    .tooltip-wrapper .tooltip-content {
        visibility: hidden;
        opacity: 0;
        position: absolute;
        bottom: 125%;
        left: 50%;
        transform: translateX(-50%);
        background: var(--bg-dark);
        color: white;
        padding: 0.5rem 0.75rem;
        border-radius: 8px;
        font-size: 0.8rem;
        white-space: nowrap;
        transition: all 0.2s ease;
        z-index: 100;
    }
    
    .tooltip-wrapper:hover .tooltip-content {
        visibility: visible;
        opacity: 1;
    }

    /* ═══════════════ Responsive Design ═══════════════ */
    @media (max-width: 768px) {
        .stApp .main .block-container {
            padding: 0.5rem 1rem !important;
        }
        
        .stButton > button {
            padding: 0.75rem 1.25rem !important;
            font-size: 0.9rem !important;
        }
        
        .glass-card {
            padding: 1.25rem;
            border-radius: 16px;
        }
        
        .stTabs [data-baseweb="tab"] {
            padding: 0.5rem 1rem !important;
        }
        
        .feature-premium, .step-premium, .testimonial-premium {
            margin: 0.25rem auto !important;
        }
    }
    
    @media (max-width: 480px) {
        .nav-brand-text {
            font-size: 1.1rem !important;
        }
        
        .hero-title-premium {
            font-size: 2rem !important;
        }
        
        .hero-desc {
            font-size: 1rem !important;
        }
        
        .stat-item-premium {
            min-width: 80px;
            padding: 0.6rem 0.5rem;
        }
        
        .stat-number {
            font-size: 1.25rem !important;
        }
    }

    /* ═══════════════ Focus States for Accessibility ═══════════════ */
    .stButton > button:focus-visible,
    .stTextInput > div > div > input:focus-visible,
    .stSelectbox > div > div:focus-visible {
        outline: 3px solid var(--brand-400) !important;
        outline-offset: 2px !important;
    }

    /* ═══════════════ Notification Toast ═══════════════ */
    .toast-notification {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        padding: 1rem 1.5rem;
        background: white;
        border-radius: 12px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.15);
        border-left: 4px solid var(--brand-500);
        animation: slide-in-right 0.4s ease-out;
        z-index: 1000;
    }

    /* ═══════════════ Dividers ═══════════════ */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--brand-200), transparent);
        margin: 1.5rem 0;
    }
    
    .divider-vertical {
        width: 1px;
        background: linear-gradient(180deg, transparent, var(--brand-200), transparent);
        margin: 0 1rem;
    }

</style>
"""

def apply_custom_styles():
    """Apply custom CSS styles to the Streamlit app"""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
