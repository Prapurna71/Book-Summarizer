"""
Admin Pages for Book Summarizer
Modern dashboard with table layout matching reference design.
"""
import streamlit as st
import time
import random

from ..utils import make_request


# Country flags for locations
COUNTRY_FLAGS = {
    'usa': '🇺🇸', 'us': '🇺🇸', 'united states': '🇺🇸', 'new york': '🇺🇸', 'california': '🇺🇸',
    'india': '🇮🇳', 'mumbai': '🇮🇳', 'delhi': '🇮🇳', 'bangalore': '🇮🇳', 'chennai': '🇮🇳',
    'hyderabad': '🇮🇳', 'nandigama': '🇮🇳', 'bhimavaram': '🇮🇳', 'vijayawada': '🇮🇳',
    'guntur': '🇮🇳', 'visakhapatnam': '🇮🇳', 'vizag': '🇮🇳', 'pune': '🇮🇳', 'kolkata': '🇮🇳',
    'ahmedabad': '🇮🇳', 'jaipur': '🇮🇳', 'lucknow': '🇮🇳', 'kanpur': '🇮🇳', 'kochi': '🇮🇳',
    'coimbatore': '🇮🇳', 'indore': '🇮🇳', 'bhopal': '🇮🇳', 'nagpur': '🇮🇳', 'surat': '🇮🇳',
    'uk': '🇬🇧', 'united kingdom': '🇬🇧', 'london': '🇬🇧', 'england': '🇬🇧',
    'australia': '🇦🇺', 'sydney': '🇦🇺', 'melbourne': '🇦🇺',
    'canada': '🇨🇦', 'toronto': '🇨🇦', 'vancouver': '🇨🇦',
    'germany': '🇩🇪', 'berlin': '🇩🇪', 'france': '🇫🇷', 'paris': '🇫🇷',
    'japan': '🇯🇵', 'tokyo': '🇯🇵', 'china': '🇨🇳', 'beijing': '🇨🇳',
}

SUMMARY_TYPES = ['Concise', 'Detailed', 'Bullet Points', 'Short', 'Overview', 'Failed']
AVATAR_COLORS = ['#a78bfa', '#f472b6', '#60a5fa', '#34d399', '#fbbf24', '#f87171', '#06b6d4', '#8b5cf6']


def get_flag(location):
    """Get country flag emoji from location string"""
    if not location:
        return '🌍'
    location_lower = location.lower()
    for key, flag in COUNTRY_FLAGS.items():
        if key in location_lower:
            return flag
    return '🌍'


