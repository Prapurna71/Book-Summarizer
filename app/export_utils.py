"""
Export utilities for summaries
Professional PDF and TXT export with enhanced formatting
"""
from typing import Dict, Optional, List
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.colors import HexColor, black, white, grey
from reportlab.lib import colors


class ExportManager:
    """
    Handles exporting summaries to different formats with professional styling
    """
    
    def __init__(self):
        """Initialize the export manager"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for PDF"""
        # Title style - Professional blue header
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=HexColor('#1E40AF'),
            spaceAfter=30,
            spaceBefore=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=HexColor('#64748B'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Section heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=HexColor('#1E293B'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold',
            borderColor=HexColor('#E2E8F0'),
            borderPadding=5
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading3'],
            fontSize=13,
            textColor=HexColor('#334155'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body text style - Professional justified text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=18,
            fontName='Helvetica',
            textColor=HexColor('#374151')
        ))
        
        # Key points style - For bullet points
        self.styles.add(ParagraphStyle(
            name='KeyPoint',
            parent=self.styles['Normal'],
            fontSize=11,
            leftIndent=20,
            spaceAfter=8,
            leading=16,
            fontName='Helvetica',
            textColor=HexColor('#374151'),
            bulletIndent=10
        ))
        
        # Metadata style
        self.styles.add(ParagraphStyle(
            name='Metadata',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=HexColor('#6B7280'),
            spaceAfter=6,
            fontName='Helvetica'
        ))
        
        # Statistics value style
        self.styles.add(ParagraphStyle(
            name='StatValue',
            parent=self.styles['Normal'],
            fontSize=20,
            textColor=HexColor('#1E40AF'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Statistics label style
        self.styles.add(ParagraphStyle(
            name='StatLabel',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=HexColor('#64748B'),
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Executive summary style - Highlighted box
        self.styles.add(ParagraphStyle(
            name='ExecutiveSummary',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=HexColor('#1E293B'),
            spaceAfter=12,
            spaceBefore=12,
            leading=20,
            fontName='Helvetica-Oblique',
            backColor=HexColor('#F8FAFC'),
            borderColor=HexColor('#CBD5E1'),
            borderPadding=15,
            borderRadius=8
        ))
        
        # Footer style
        self.styles.add(ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=HexColor('#9CA3AF'),
            alignment=TA_CENTER,
            fontName='Helvetica'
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
        include_chunks: bool = False,
        multi_level_data: Optional[Dict] = None
    ) -> bytes:
        """
        Export summary to professional PDF format
        
        Args:
            summary: Main summary text
            metadata: Optional metadata dictionary
            chunk_summaries: Optional list of chunk summaries
            include_metadata: Whether to include metadata
            include_chunks: Whether to include chunk summaries
            multi_level_data: Optional multi-level summary data
            
        Returns:
            PDF content as bytes
        """
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=60,
            leftMargin=60,
            topMargin=50,
            bottomMargin=40
        )
        
        # Container for PDF elements
        story = []
        
        # Header with logo placeholder and title
        story.append(Paragraph("📄 AI Summarizer", self.styles['CustomTitle']))
        story.append(Paragraph("Intelligent Book Summarization Platform", self.styles['CustomSubtitle']))
        
        # Horizontal rule
        story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#E2E8F0'), spaceAfter=20))
        
        # Metadata section with professional styling
        if include_metadata and metadata:
            # Create metadata table
            meta_data = []
            if 'title' in metadata:
                meta_data.append(['Document Title:', metadata['title']])
            if 'author' in metadata:
                meta_data.append(['Author:', metadata['author']])
            meta_data.append(['Generated:', datetime.now().strftime('%B %d, %Y at %H:%M')])
            if 'language' in metadata:
                meta_data.append(['Language:', metadata['language'].upper()])
            
            if meta_data:
                meta_table = Table(meta_data, colWidths=[100, 350])
                meta_table.setStyle(TableStyle([
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('TEXTCOLOR', (0, 0), (0, -1), HexColor('#64748B')),
                    ('TEXTCOLOR', (1, 0), (1, -1), HexColor('#1E293B')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                story.append(meta_table)
            
            story.append(Spacer(1, 20))
        
        # Statistics cards
        if metadata and 'statistics' in metadata:
            stats = metadata['statistics']
            story.append(Paragraph("Summary Statistics", self.styles['CustomHeading']))
            
            # Create statistics cards as a table
            stat_data = []
            stat_labels = []
            
            if 'original_length' in stats:
                stat_data.append(f"{stats['original_length']:,}")
                stat_labels.append("Original Words")
            if 'summary_length' in stats:
                stat_data.append(f"{stats['summary_length']:,}")
                stat_labels.append("Summary Words")
            if 'compression_ratio' in stats:
                stat_data.append(f"{stats['compression_ratio']:.1f}x")
                stat_labels.append("Compression")
            if metadata.get('num_chunks'):
                stat_data.append(str(metadata['num_chunks']))
                stat_labels.append("Chunks")
            
            if stat_data:
                # Create a styled stats table
                stats_table = Table(
                    [stat_data, stat_labels],
                    colWidths=[100] * len(stat_data)
                )
                stats_table.setStyle(TableStyle([
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 18),
                    ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#1E40AF')),
                    ('FONTNAME', (0, 1), (-1, 1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, 1), 9),
                    ('TEXTCOLOR', (0, 1), (-1, 1), HexColor('#64748B')),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BACKGROUND', (0, 0), (-1, -1), HexColor('#F8FAFC')),
                    ('BOX', (0, 0), (-1, -1), 1, HexColor('#E2E8F0')),
                    ('TOPPADDING', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ]))
                story.append(stats_table)
            
            story.append(Spacer(1, 20))
        
        # Executive Summary (if multi-level data available)
        if multi_level_data and 'executive_summary' in multi_level_data:
            story.append(Paragraph("Executive Summary", self.styles['CustomHeading']))
            exec_text = multi_level_data['executive_summary'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(f"<i>{exec_text}</i>", self.styles['ExecutiveSummary']))
            story.append(Spacer(1, 15))
        
        # Key Points (if multi-level data available)
        if multi_level_data and 'key_points' in multi_level_data and multi_level_data['key_points']:
            story.append(Paragraph("Key Points", self.styles['CustomHeading']))
            for point in multi_level_data['key_points']:
                point_text = point.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(f"• {point_text}", self.styles['KeyPoint']))
            story.append(Spacer(1, 15))
        
        # Main summary section
        story.append(Paragraph("Detailed Summary", self.styles['CustomHeading']))
        
        # Split summary into paragraphs
        paragraphs = summary.split('\n')
        for para in paragraphs:
            if para.strip():
                # Escape special characters for PDF
                para = para.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                # Handle bullet points
                if para.strip().startswith('•') or para.strip().startswith('-'):
                    story.append(Paragraph(para, self.styles['KeyPoint']))
                else:
                    story.append(Paragraph(para, self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
        
        # Key Themes (if multi-level data available)
        if multi_level_data and 'key_themes' in multi_level_data and multi_level_data['key_themes']:
            story.append(Paragraph("Key Themes", self.styles['CustomSubheading']))
            themes_text = " • ".join(multi_level_data['key_themes'])
            story.append(Paragraph(themes_text, self.styles['Metadata']))
            story.append(Spacer(1, 15))
        
        # Chunk summaries
        if include_chunks and chunk_summaries:
            story.append(PageBreak())
            story.append(Paragraph("Source Excerpts & Chunk Summaries", self.styles['CustomHeading']))
            story.append(Spacer(1, 10))
            
            for i, chunk in enumerate(chunk_summaries, 1):
                # Chunk header
                story.append(Paragraph(f"Section {i}", self.styles['CustomSubheading']))
                
                # Chunk metadata
                position_info = f"Position: {chunk.get('start_position', 0)} - {chunk.get('end_position', 0)}"
                length_info = f"Original: {chunk.get('original_length', 0)} words → Summary: {chunk.get('summary_length', 0)} words"
                story.append(Paragraph(f"{position_info} | {length_info}", self.styles['Metadata']))
                
                # Chunk summary
                chunk_summary = chunk.get('summary', '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(chunk_summary, self.styles['CustomBody']))
                
                # Separator
                story.append(HRFlowable(width="50%", thickness=0.5, color=HexColor('#E2E8F0'), spaceAfter=10, spaceBefore=10))
        
        # Footer
        story.append(Spacer(1, 30))
        story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#E2E8F0'), spaceAfter=10))
        story.append(Paragraph(
            f"Generated by AI Summarizer • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            self.styles['Footer']
        ))
        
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
