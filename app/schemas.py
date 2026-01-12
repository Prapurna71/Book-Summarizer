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