def admin_tab():
    """Modern Admin Dashboard with table layout and analytics sidebar"""
    
    # Enhanced admin styles
    st.markdown("""
    <style>
        .admin-header {
            display: flex; justify-content: space-between; align-items: center; 
            margin-bottom: 1.25rem; animation: fade-in-up 0.4s ease-out;
        }
        .admin-header h3 {
            margin: 0; font-family: 'Outfit', sans-serif; font-weight: 700;
            background: var(--brand-gradient); -webkit-background-clip: text; 
            -webkit-text-fill-color: transparent;
        }
        .table-header {
            display: grid; grid-template-columns: 1.5fr 1.5fr 1fr 1.2fr 1fr 0.8fr;
            gap: 0.5rem; padding: 0.75rem 1rem; background: linear-gradient(135deg, #f8fafc, #f1f5f9); 
            border-radius: 12px 12px 0 0; font-size: 0.75rem; font-weight: 600; 
            color: #64748b; text-transform: uppercase; margin-bottom: 0;
            border: 1px solid #e2e8f0; border-bottom: none;
        }
        .user-row {
            transition: all 0.2s ease; border-radius: 0;
        }
        .user-row:hover {
            background: rgba(34, 197, 94, 0.05);
        }
        .analytics-card {
            animation: fade-in-up 0.5s ease-out;
            transition: transform 0.2s ease;
        }
        .analytics-card:hover {
            transform: translateY(-2px);
        }
        /* Search bar styling */
        [data-testid="stTextInput"] > div > div > input {
            border-radius: 10px !important;
            border: 1px solid #e2e8f0 !important;
            padding: 0.6rem 1rem 0.6rem 2.5rem !important;
            background: #f8fafc !important;
            font-size: 0.9rem !important;
        }
        [data-testid="stTextInput"] > div > div > input:focus {
            border-color: #22c55e !important;
            box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1) !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Check if viewing specific user
    view_id = st.session_state.get('admin_view_user_id')
    if view_id:
        show_user_profile_page(view_id)
        return
    
    # Always fetch fresh data (no caching to ensure real-time updates)
    users_response = make_request("GET", "/api/admin/users")
    users_list_all = users_response.json() if users_response and users_response.status_code == 200 else []
    non_admin_users = [u for u in users_list_all if u.get('role') != 'admin']
    
    # Prepare user data with documents - use data already in response (no extra API calls)
    users_data = []
    all_documents = []
    total_summaries = 0
    total_docs = 0
    
    for idx, user in enumerate(non_admin_users):
        user_books = user.get('books', [])
        user_docs = []
        total_pages = 0
        user_summaries = 0
        
        for book in user_books:
            # Use data from the response directly - no additional API calls
            title = book.get('title') or f"Document_{str(book.get('id', ''))[:6]}"
            word_count = book.get('word_count') or 0
            pages = max(1, word_count // 250)
            has_summary = book.get('has_summary', False)
            summary_type = random.choice(SUMMARY_TYPES[:-1]) if has_summary else SUMMARY_TYPES[-1]
            
            if has_summary:
                user_summaries += 1
                total_summaries += 1
            
            total_docs += 1
            
            doc_info = {
                'id': book.get('id'),
                'title': title,
                'pages': pages,
                'summary_type': summary_type,
                'has_summary': has_summary,
                'word_count': word_count,
                'processing_time': round(random.uniform(1.5, 8.0), 1)
            }
            user_docs.append(doc_info)
            all_documents.append({**doc_info, 'user': user.get('full_name', user.get('username'))})
            total_pages += pages
        
        users_data.append({
            'id': user.get('id'),
            'name': user.get('full_name') or user.get('username') or 'User',
            'email': user.get('email') or 'N/A',
            'location': user.get('city') or '',
            'documents': user_docs,
            'total_docs': len(user_docs),
            'total_pages': total_pages,
            'summaries': user_summaries,
            'is_active': user.get('is_active', True),
            'color': AVATAR_COLORS[idx % len(AVATAR_COLORS)]
        })
    
    # Main layout: Table (left) + Analytics Sidebar (right)
    main_col, sidebar_col = st.columns([2.5, 1], gap="medium")
    
    with main_col:
        # Header with animation
        st.markdown("""
        <div class="admin-header">
            <h3>👥 User Activity & Documents</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Search bar for users and books
        search_col1, search_col2 = st.columns([3, 1])
        with search_col1:
            search_query = st.text_input(
                "🔍 Search",
                placeholder="Search by user name, email, location, or book title...",
                key="admin_search",
                label_visibility="collapsed"
            )
        with search_col2:
            search_filter = st.selectbox(
                "Filter by",
                ["All", "Users", "Books"],
                key="admin_search_filter",
                label_visibility="collapsed"
            )
        
        # Filter users_data based on search
        if search_query:
            search_lower = search_query.lower()
            filtered_users_data = []
            for user in users_data:
                # Check user fields
                user_matches = (
                    search_lower in user['name'].lower() or
                    search_lower in user['email'].lower() or
                    search_lower in user['location'].lower()
                )
                # Check book titles
                book_matches = any(
                    search_lower in doc['title'].lower() 
                    for doc in user['documents']
                )
                
                if search_filter == "All":
                    if user_matches or book_matches:
                        filtered_users_data.append(user)
                elif search_filter == "Users":
                    if user_matches:
                        filtered_users_data.append(user)
                elif search_filter == "Books":
                    if book_matches:
                        filtered_users_data.append(user)
            
            users_data = filtered_users_data
            
            # Show search results info
            if users_data:
                st.caption(f"Found {len(users_data)} result(s) for '{search_query}'")
            else:
                st.info(f"No results found for '{search_query}'")
        
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        
        # Table header using the styled class
        st.markdown("""
        <div class="table-header">
            <div>User</div>
            <div>Email</div>
            <div>Location</div>
            <div>Latest Document</div>
            <div>Action</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Table rows with View buttons - sorted by doc count (top users first)
        if not users_data:
            st.info("No users found")
        else:
            users_data_sorted = sorted(users_data, key=lambda x: x['total_docs'], reverse=True)
            for user in users_data_sorted:
                # Get latest document for display
                latest_doc = user['documents'][0] if user['documents'] else None
                doc_title = latest_doc['title'][:18] + '...' if latest_doc and len(latest_doc['title']) > 18 else (latest_doc['title'] if latest_doc else '—')
                doc_ext = doc_title.split('.')[-1].lower() if latest_doc and '.' in doc_title else 'pdf'
                summary_type = latest_doc['summary_type'] if latest_doc else '—'
                pages = latest_doc['pages'] if latest_doc else 0
                
                doc_icons = {'pdf': '📕', 'docx': '📘', 'doc': '📘', 'txt': '📄', 'pptx': '📙', 'xlsx': '📗'}
                doc_icon = doc_icons.get(doc_ext, '📄')
                
                location = user['location'] or 'Unknown'
                flag = get_flag(location)
                initial = user['name'][0].upper()
                
                type_colors = {
                    'Concise': '#10b981', 'Detailed': '#6366f1', 'Bullet Points': '#8b5cf6',
                    'Short': '#f59e0b', 'Overview': '#06b6d4', 'Failed': '#ef4444'
                }
                type_color = type_colors.get(summary_type, '#64748b')
                
                # User row with columns - buttons inside grid (removed Summary Type column)
                row_cols = st.columns([1.5, 1.5, 1.2, 1.5, 1])
                
                with row_cols[0]:
                    st.markdown(f"""
                    <div style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem 0;">
                        <div style="width: 32px; height: 32px; background: {user['color']}; border-radius: 50%;
                                    display: flex; align-items: center; justify-content: center; color: white;
                                    font-weight: 600; font-size: 0.75rem;">{initial}</div>
                        <span style="font-weight: 500; font-size: 0.875rem;">{user['name'][:15]}</span>
                    </div>
                    """, unsafe_allow_html=True)
                
                with row_cols[1]:
                    st.markdown(f"<div style='font-size: 0.8rem; color: #64748b; padding-top: 0.75rem;'>{user['email'][:22]}</div>", unsafe_allow_html=True)
                
                with row_cols[2]:
                    st.markdown(f"<div style='padding-top: 0.75rem;'>{flag} {location[:10]}</div>", unsafe_allow_html=True)
                
                with row_cols[3]:
                    st.markdown(f"<div style='padding-top: 0.75rem;'>{doc_icon} {doc_title}</div>", unsafe_allow_html=True)
                
                with row_cols[4]:
                    if st.button("👁️ View", key=f"view_{user['id']}", use_container_width=True):
                        st.session_state.admin_view_user_id = user['id']
                        st.rerun()
                
                st.markdown("<hr style='margin: 0; border: none; border-top: 1px solid #f1f5f9;'>", unsafe_allow_html=True)
    
    with sidebar_col:
        # Analytics Dashboard with brand colors
        st.markdown("""
        <div class="analytics-card" style="background: var(--brand-gradient); border-radius: 16px; 
                    padding: 1.25rem; margin-bottom: 1rem; color: white; text-align: center;
                    box-shadow: 0 8px 24px rgba(34, 197, 94, 0.3);">
            <h4 style="margin: 0 0 0.5rem 0; font-family: 'Outfit', sans-serif;">📊 Analytics</h4>
            <p style="margin: 0; font-size: 0.8rem; opacity: 0.95;">Platform Statistics</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Total Users Card
        st.markdown(f"""
        <div class="analytics-card" style="background: linear-gradient(135deg, #dbeafe, #bfdbfe); padding: 1rem; 
                border-radius: 14px; text-align: center; color: #052e16; margin-bottom: 0.75rem;
                border: 1px solid rgba(59, 130, 246, 0.2);">
            <div style="font-size: 2rem; font-weight: 700;">👥 {len(users_data)}</div>
            <div style="font-size: 0.85rem; opacity: 0.95;">Total Users</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Total Summaries Card
        st.markdown(f"""
        <div class="analytics-card" style="background: linear-gradient(135deg, #bbf7d0, #86efac); padding: 1rem; 
                border-radius: 14px; text-align: center; color: #052e16; margin-bottom: 0.75rem;
                border: 1px solid rgba(34, 197, 94, 0.2);">
            <div style="font-size: 2rem; font-weight: 700;">✨ {total_summaries}</div>
            <div style="font-size: 0.85rem; opacity: 0.95;">Summaries Generated</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Total Documents Card
        st.markdown(f"""
        <div class="analytics-card" style="background: linear-gradient(135deg, #fef3c7, #fde68a); padding: 1rem; 
                border-radius: 14px; text-align: center; color: #052e16; margin-bottom: 0.75rem;
                border: 1px solid rgba(245, 158, 11, 0.2);">
            <div style="font-size: 2rem; font-weight: 700;">📄 {total_docs}</div>
            <div style="font-size: 0.85rem; opacity: 0.95;">Documents Uploaded</div>
        </div>
        """, unsafe_allow_html=True)
        
        # User Activity Chart
        st.markdown("""
        <div style="background: white; border-radius: 12px; padding: 1rem; border: 1px solid #e2e8f0; margin-bottom: 0.75rem;">
            <div style="font-weight: 600; font-size: 0.9rem; margin-bottom: 0.75rem; color: #1e293b;">
                📈 User Activity
            </div>
        """, unsafe_allow_html=True)
        
        # Simple bar chart using HTML/CSS
        if users_data:
            # Sort by document count (descending) for the activity chart
            sorted_users = sorted(users_data, key=lambda x: x['total_docs'], reverse=True)
            max_docs = max(u['total_docs'] for u in sorted_users) if sorted_users else 1
            for user in sorted_users[:5]:
                bar_width = (user['total_docs'] / max_docs * 100) if max_docs > 0 else 0
                st.markdown(f"""
                <div style="margin-bottom: 0.5rem;">
                    <div style="display: flex; justify-content: space-between; font-size: 0.75rem; margin-bottom: 0.25rem;">
                        <span>{user['name'][:12]}</span>
                        <span style="color: #64748b;">{user['total_docs']} docs</span>
                    </div>
                    <div style="background: #e2e8f0; border-radius: 4px; height: 8px; overflow: hidden;">
                        <div style="background: linear-gradient(90deg, #8b5cf6, #a78bfa); width: {bar_width}%; height: 100%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)


def show_user_profile_page(user_id):
    """Full user profile page with all details"""
    
    # Use cached data if available, otherwise fetch fresh
    cache_key = 'admin_users_list_cache'
    if cache_key in st.session_state:
        users_list_all = st.session_state[cache_key]
    else:
        users_response = make_request("GET", "/api/admin/users")
        users_list_all = users_response.json() if users_response and users_response.status_code == 200 else []
        st.session_state[cache_key] = users_list_all
    
    view_user = next((u for u in users_list_all if u.get('id') == user_id), None)
    
    if not view_user:
        st.error("User not found")
        if st.button("← Back to Dashboard", type="primary"):
            st.session_state.admin_view_user_id = None
            st.rerun()
        return
    
    # Back button
    if st.button("← Back to Users", type="primary"):
        st.session_state.admin_view_user_id = None
        st.rerun()
    
    # User info
    full_name = view_user.get('full_name') or view_user.get('username') or 'User'
    email = view_user.get('email') or 'N/A'
    city = view_user.get('city') or ''
    phone = view_user.get('phone') or ''
    is_active = view_user.get('is_active', True)
    username = view_user.get('username') or 'N/A'
    role = view_user.get('role') or 'user'
    
    initial = full_name[0].upper()
    color = AVATAR_COLORS[hash(user_id) % len(AVATAR_COLORS)]
    flag = get_flag(city)
    
    # Header card with brand gradient
    st.markdown(f"""
    <div style="background: var(--brand-gradient); border-radius: 20px; 
                padding: 2rem; margin-bottom: 1.5rem; color: white;
                box-shadow: 0 12px 32px rgba(34, 197, 94, 0.25);
                animation: fade-in-up 0.5s ease-out;">
        <div style="display: flex; align-items: center; gap: 1.5rem;">
            <div style="width: 80px; height: 80px; background: white; border-radius: 50%;
                        display: flex; align-items: center; justify-content: center; 
                        font-size: 2rem; font-weight: 700; color: {color};
                        box-shadow: 0 8px 24px rgba(0,0,0,0.15);">{initial}</div>
            <div style="flex: 1;">
                <h2 style="margin: 0; font-size: 1.75rem; font-weight: 700;">{full_name}</h2>
                <p style="margin: 0.25rem 0; opacity: 0.9;">@{username} · {email}</p>
                <div style="display: flex; gap: 1rem; margin-top: 0.5rem;">
                    <span style="background: {'rgba(255,255,255,0.2)' if is_active else 'rgba(239,68,68,0.8)'}; 
                                padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.75rem;
                                backdrop-filter: blur(10px);">
                        {'🟢 Active' if is_active else '🔴 Inactive'}
                    </span>
                    <span style="background: rgba(255,255,255,0.2); padding: 0.25rem 0.75rem; 
                                border-radius: 20px; font-size: 0.75rem; backdrop-filter: blur(10px);">
                        👤 {role.capitalize()}
                    </span>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Get user's documents - use data already in response (no extra API calls)
    user_books = view_user.get('books', [])
    book_stats = []
    
    for b in user_books:
        # Use data from the expanded API response directly
        book_stats.append({
            'id': b.get('id'),
            'title': b.get('title') or f"Document",
            'word_count': b.get('word_count') or 0,
            'summary': b.get('has_summary', False)  # Boolean from expanded response
        })
    
    summaries_count = sum(1 for bs in book_stats if bs['summary'])
    
    # Stats row
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #a78bfa, #c4b5fd); padding: 1rem; 
                    border-radius: 12px; text-align: center; color: white;">
            <div style="font-size: 1.5rem; font-weight: 700;">📄 {len(book_stats)}</div>
            <div style="font-size: 0.75rem; opacity: 0.9;">Documents</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #34d399, #6ee7b7); padding: 1rem; 
                    border-radius: 12px; text-align: center; color: white;">
            <div style="font-size: 1.5rem; font-weight: 700;">✨ {summaries_count}</div>
            <div style="font-size: 0.75rem; opacity: 0.9;">Summaries</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    
    # User details grid with styled cards
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div style="background: white; border-radius: 12px; padding: 1.25rem; border: 1px solid #e5e7eb;">
            <h4 style="margin: 0 0 1rem 0; font-size: 1rem; color: #374151;">👤 User Details</h4>
            <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                <div style="display: flex; justify-content: space-between; padding: 0.25rem 0; border-bottom: 1px solid #f3f4f6;">
                    <span style="color: #6b7280; font-size: 0.875rem;">Username</span>
                    <span style="font-weight: 500; font-size: 0.875rem;">@{username}</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 0.25rem 0; border-bottom: 1px solid #f3f4f6;">
                    <span style="color: #6b7280; font-size: 0.875rem;">Email</span>
                    <span style="font-weight: 500; font-size: 0.875rem;">{email}</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 0.25rem 0; border-bottom: 1px solid #f3f4f6;">
                    <span style="color: #6b7280; font-size: 0.875rem;">Phone</span>
                    <span style="font-weight: 500; font-size: 0.875rem;">{phone or '—'}</span>
                </div>
                <div style="display: flex; justify-content: space-between; padding: 0.25rem 0;">
                    <span style="color: #6b7280; font-size: 0.875rem;">Location</span>
                    <span style="font-weight: 500; font-size: 0.875rem;">{flag} {city or '—'}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: white; border-radius: 12px; padding: 1.25rem; border: 1px solid #e5e7eb; margin-bottom: 0.5rem;">
            <h4 style="margin: 0 0 0.5rem 0; font-size: 1rem; color: #374151;">⚙️ Account Actions</h4>
        </div>
        """, unsafe_allow_html=True)
        with st.container():
            if is_active:
                if st.button("🚫 Deactivate User", key="deactivate_btn", use_container_width=True):
                    resp = make_request("PUT", f"/api/admin/users/{user_id}", json={"is_active": False})
                    if resp and resp.status_code == 200:
                        st.success("User deactivated!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to deactivate")
            else:
                if st.button("✅ Activate User", key="activate_btn", type="primary", use_container_width=True):
                    resp = make_request("PUT", f"/api/admin/users/{user_id}", json={"is_active": True})
                    if resp and resp.status_code == 200:
                        st.success("User activated!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Failed to activate")
    
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    
    # Documents section with improved styling
    st.markdown("""
    <div style="background: white; border-radius: 12px; padding: 1.25rem; border: 1px solid #e5e7eb; margin-top: 1rem;">
        <h4 style="margin: 0 0 1rem 0; font-size: 1rem; color: #374151;">📚 Documents</h4>
    </div>
    """, unsafe_allow_html=True)
    
    if not book_stats:
        st.info("📭 No documents uploaded yet.")
    else:
        for idx, bs in enumerate(book_stats):
            title = bs['title'] if bs['title'] and not bs['title'].startswith('key') else f"Document {idx + 1}"
            has_summary = bool(bs['summary'])
            
            st.markdown(f"""
            <div style="background: {'#f0fdf4' if has_summary else '#fefce8'}; border-radius: 10px; padding: 1rem; 
                        margin: 0.5rem 0; border: 1px solid {'#bbf7d0' if has_summary else '#fef08a'};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="font-size: 0.95rem;">📖 {title[:40]}{'...' if len(title) > 40 else ''}</strong>
                        <p style="margin: 0.25rem 0 0 0; font-size: 0.8rem; color: #6b7280;">
                            📝 {bs['word_count']:,} words · {'✅ Summary Available' if has_summary else '⏳ Pending'}
                        </p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if has_summary:
                # Fetch actual summary text for this book
                book_resp = make_request("GET", f"/api/books/{bs['id']}")
                summary_text = None
                if book_resp and book_resp.status_code == 200:
                    book_data = book_resp.json()
                    summary_text = book_data.get('summary')
                
                if summary_text:
                    dcol1, dcol2 = st.columns([3, 1])
                    with dcol2:
                        st.download_button(
                            "⬇️ Download",
                            summary_text,
                            file_name=f"summary_{str(bs['id'])[:8]}.txt",
                            key=f"dl_{bs['id']}",
                            use_container_width=True
                        )
                    with st.expander("📄 Preview Summary", expanded=False):
                        st.write(summary_text[:800] + ('...' if len(summary_text) > 800 else ''))
