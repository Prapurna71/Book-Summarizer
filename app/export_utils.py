"""
Export utilities for summaries
Supports export to TXT, PDF formats
"""
from typing import Dict, Optional
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER


class ExportManager:
    """
    Handles exporting summaries to different formats
    """
    
    def __init__(self):
        """Initialize the export manager"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for PDF"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor='#1F2937',
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor='#4F46E5',
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=16
        ))
        
        # Metadata style
        self.styles.add(ParagraphStyle(
            name='Metadata',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor='#6B7280',
            spaceAfter=6
        ))
    
    def export_to_txt(
        self,
        summary: str,
        metadata: Optional[Dict] = None,
        chunk_summaries: Optional[list] = None,
        include_metadata: bool = True,
        include_chunks: bool = False
    ) -> str:
        """
        Export summary to plain text format
        
        Args:
            summary: Main summary text
            metadata: Optional metadata dictionary
            chunk_summaries: Optional list of chunk summaries
            include_metadata: Whether to include metadata
            include_chunks: Whether to include chunk summaries
            
        Returns:
            Formatted text string
        """
        output = []
        
        # Header
        output.append("=" * 80)
        output.append("BOOK SUMMARY")
        output.append("=" * 80)
        output.append("")
        
        # Metadata
        if include_metadata and metadata:
            output.append("METADATA")
            output.append("-" * 80)
            output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            if 'title' in metadata:
                output.append(f"Title: {metadata['title']}")
            if 'author' in metadata:
                output.append(f"Author: {metadata['author']}")
            if 'language' in metadata:
                output.append(f"Language: {metadata['language']}")
            if 'num_chunks' in metadata:
                output.append(f"Number of chunks: {metadata['num_chunks']}")
            if 'style' in metadata:
                output.append(f"Summary style: {metadata['style']}")
            
            output.append("")
        
        # Main summary
        output.append("SUMMARY")
        output.append("-" * 80)
        output.append(summary)
        output.append("")
        
        # Statistics
        if include_metadata and metadata and 'statistics' in metadata:
            stats = metadata['statistics']
            output.append("STATISTICS")
            output.append("-" * 80)
            
            if 'original_length' in stats:
                output.append(f"Original text length: {stats['original_length']} words")
            if 'summary_length' in stats:
                output.append(f"Summary length: {stats['summary_length']} words")
            if 'compression_ratio' in stats:
                output.append(f"Compression ratio: {stats['compression_ratio']:.2f}x")
            
            output.append("")
        
        # Chunk summaries
        if include_chunks and chunk_summaries:
            output.append("CHUNK SUMMARIES")
            output.append("-" * 80)
            
            for i, chunk in enumerate(chunk_summaries, 1):
                output.append(f"\nChunk {i}:")
                output.append(f"  Position: {chunk.get('start_position', 0)} - {chunk.get('end_position', 0)}")
                output.append(f"  Original length: {chunk.get('original_length', 0)} words")
                output.append(f"  Summary: {chunk.get('summary', '')}")
                output.append("")
        
        # Footer
        output.append("=" * 80)
        output.append("End of Summary")
        output.append("=" * 80)
        
        return "\n".join(output)
    
    def export_to_pdf(
        self,
        summary: str,
        metadata: Optional[Dict] = None,
        chunk_summaries: Optional[list] = None,
        include_metadata: bool = True,
        include_chunks: bool = False
    ) -> bytes:
        """
        Export summary to PDF format
        
        Args:
            summary: Main summary text
            metadata: Optional metadata dictionary
            chunk_summaries: Optional list of chunk summaries
            include_metadata: Whether to include metadata
            include_chunks: Whether to include chunk summaries
            
        Returns:
            PDF content as bytes
        """
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Container for PDF elements
        story = []
        
        # Title
        story.append(Paragraph("Book Summary", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        # Metadata section
        if include_metadata and metadata:
            story.append(Paragraph("Metadata", self.styles['CustomHeading']))
            
            metadata_text = []
            metadata_text.append(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            if 'title' in metadata:
                metadata_text.append(f"<b>Title:</b> {metadata['title']}")
            if 'author' in metadata:
                metadata_text.append(f"<b>Author:</b> {metadata['author']}")
            if 'language' in metadata:
                metadata_text.append(f"<b>Language:</b> {metadata['language']}")
            if 'num_chunks' in metadata:
                metadata_text.append(f"<b>Number of chunks:</b> {metadata['num_chunks']}")
            if 'style' in metadata:
                metadata_text.append(f"<b>Summary style:</b> {metadata['style']}")
            
            for line in metadata_text:
                story.append(Paragraph(line, self.styles['Metadata']))
            
            story.append(Spacer(1, 20))
        
        # Main summary
        story.append(Paragraph("Summary", self.styles['CustomHeading']))
        
        # Split summary into paragraphs
        paragraphs = summary.split('\n')
        for para in paragraphs:
            if para.strip():
                # Escape special characters for PDF
                para = para.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(para, self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        
        # Statistics
        if include_metadata and metadata and 'statistics' in metadata:
            stats = metadata['statistics']
            story.append(Paragraph("Statistics", self.styles['CustomHeading']))
            
            stats_text = []
            if 'original_length' in stats:
                stats_text.append(f"<b>Original text length:</b> {stats['original_length']} words")
            if 'summary_length' in stats:
                stats_text.append(f"<b>Summary length:</b> {stats['summary_length']} words")
            if 'compression_ratio' in stats:
                stats_text.append(f"<b>Compression ratio:</b> {stats['compression_ratio']:.2f}x")
            
            for line in stats_text:
                story.append(Paragraph(line, self.styles['Metadata']))
            
            story.append(Spacer(1, 20))
        
        # Chunk summaries
        if include_chunks and chunk_summaries:
            story.append(PageBreak())
            story.append(Paragraph("Chunk Summaries", self.styles['CustomHeading']))
            
            for i, chunk in enumerate(chunk_summaries, 1):
                chunk_title = f"Chunk {i}"
                story.append(Paragraph(chunk_title, self.styles['Heading3']))
                
                chunk_info = f"Position: {chunk.get('start_position', 0)} - {chunk.get('end_position', 0)} | "
                chunk_info += f"Original: {chunk.get('original_length', 0)} words"
                story.append(Paragraph(chunk_info, self.styles['Metadata']))
                
                chunk_summary = chunk.get('summary', '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(chunk_summary, self.styles['CustomBody']))
                story.append(Spacer(1, 12))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF content
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return pdf_content
    
    def generate_filename(self, book_title: str, format: str) -> str:
        """
        Generate a filename for export
        
        Args:
            book_title: Title of the book
            format: Export format (txt or pdf)
            
        Returns:
            Generated filename
        """
        # Clean title for filename
        clean_title = "".join(c for c in book_title if c.isalnum() or c in (' ', '-', '_'))
        clean_title = clean_title.replace(' ', '_')
        
        # Add timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        return f"{clean_title}_summary_{timestamp}.{format}"


# Factory function
def create_export_manager() -> ExportManager:
    """
    Create an ExportManager instance
    
    Returns:
        ExportManager instance
    """
    return ExportManager()
