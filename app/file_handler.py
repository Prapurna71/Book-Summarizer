"""
File upload and processing utilities for handling book files (txt, pdf)
"""
import os
import io
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException
import PyPDF2


ALLOWED_EXTENSIONS = {'.txt', '.pdf'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def validate_file(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate uploaded file for type and size
    
    Args:
        file: UploadFile object from FastAPI
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file.filename:
        return False, "No filename provided"
    
    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
    
    return True, ""


def extract_text_from_txt(file_content: bytes) -> str:
    """
    Extract text from a .txt file
    
    Args:
        file_content: File content as bytes
        
    Returns:
        Extracted text as string
    """
    try:
        # Try UTF-8 first
        text = file_content.decode('utf-8')
    except UnicodeDecodeError:
        try:
            # Fallback to latin-1
            text = file_content.decode('latin-1')
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error decoding text file: {str(e)}")
    
    return text.strip()


def fix_spaced_text(text: str) -> str:
    """
    Fix PDF text that has spaces between every character.
    This happens with some PDF generators that use character-by-character layout.
    """
    import re
    # Detect if text has unusual spacing (many single chars followed by spaces)
    # Pattern: single letter followed by space, repeated
    single_char_pattern = re.compile(r'(?:[a-zA-Z] ){10,}')  # 10+ single chars with spaces
    
    if single_char_pattern.search(text):
        # Try to fix by removing spaces between single characters
        # Match patterns like "H e l l o   W o r l d" -> "Hello World"
        lines = text.split('\n')
        fixed_lines = []
        for line in lines:
            # Check if line has the spaced pattern
            if re.match(r'^(?:[a-zA-Z0-9] )+[a-zA-Z0-9]?$', line.strip()):
                # Remove the spaces between individual chars
                fixed = line.replace(' ', '')
                fixed_lines.append(fixed)
            elif re.search(r'(?:[a-zA-Z] ){5,}', line):
                # Partially spaced line - fix sections
                def fix_section(m):
                    return m.group(0).replace(' ', '')
                fixed = re.sub(r'(?:[a-zA-Z] ){3,}[a-zA-Z]', fix_section, line)
                fixed_lines.append(fixed)
            else:
                fixed_lines.append(line)
        return '\n'.join(fixed_lines)
    return text


def extract_text_from_pdf(file_content: bytes) -> str:
    """
    Extract text from a PDF file
    
    Args:
        file_content: File content as bytes
        
    Returns:
        Extracted text as string
    """
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text_content = []
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            page_text = page.extract_text() or ''
            # Fix character-by-character spaced text
            page_text = fix_spaced_text(page_text)
            text_content.append(page_text)
        
        text = '\n\n'.join(text_content)
        
        if not text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from the PDF file")
        
        return text.strip()
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing PDF file: {str(e)}")


async def process_uploaded_file(file: UploadFile) -> Tuple[str, str, int]:
    """
    Process uploaded file and extract text content
    
    Args:
        file: UploadFile object from FastAPI
        
    Returns:
        Tuple of (text_content, file_type, file_size)
    """
    # Validate file
    is_valid, error_msg = validate_file(file)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Check file size
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB"
        )
    
    if file_size == 0:
        raise HTTPException(status_code=400, detail="File is empty")
    
    # Determine file type and extract text
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext == '.txt':
        text_content = extract_text_from_txt(file_content)
        file_type = 'txt'
    elif file_ext == '.pdf':
        text_content = extract_text_from_pdf(file_content)
        file_type = 'pdf'
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_ext}")
    
    # Validate extracted content
    if not text_content or len(text_content.strip()) < 100:
        raise HTTPException(
            status_code=400, 
            detail="Extracted text is too short (minimum 100 characters)"
        )

    # Sanitize text content to remove null bytes and other unsafe chars for DB
    text_content = text_content.replace('\x00', '')
    
    # Extra cleanup: remove extensive whitespace, fix line breaks
    import re
    # Collapse multiple newlines to double newline
    text_content = re.sub(r'\n\s*\n', '\n\n', text_content)
    # Collapse multiple spaces
    text_content = re.sub(r'[ \t]+', ' ', text_content)
    
    return text_content, file_type, file_size


def count_words(text: str) -> int:
    """Count words in text"""
    return len(text.split())


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent security issues
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = os.path.basename(filename)
    
    # Remove or replace special characters
    safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_."
    sanitized = ''.join(c if c in safe_chars else '_' for c in filename)
    
    # Limit length
    max_length = 255
    if len(sanitized) > max_length:
        name, ext = os.path.splitext(sanitized)
        sanitized = name[:max_length - len(ext)] + ext
    
    return sanitized
