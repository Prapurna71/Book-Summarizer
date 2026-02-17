from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Request, Query, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import json
from datetime import datetime
from . import models, schemas, auth, deps, file_handler
from .database import engine

# Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Intelligent Book Summarization Platform",
    description="AI-powered book summarization using NLP for quick insights",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ GLOBAL MODEL CACHE ============
# Cache the summarizer model globally to avoid reloading on every request
_cached_summarizer = None
_cached_summarizer_config = None


def get_cached_summarizer(model_type: str = "huggingface", model_name: str = "sshleifer/distilbart-cnn-12-6", device: str = "cpu"):
    """Get or create a cached summarizer instance."""
    global _cached_summarizer, _cached_summarizer_config
    
    config_key = (model_type, model_name, device)
    
    # Return cached if config matches
    if _cached_summarizer is not None and _cached_summarizer_config == config_key:
        return _cached_summarizer
    
    # Create new summarizer
    from .summarizer import SummarizerFactory, SummarizationConfig
    
    config = SummarizationConfig()
    config.model_name = model_name
    config.max_length = 130
    config.min_length = 40
    config.num_beams = 1  # Greedy for speed
    
    _cached_summarizer = SummarizerFactory.create_summarizer(model_type, config=config, device=device)
    _cached_summarizer_config = config_key
    
    return _cached_summarizer


@app.on_event("startup")
async def preload_model():
    """Preload the default summarization model on startup."""
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Preloading summarization model...")
    try:
        get_cached_summarizer()
        logger.info("Model preloaded successfully")
    except Exception as e:
        logger.warning(f"Could not preload model: {e}")


# Helper function to log access
def log_access(
    db: Session, 
    user_id: int, 
    action: str, 
    request: Request,
    resource_type: Optional[str] = None,
    resource_id: Optional[int] = None,
    book_id: Optional[int] = None
):
    """Log user access to the database"""
    log = models.AccessLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        book_id=book_id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    db.add(log)
    db.commit()


# ============ AUTHENTICATION ENDPOINTS ============

@app.post("/api/auth/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, request: Request, db: Session = Depends(deps.get_db)):
    """Register a new user (admin registration requires valid passcode)"""
    # Check if user already exists
    db_user = db.query(models.User).filter(
        or_(models.User.email == user.email, models.User.username == user.username)
    ).first()
    
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered"
        )
    
    # Determine user role
    user_count = db.query(models.User).count()
    
    if user_count == 0:
        # First user is always admin
        user_role = "admin"
    elif user.role == "admin":
        # Admin registration requires correct passcode
        if user.admin_passcode != "admin@1234":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid admin passcode"
            )
        user_role = "admin"
    else:
        user_role = "user"
    
    # Create new user
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        age=user.age,
        city=user.city,
        phone=user.phone,
        pincode=getattr(user, 'pincode', None),
        occupation=user.occupation,
        password_hash=hashed_password,
        role=user_role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Log registration
    log_access(db, db_user.id, "register", request, "user", db_user.id)
    
    return db_user


@app.post("/api/auth/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
    db: Session = Depends(deps.get_db)
):
    """Login and get access token"""
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Create access token
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role}
    )
    
    # Log login
    log_access(db, user.id, "login", request, "user", user.id)
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/auth/me", response_model=schemas.User)
def get_current_user_info(
    current_user: models.User = Depends(deps.get_current_user)
):
    """Get current user information"""
    return current_user


# ============ BOOK CRUD ENDPOINTS ============

