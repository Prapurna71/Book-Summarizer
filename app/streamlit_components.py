"""
Enhanced Streamlit components for advanced summarization features
"""
import streamlit as st
from typing import Dict, Optional
import time


def render_summarization_controls() -> Dict:
    """
    Render advanced summarization controls
    
    Returns:
        Dictionary with user-selected configuration
    """
    st.markdown("### ⚙️ Summarization Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Model selection
        model_type = st.selectbox(
            "Model Type",
            options=["huggingface", "simple"],
            index=0,
            help="Select the type of summarization model"
        )
        
        if model_type == "huggingface":
            model_name = st.selectbox(
                "Model",
                options=[
                    "facebook/bart-large-cnn",
                    "google/pegasus-xsum",
                    "t5-base",
                    "t5-large",
                    "sshleifer/distilbart-cnn-12-6"
                ],
                index=0,
                help="Pre-trained model for summarization"
            )
        else:
            model_name = "simple"
        
        # Summary length
        summary_length = st.selectbox(
            "Summary Length",
            options=["short", "medium", "long", "custom"],
            index=1,
            help="Desired length of summary"
        )
        
        custom_length = None
        if summary_length == "custom":
            custom_length = st.slider(
                "Custom Max Length (words)",
                min_value=50,
                max_value=500,
                value=150,
                step=10
            )
    
    with col2:
        # Output style
        style = st.selectbox(
            "Output Style",
            options=["paragraph", "bullets", "numbered"],
            index=0,
            help="Format of the summary output"
        )
        
        # Combine method
        combine_method = st.selectbox(
            "Combine Method",
            options=["concatenate", "summarize_again"],
            index=0,
            help="How to combine chunk summaries"
        )
        
        # Chunk size
        chunk_size = st.slider(
            "Chunk Size (words)",
            min_value=100,
            max_value=2000,
            value=1000,
            step=100,
            help="Size of text chunks for processing"
        )
        
        # Chunk overlap
        chunk_overlap = st.slider(
            "Chunk Overlap (words)",
            min_value=0,
            max_value=min(500, chunk_size - 100),
            value=100,
            step=10,
            help="Overlap between consecutive chunks"
        )
    
    return {
        "model_type": model_type,
        "model_name": model_name,
        "summary_length_preset": summary_length,
        "custom_max_length": custom_length,
        "style": style,
        "combine_method": combine_method,
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap
    }


def render_progress_tracker(message: str = "", progress: float = 0.0):
    """
    Render progress tracker for long-running operations
    
    Args:
        message: Status message
        progress: Progress value (0.0 to 1.0)
    """
    progress_bar = st.progress(progress)
    status_text = st.empty()
    status_text.text(message)
    
    return progress_bar, status_text


def render_summary_result(result: Dict, book_info: Optional[Dict] = None):
    """
    Render summary results with enhanced display
    
    Args:
        result: Summary result dictionary
        book_info: Optional book information
    """
    st.markdown("## 📋 Summary Result")
    
    # Metadata section
    if book_info:
        with st.expander("📚 Book Information", expanded=False):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Title", book_info.get('title', 'N/A'))
            with col2:
                st.metric("Author", book_info.get('author', 'N/A'))
            with col3:
                st.metric("Language", result.get('metadata', {}).get('language', 'N/A'))
    
    # Statistics
    stats = result.get('statistics', {})
    if stats:
        st.markdown("### 📊 Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Original Length",
                f"{stats.get('original_length', 0):,} words"
            )
        with col2:
            st.metric(
                "Summary Length",
                f"{stats.get('summary_length', 0):,} words"
            )
        with col3:
            compression = stats.get('compression_ratio', 0)
            st.metric(
                "Compression Ratio",
                f"{compression:.1f}x"
            )
        with col4:
            st.metric(
                "Chunks Processed",
                stats.get('total_chunks', 0)
            )
    
    # Main summary
    st.markdown("### 📝 Final Summary")
    summary_container = st.container()
    with summary_container:
        st.markdown(
            f"""
            <div style="background: white; padding: 1.5rem; border-radius: 12px; 
                        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); 
                        border-left: 4px solid #4F46E5;">
                {result.get('final_summary', 'No summary available').replace(chr(10), '<br>')}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Copy to clipboard button
    if st.button("📋 Copy to Clipboard", key="copy_summary"):
        st.write("✅ Summary copied to clipboard!")
        st.code(result.get('final_summary', ''), language=None)
    
    # Chunk summaries (expandable)
    chunk_summaries = result.get('chunk_summaries', [])
    if chunk_summaries:
        with st.expander(f"🔍 View Chunk Summaries ({len(chunk_summaries)} chunks)", expanded=False):
            for i, chunk in enumerate(chunk_summaries):
                st.markdown(f"**Chunk {i+1}**")
                st.markdown(f"*Position: {chunk.get('start_position', 0)} - {chunk.get('end_position', 0)}*")
                st.markdown(f"*Length: {chunk.get('original_length', 0)} → {chunk.get('summary_length', 0)} words*")
                st.text_area(
                    f"Chunk {i+1} Summary",
                    chunk.get('summary', ''),
                    height=100,
                    key=f"chunk_{i}",
                    label_visibility="collapsed"
                )
                if i < len(chunk_summaries) - 1:
                    st.divider()


def render_export_options(book_id: int, api_url: str, token: str):
    """
    Render export options for summaries
    
    Args:
        book_id: ID of the book
        api_url: API base URL
        token: Authentication token
    """
    st.markdown("### 💾 Export Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        export_format = st.selectbox(
            "Export Format",
            options=["txt", "pdf"],
            index=0,
            help="Choose export format"
        )
    
    with col2:
        include_metadata = st.checkbox("Include Metadata", value=True)
        include_chunks = st.checkbox("Include Chunk Summaries", value=False)
    
    if st.button("📥 Download Summary", type="primary"):
        import requests
        
        # Make export request
        headers = {"Authorization": f"Bearer {token}"}
        payload = {
            "book_id": book_id,
            "format": export_format,
            "include_metadata": include_metadata,
            "include_chunk_summaries": include_chunks
        }
        
        try:
            response = requests.post(
                f"{api_url}/api/books/export",
                json=payload,
                headers=headers
            )
            
            if response.status_code == 200:
                # Create download button
                filename = f"summary_{book_id}.{export_format}"
                st.download_button(
                    label=f"⬇️ Download {export_format.upper()}",
                    data=response.content,
                    file_name=filename,
                    mime="application/pdf" if export_format == "pdf" else "text/plain"
                )
                st.success("✅ Export ready for download!")
            else:
                st.error(f"❌ Export failed: {response.text}")
        except Exception as e:
            st.error(f"❌ Error during export: {str(e)}")


def render_model_info_card():
    """Render information card about available models"""
    with st.expander("ℹ️ Model Information", expanded=False):
        st.markdown("""
        ### Available Summarization Models
        
        **BART Large CNN** (Default)
        - Best for: News articles and general text
        - Speed: Medium | Quality: High
        
        **PEGASUS XSum**
        - Best for: Extreme summarization (very short summaries)
        - Speed: Medium | Quality: High
        
        **T5 Base**
        - Best for: Balanced performance
        - Speed: Fast | Quality: Medium
        
        **T5 Large**
        - Best for: High-quality summaries
        - Speed: Slow | Quality: High
        
        **DistilBART CNN**
        - Best for: Fast processing
        - Speed: Fast | Quality: Medium
        
        **Simple Extractive**
        - Best for: Quick previews, no model download needed
        - Speed: Very Fast | Quality: Low
        """)


def render_quick_tips():
    """Render quick tips for users"""
    with st.expander("💡 Quick Tips", expanded=False):
        st.markdown("""
        ### Tips for Best Results
        
        1. **Choose the right model**: 
           - Use BART for general content
           - Use PEGASUS for very concise summaries
           - Use Simple mode for quick previews
        
        2. **Adjust chunk size**:
           - Larger chunks (1500-2000 words): Better context, slower processing
           - Smaller chunks (500-1000 words): Faster, may lose some context
        
        3. **Summary length**:
           - Short: Quick overview (~100 words)
           - Medium: Balanced detail (~150 words)
           - Long: Comprehensive (~250 words)
        
        4. **Output style**:
           - Paragraph: Traditional reading format
           - Bullets: Easy scanning of key points
           - Numbered: Sequential information
        
        5. **Combine method**:
           - Concatenate: Faster, preserves all chunk information
           - Summarize again: Slower, more coherent final summary
        """)
