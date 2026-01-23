from sqlalchemy import Column, Integer, String, Text, ForeignKey, TIMESTAMP, Table, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

# Association table for many-to-many relationship between books and tags
book_tags = Table(
    'book_tags',
    Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True)
)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(Text, nullable=False)
    full_name = Column(String(255))
    age = Column(Integer)
    city = Column(String(100))
    phone = Column(String(20))
    pincode = Column(String(20))
    occupation = Column(String(100))
    role = Column(String(10), nullable=False, default="user")  # admin or user
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, onupdate=func.now())

    # Relationships
    books = relationship("Book", back_populates="owner", cascade="all, delete-orphan")
    access_logs = relationship("AccessLog", back_populates="user", cascade="all, delete-orphan")


class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    author = Column(String(255), index=True)
    chapter = Column(String(100))
    file_name = Column(String(255))
    file_type = Column(String(10))  # txt, pdf
    file_size = Column(Integer)  # in bytes
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    upload_date = Column(TIMESTAMP, server_default=func.now(), index=True)
    updated_at = Column(TIMESTAMP, onupdate=func.now())
    processing_status = Column(String(20), default="pending")  # pending, processing, completed, failed
    summary_length = Column(String(20), default="medium")  # short, medium, detailed
    summary_format = Column(String(20), default="paragraphs")  # paragraphs, bullets
    
    # Relationships
    owner = relationship("User", back_populates="books")
    content = relationship("BookContent", back_populates="book", uselist=False, cascade="all, delete-orphan")
    tags = relationship("Tag", secondary=book_tags, back_populates="books")
    summaries = relationship("Summary", back_populates="book", cascade="all, delete-orphan")


class Summary(Base):
    """Stores generated summaries for books"""
    __tablename__ = "summaries"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=False, index=True)
    summary_text = Column(Text, nullable=False)
    summary_length = Column(String(20))  # short, medium, long
    summary_format = Column(String(20))  # paragraph, bullets, numbered
    model_used = Column(String(100))  # which AI model was used
    chunk_data = Column(Text)  # JSON string of chunk summaries
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    book = relationship("Book", back_populates="summaries")


class BookContent(Base):
    __tablename__ = "book_content"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), unique=True, nullable=False)
    raw_text = Column(Text, nullable=False)
    processed_text = Column(Text)  # Cleaned and preprocessed
    source_type = Column(String(10))  # upload, paste
    word_count = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    book = relationship("Book", back_populates="content")


class Tag(Base):
    __tablename__ = "tags"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    books = relationship("Book", secondary=book_tags, back_populates="tags")


class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    book_id = Column(Integer, ForeignKey("books.id", ondelete="SET NULL"))
    action = Column(String(50), nullable=False)  # login, logout, upload, view, edit, delete, download
    resource_type = Column(String(20))  # book, user, summary
    resource_id = Column(Integer)
    ip_address = Column(String(45))  # IPv6 compatible
    user_agent = Column(String(255))
    timestamp = Column(TIMESTAMP, server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User", back_populates="access_logs")