@app.post("/api/books/upload", response_model=schemas.FileUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_book_file(
    request: Request,
    file: UploadFile = File(...),
    title: str = Query(...),
    author: Optional[str] = Query(None),
    chapter: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    summary_length: str = Query("medium", regex="^(short|medium|detailed)$"),
    summary_format: str = Query("paragraphs", regex="^(paragraphs|bullets)$"),
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Upload a book file (txt or pdf)"""
    # Process file
    text_content, file_type, file_size = await file_handler.process_uploaded_file(file)
    sanitized_filename = file_handler.sanitize_filename(file.filename)
    word_count = file_handler.count_words(text_content)
    
    # Create book record
    db_book = models.Book(
        title=title,
        author=author,
        chapter=chapter,
        file_name=sanitized_filename,
        file_type=file_type,
        file_size=file_size,
        uploaded_by=current_user.id,
        processing_status="pending",
        summary_length=summary_length,
        summary_format=summary_format
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    
    # Create book content record
    db_content = models.BookContent(
        book_id=db_book.id,
        raw_text=text_content,
        source_type="upload",
        word_count=word_count
    )
    db.add(db_content)
    
    # Handle tags
    if tags:
        tag_names = [t.strip() for t in tags.split(',') if t.strip()]
        for tag_name in tag_names:
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            db_book.tags.append(tag)
    
    db.commit()
    
    # Log upload
    log_access(db, current_user.id, "upload", request, "book", db_book.id, db_book.id)
    
    return {
        "filename": sanitized_filename,
        "file_type": file_type,
        "file_size": file_size,
        "book_id": db_book.id,
        "message": "Book uploaded successfully"
    }


@app.post("/api/books/", response_model=schemas.Book, status_code=status.HTTP_201_CREATED)
def create_book(
    book: schemas.BookCreate,
    request: Request,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Create a book by pasting content"""
    word_count = file_handler.count_words(book.content)
    
    # Create book record
    db_book = models.Book(
        title=book.title,
        author=book.author,
        chapter=book.chapter,
        uploaded_by=current_user.id,
        processing_status="pending",
        summary_length=book.summary_length,
        summary_format=book.summary_format
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    
    # Create book content
    db_content = models.BookContent(
        book_id=db_book.id,
        raw_text=book.content,
        source_type="paste",
        word_count=word_count
    )
    db.add(db_content)
    
    # Handle tags
    if book.tags:
        for tag_name in book.tags:
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            db_book.tags.append(tag)
    
    db.commit()
    db.refresh(db_book)
    
    # Log creation
    log_access(db, current_user.id, "create", request, "book", db_book.id, db_book.id)
    
    return db_book


@app.get("/api/books/", response_model=List[schemas.Book])
def get_books(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    title: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    from_date: Optional[datetime] = Query(None),
    to_date: Optional[datetime] = Query(None),
    processing_status: Optional[str] = Query(None),
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Get all books with search and filter"""
    query = db.query(models.Book)
    
    # Role-based filtering
    if current_user.role != "admin":
        query = query.filter(models.Book.uploaded_by == current_user.id)
    
    # Apply filters
    if title:
        query = query.filter(models.Book.title.contains(title))
    if author:
        query = query.filter(models.Book.author.contains(author))
    if processing_status:
        query = query.filter(models.Book.processing_status == processing_status)
    if from_date:
        query = query.filter(models.Book.upload_date >= from_date)
    if to_date:
        query = query.filter(models.Book.upload_date <= to_date)
    if tags:
        tag_list = [t.strip() for t in tags.split(',')]
        query = query.join(models.Book.tags).filter(models.Tag.name.in_(tag_list))
    
    books = query.order_by(models.Book.upload_date.desc()).offset(skip).limit(limit).all()
    
    # Log view
    log_access(db, current_user.id, "view_list", request, "book", None)
    
    return books


@app.get("/api/books/{book_id}", response_model=schemas.BookDetail)
def get_book(
    book_id: int,
    request: Request,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Get a specific book by ID"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permissions
    if current_user.role != "admin" and book.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this book")
    
    # Get content
    content = db.query(models.BookContent).filter(models.BookContent.book_id == book_id).first()
    
    # Get summary
    summary = db.query(models.Summary).filter(
        models.Summary.book_id == book_id
    ).order_by(models.Summary.created_at.desc()).first()
    
    # Prepare response
    book_dict = {
        **book.__dict__,
        "content": content.raw_text if content else None,
        "summary": summary.summary_text if summary else None,
        "word_count": content.word_count if content else None,
        "owner": book.owner
    }
    
    # Log view
    log_access(db, current_user.id, "view", request, "book", book_id, book_id)
    
    return book_dict


@app.get("/api/books/{book_id}/content")
def get_book_content(
    book_id: int,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Get book content"""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permissions
    if current_user.role != "admin" and book.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this book")
    
    # Get content
    content = db.query(models.BookContent).filter(models.BookContent.book_id == book_id).first()
    
    if not content:
        raise HTTPException(status_code=404, detail="Book content not found")
    
    return {
        "book_id": book_id,
        "raw_text": content.raw_text,
        "word_count": content.word_count,
        "source_type": content.source_type
    }


@app.put("/api/books/{book_id}", response_model=schemas.Book)
def update_book(
    book_id: int,
    book_update: schemas.BookUpdate,
    request: Request,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Update a book"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permissions
    if current_user.role != "admin" and db_book.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this book")
    
    # Update fields
    update_data = book_update.dict(exclude_unset=True)
    
    # Handle tags separately
    if "tags" in update_data:
        tag_names = update_data.pop("tags")
        if tag_names is not None:
            # Clear existing tags
            db_book.tags.clear()
            # Add new tags
            for tag_name in tag_names:
                tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
                if not tag:
                    tag = models.Tag(name=tag_name)
                    db.add(tag)
                    db.commit()
                    db.refresh(tag)
                db_book.tags.append(tag)
    
    # Update other fields
    for field, value in update_data.items():
        setattr(db_book, field, value)
    
    db.commit()
    db.refresh(db_book)
    
    # Log update
    log_access(db, current_user.id, "update", request, "book", book_id, book_id)
    
    return db_book


@app.delete("/api/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    request: Request,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Delete a book"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permissions
    if current_user.role != "admin" and db_book.uploaded_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this book")
    
    # Log deletion before deleting
    log_access(db, current_user.id, "delete", request, "book", book_id, book_id)
    
    # Delete book (cascades to content, chunks, etc.)
    db.delete(db_book)
    db.commit()
    
    return None


# ============ TAG ENDPOINTS ============

@app.get("/api/tags/", response_model=List[schemas.Tag])
def get_tags(
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.get_current_user)
):
    """Get all tags"""
    tags = db.query(models.Tag).order_by(models.Tag.name).all()
    return tags


@app.post("/api/tags/", response_model=schemas.Tag, status_code=status.HTTP_201_CREATED)
def create_tag(
    tag: schemas.TagCreate,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Create a new tag"""
    # Check if tag already exists
    existing_tag = db.query(models.Tag).filter(models.Tag.name == tag.name).first()
    if existing_tag:
        return existing_tag
    
    db_tag = models.Tag(name=tag.name)
    db.add(db_tag)
    db.commit()
    db.refresh(db_tag)
    return db_tag


# ============ USER PROFILE ENDPOINTS ============

@app.put("/api/users/{user_id}/profile", response_model=schemas.User)
def update_user_profile(
    user_id: int,
    profile_data: dict,
    request: Request,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """Update user profile (users can only update their own profile)"""
    # Check if user is updating their own profile
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    # Get user from database
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update allowed fields only
    allowed_fields = ['full_name', 'age', 'city', 'phone', 'occupation', 'pincode']
    for field in allowed_fields:
        if field in profile_data:
            setattr(db_user, field, profile_data[field])
    
    db.commit()
    db.refresh(db_user)
    
    # Log profile update
    log_access(db, current_user.id, "update_profile", request)
    
    return db_user


# ============ ADMIN ENDPOINTS ============

@app.post("/api/admin/create-admin", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_admin(
    user: schemas.UserCreate,
    request: Request,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Create a new admin user (admin only)"""
    # Check if user already exists
    db_user = db.query(models.User).filter(
        or_(models.User.email == user.email, models.User.username == user.username)
    ).first()
    
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered"
        )
    
    # Create new admin user
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        password_hash=hashed_password,
        role="admin"  # Force admin role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Log admin creation
    log_access(db, current_user.id, "create_admin", request, "user", db_user.id)
    
    return db_user


@app.put("/api/admin/users/{user_id}/role", response_model=schemas.User)
def update_user_role(
    user_id: int,
    role: str = Query(..., regex="^(admin|user)$"),
    request: Request = None,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Update a user's role (admin only)"""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Prevent admin from demoting themselves
    if db_user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )
    
    db_user.role = role
    db.commit()
    db.refresh(db_user)
    
    # Log role change
    log_access(db, current_user.id, "update_role", request, "user", db_user.id)
    
    return db_user


@app.get("/api/admin/users")
def get_all_users(
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Get all users with their books (admin only)"""
    users = db.query(models.User).all()
    result = []
    for user in users:
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "city": user.city,
            "phone": user.phone,
            "pincode": user.pincode,
            "occupation": user.occupation,
            "age": user.age,
            "books": [
                {
                    "id": book.id, 
                    "title": book.title, 
                    "file_name": book.file_name,
                    "word_count": book.content.word_count if book.content and book.content.word_count else 0,
                    "has_summary": bool(book.summaries),
                    "processing_status": book.processing_status
                }
                for book in user.books
            ]
        }
        result.append(user_data)
    return result


@app.put("/api/admin/users/{user_id}", response_model=schemas.User)
def admin_update_user(
    user_id: int,
    update_data: dict,
    request: Request,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Admin can update user profile fields (admin only)"""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    # Prevent admins from modifying their own role or deleting themselves here
    if db_user.id == current_user.id:
        # Allow updating some non-sensitive fields but avoid role changes here
        pass

    # Allowed fields for admin to update
    allowed = ["email", "username", "full_name", "age", "city", "phone", "pincode", "is_active"]
    for field in allowed:
        if field in update_data:
            setattr(db_user, field, update_data[field])

    db.commit()
    db.refresh(db_user)

    # Log admin update
    log_access(db, current_user.id, "admin_update_user", request, "user", db_user.id)

    return db_user


@app.delete("/api/admin/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_user(
    user_id: int,
    request: Request,
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Admin can delete a user (admin only). Prevent deleting self."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if db_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own admin account")

    # Log deletion
    log_access(db, current_user.id, "admin_delete_user", request, "user", db_user.id)

    # Deleting user will cascade to their books and related records
    db.delete(db_user)
    db.commit()

    return None


@app.get("/api/admin/logs", response_model=List[schemas.AccessLog])
def get_access_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: Optional[int] = Query(None),
    action: Optional[str] = Query(None),
    db: Session = Depends(deps.get_db),
    current_user: models.User = Depends(deps.require_admin)
):
    """Get access logs (admin only)"""
    query = db.query(models.AccessLog)
    
    if user_id:
        query = query.filter(models.AccessLog.user_id == user_id)
    if action:
        query = query.filter(models.AccessLog.action == action)
    
    logs = query.order_by(models.AccessLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs


# (Removed) Admin update endpoint — admins should not edit user profiles via API


# ============ SETUP ENDPOINTS (Remove in production) ============

@app.get("/api/setup/users")
def list_all_users_for_setup(db: Session = Depends(deps.get_db)):
    """List all users (NO AUTH - for setup only)"""
    users = db.query(models.User).all()
    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        }
        for user in users
    ]


@app.post("/api/setup/make-admin/{username}")
@app.get("/api/setup/make-admin/{username}")
def make_user_admin_setup(username: str, db: Session = Depends(deps.get_db)):
    """Promote user to admin (NO AUTH - for setup only)"""
    user = db.query(models.User).filter(models.User.username == username).first()
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{username}' not found")
    
    if user.role == "admin":
        return {"message": f"User '{username}' is already an admin", "user": user}
    
    user.role = "admin"
    db.commit()
    db.refresh(user)
    
    return {
        "message": f"Successfully promoted '{username}' to admin!",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role
        }
    }


# ============ ENHANCED SUMMARIZATION ENDPOINTS ============

@app.post("/api/books/summarize/advanced", response_model=schemas.SummarizationResponse)
async def generate_advanced_summary(
    request: schemas.SummarizationRequest,
    background_tasks: BackgroundTasks,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """
    Generate advanced summary with configurable options
    Uses preprocessing, chunking, and orchestration pipeline
    """
    import time
    from .orchestration import create_orchestrator
    from .config import SummarizationSettings
    
    start_time = time.time()
    
    # Get book
    book = db.query(models.Book).filter(models.Book.id == request.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permission
    if book.uploaded_by != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to summarize this book")
    
    # Get book content
    content = db.query(models.BookContent).filter(models.BookContent.book_id == book.id).first()
    if not content or not content.raw_text:
        raise HTTPException(status_code=400, detail="Book content not available")
    
    # Auto-detect model_type if model_name is 'simple'
    model_type = request.model_type
    model_name = request.model_name
    if model_name.lower() == 'simple':
        model_type = 'simple'
    
    # Create orchestrator config
    config_dict = {
        'model_type': model_type,
        'model_name': model_name,
        'summary_length': request.custom_max_length if request.summary_length_preset == 'custom' 
                         else {'short': 100, 'medium': 150, 'long': 250}.get(request.summary_length_preset, 150),
        'summary_min_length': 50,
        'style': request.style,
        'chunk_size': request.chunk_size,
        'chunk_overlap': request.chunk_overlap,
        'combine_method': request.combine_method,
        'device': 'cpu'  # Can be made configurable
    }
    
    try:
        import traceback
        print(f"DEBUG: Creating orchestrator with config: {config_dict}")
        
        # Use cached summarizer for the default model to avoid reloading
        cached_summarizer = None
        if model_type.lower() == 'huggingface' and model_name == 'sshleifer/distilbart-cnn-12-6':
            cached_summarizer = get_cached_summarizer(model_type, model_name, 'cpu')
            print("DEBUG: Using cached summarizer")
        
        # Create orchestrator and generate summary
        orchestrator = create_orchestrator(config_dict, summarizer=cached_summarizer)
        print(f"DEBUG: Orchestrator created, summarizing text of length {len(content.raw_text)}")
        result = orchestrator.summarize(content.raw_text)
        print(f"DEBUG: Summary result received")
        
        # Update book processing status
        book.processing_status = "completed"
        
        # Save or update summary
        existing_summary = db.query(models.Summary).filter(
            models.Summary.book_id == book.id
        ).first()
        
        if existing_summary:
            existing_summary.summary_text = result.final_summary
            existing_summary.model_used = request.model_name
            # Save chunk data as JSON
            existing_summary.chunk_data = json.dumps(result.chunk_summaries)
        else:
            new_summary = models.Summary(
                book_id=book.id,
                summary_text=result.final_summary,
                summary_length=request.summary_length_preset,
                summary_format=request.style,
                model_used=request.model_name,
                chunk_data=json.dumps(result.chunk_summaries)
            )
            db.add(new_summary)
        
        db.commit()
        
        processing_time = time.time() - start_time
        
        # Prepare response
        chunk_summaries_response = [
            schemas.ChunkSummaryInfo(
                chunk_id=cs['chunk_id'],
                summary=cs['summary'],
                original_length=cs['original_length'],
                summary_length=cs['summary_length'],
                start_position=cs['start_position'],
                end_position=cs['end_position']
            )
            for cs in result.chunk_summaries
        ]
        
        return schemas.SummarizationResponse(
            book_id=book.id,
            final_summary=result.final_summary,
            chunk_summaries=chunk_summaries_response,
            metadata=result.metadata,
            statistics=result.statistics,
            processing_time=processing_time
        )
        
    except Exception as e:
        import traceback
        print(f"ERROR in summarization: {str(e)}")
        print(f"Full traceback: {traceback.format_exc()}")
        book.processing_status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@app.post("/api/books/resummarize", response_model=schemas.SummarizationResponse)
async def resummarize_book(
    request: schemas.SummarizationRequest,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """
    Re-generate summary from existing chunks (FAST UPDATE).
    If no chunks exist, falls back to full API call logic or validation error.
    """
    import time
    from .orchestration import create_orchestrator
    
    start_time = time.time()
    
    # 1. Fetch existing summary for chunks
    summary_record = db.query(models.Summary).filter(
        models.Summary.book_id == request.book_id
    ).order_by(models.Summary.created_at.desc()).first()
    
    if not summary_record or not summary_record.chunk_data:
        # Fallback to full generation if no chunks found
        raise HTTPException(
            status_code=400, 
            detail="No cached chunks found. Please run full summarization first."
        )
        
    try:
        chunk_summaries = json.loads(summary_record.chunk_data)
        
        # 2. Create Orchestrator with new config
        config_dict = {
            'style': request.style,
            'combine_method': request.combine_method,
        }
        orchestrator = create_orchestrator(config_dict)
        
        # 3. Recombine
        result = orchestrator.recombine_summaries(chunk_summaries)
        
        # 4. Update DB
        summary_record.summary_text = result.final_summary
        summary_record.summary_format = request.style
        db.commit()
        
        processing_time = time.time() - start_time
        
        # Prepare response
        chunk_summaries_response = [
            schemas.ChunkSummaryInfo(
                chunk_id=cs.get('chunk_id', i),
                summary=cs.get('summary', ''),
                original_length=cs.get('original_length', 0),
                summary_length=cs.get('summary_length', 0),
                start_position=cs.get('start_position', 0),
                end_position=cs.get('end_position', 0)
            )
            for i, cs in enumerate(result.chunk_summaries)
        ]
        
        return schemas.SummarizationResponse(
            book_id=request.book_id,
            final_summary=result.final_summary,
            chunk_summaries=chunk_summaries_response,
            metadata=result.metadata,
            statistics=result.statistics,
            processing_time=processing_time
        )
        
    except Exception as e:
        print(f"ERROR in re-summarization: {e}")
        raise HTTPException(status_code=500, detail=f"Re-summarization failed: {str(e)}")


@app.post("/api/books/export")
async def export_summary(
    request: schemas.ExportRequest,
    current_user: models.User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """
    Export book summary to TXT or PDF format
    """
    from fastapi.responses import Response
    from .export_utils import create_export_manager
    
    # Get book
    book = db.query(models.Book).filter(models.Book.id == request.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Check permission
    if book.uploaded_by != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to export this book")
    
    # Get summary
    summary = db.query(models.Summary).filter(models.Summary.book_id == book.id).first()
    if not summary:
        raise HTTPException(status_code=404, detail="Summary not available for this book")
    
    # Prepare metadata
    metadata = {
        'title': book.title,
        'author': book.author or 'Unknown',
        'style': summary.summary_format,
        'statistics': {
            'original_length': db.query(models.BookContent).filter(
                models.BookContent.book_id == book.id
            ).first().word_count if db.query(models.BookContent).filter(
                models.BookContent.book_id == book.id
            ).first() else 0,
            'summary_length': len(summary.summary_text.split())
        }
    }
    
    # Get chunk summaries if requested
    chunk_summaries = []
    if request.include_chunk_summaries:
        chunks = db.query(models.BookChunk).filter(
            models.BookChunk.book_id == book.id
        ).order_by(models.BookChunk.chunk_index).all()
        
        chunk_summaries = [
            {
                'chunk_id': chunk.chunk_index,
                'summary': chunk.chunk_summary or '',
                'original_length': len(chunk.content.split()),
                'start_position': 0,
                'end_position': 0
            }
            for chunk in chunks
        ]
    
    # Create export manager
    export_manager = create_export_manager()
    
    try:
        if request.format == "txt":
            content = export_manager.export_to_txt(
                summary.summary_text,
                metadata if request.include_metadata else None,
                chunk_summaries if request.include_chunk_summaries else None,
                include_metadata=request.include_metadata,
                include_chunks=request.include_chunk_summaries
            )
            media_type = "text/plain"
        else:  # PDF
            content = export_manager.export_to_pdf(
                summary.summary_text,
                metadata if request.include_metadata else None,
                chunk_summaries if request.include_chunk_summaries else None,
                include_metadata=request.include_metadata,
                include_chunks=request.include_chunk_summaries
            )
            media_type = "application/pdf"
        
        filename = export_manager.generate_filename(book.title, request.format)
        
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.get("/api/models/available")
async def get_available_models():
    """Get list of available summarization models"""
    from .config import AppConfig
    
    models_info = []
    for model_name in AppConfig.AVAILABLE_MODELS:
        info = AppConfig.get_model_info(model_name)
        models_info.append({
            "model_name": model_name,
            **info
        })
    
    return {
        "models": models_info,
        "total": len(models_info)
    }


# ============ HEALTH CHECK ============

@app.get("/")
def read_root():
    return {
        "message": "Intelligent Book Summarization Platform API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

