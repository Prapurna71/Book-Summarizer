from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    city: Optional[str] = None
    phone: Optional[str] = None
    pincode: Optional[str] = None
    occupation: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    role: str = Field(default="user", pattern="^(admin|user)$")
    admin_passcode: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class User(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


# Tag Schemas
class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)


class TagCreate(TagBase):
    pass


class Tag(TagBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Book Schemas
class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author: Optional[str] = Field(None, max_length=255)
    chapter: Optional[str] = Field(None, max_length=100)


class BookCreate(BookBase):
    content: str = Field(..., min_length=1)
    tags: Optional[List[str]] = []
    summary_length: str = Field(default="medium", pattern="^(short|medium|detailed)$")
    summary_format: str = Field(default="paragraphs", pattern="^(paragraphs|bullets)$")


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    author: Optional[str] = Field(None, max_length=255)
    chapter: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = None
    summary_length: Optional[str] = Field(None, pattern="^(short|medium|detailed)$")
    summary_format: Optional[str] = Field(None, pattern="^(paragraphs|bullets)$")


class Book(BookBase):
    id: int
    file_name: Optional[str]
    file_type: Optional[str]
    file_size: Optional[int]
    uploaded_by: int
    upload_date: datetime
    updated_at: Optional[datetime]
    processing_status: str
    summary_length: str
    summary_format: str
    tags: List[Tag] = []

    class Config:
        from_attributes = True


class BookDetail(Book):
    """Detailed book information including content and summary"""
    content: Optional[str] = None
    summary: Optional[str] = None
    word_count: Optional[int] = None
    owner: User


# Book Content Schemas
class BookContentBase(BaseModel):
    raw_text: str


class BookContent(BookContentBase):
    id: int
    book_id: int
    processed_text: Optional[str]
    source_type: Optional[str]
    word_count: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# Summary Schemas
class SummaryBase(BaseModel):
    summary_text: str
    summary_length: str
    summary_format: str
    model_used: Optional[str] = None


class SummaryCreate(SummaryBase):
    book_id: int


class Summary(SummaryBase):
    id: int
    book_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Book Chunk Schemas
class BookChunkBase(BaseModel):
    chunk_index: int
    content: str


class BookChunk(BookChunkBase):
    id: int
    book_id: int
    processed_content: Optional[str]
    chunk_summary: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Search and Filter Schema
class BookSearchParams(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    tags: Optional[List[str]] = None
    uploaded_by: Optional[int] = None
    from_date: Optional[datetime] = None
    to_date: Optional[datetime] = None
    processing_status: Optional[str] = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=10, ge=1, le=100)


# File Upload Response
class FileUploadResponse(BaseModel):
    filename: str
    file_type: str
    file_size: int
    book_id: int
    message: str


# Access Log Schema
class AccessLogCreate(BaseModel):
    action: str
    resource_type: Optional[str] = None
    resource_id: Optional[int] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class AccessLog(AccessLogCreate):
    id: int
    user_id: Optional[int]
    book_id: Optional[int]
    timestamp: datetime

    class Config:
        from_attributes = True


# Enhanced Summarization Schemas
class SummarizationRequest(BaseModel):
    """Request for book summarization with advanced options"""
    book_id: int
    model_type: str = Field(default="huggingface", pattern="^(huggingface|simple)$")
    model_name: str = Field(default="facebook/bart-large-cnn")
    summary_length_preset: str = Field(default="medium", pattern="^(short|medium|long|custom)$")
    custom_max_length: Optional[int] = Field(None, ge=50, le=500)
    style: str = Field(default="paragraph", pattern="^(paragraph|bullets|numbered)$")
    chunk_size: int = Field(default=1000, ge=100, le=5000)
    chunk_overlap: int = Field(default=100, ge=0, le=500)
    combine_method: str = Field(default="concatenate", pattern="^(concatenate|summarize_again)$")


class ChunkSummaryInfo(BaseModel):
    """Information about a chunk summary"""
    chunk_id: int
    summary: str
    original_length: int
    summary_length: int
    start_position: int
    end_position: int


class SummarizationResponse(BaseModel):
    """Response from summarization with detailed metadata"""
    book_id: int
    final_summary: str
    chunk_summaries: List[ChunkSummaryInfo]
    metadata: dict
    statistics: dict
    processing_time: float


class ExportRequest(BaseModel):
    """Request to export summary"""
    book_id: int
    format: str = Field(..., pattern="^(txt|pdf)$")
    include_metadata: bool = Field(default=True)
    include_chunk_summaries: bool = Field(default=False)

