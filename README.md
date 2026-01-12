# 📚 Intelligent Book Summarization Platform

> AI-powered book summarization using NLP for quick insights and key idea extraction

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Week 1-2 Deliverables](#week-1-2-deliverables)
- [Future Enhancements](#future-enhancements)

## 🎯 Overview

This project provides an intelligent book summarization platform that helps students, researchers, and professionals quickly extract key insights from lengthy texts. Built with FastAPI and Streamlit, it offers a robust backend API with a user-friendly web interface.

### Expected Outcomes
- Working AI application that generates concise, meaningful summaries from book content
- Improved reading efficiency for users who need fast comprehension of large texts
- Simple, secure user interface for uploading text, viewing summaries, and managing books
- Documentation and test reports demonstrating functionality

## ✨ Features

### ✅ Implemented (Weeks 1-2)

#### 1. Text Input and Upload Module
- ✅ File upload (.txt, .pdf) with text extraction
- ✅ Paste text functionality
- ✅ Metadata capture (title, author, chapter)
- ✅ Comprehensive database schema
- ✅ Tag system for book categorization
- ✅ Search and filter for stored books

#### 2. Authentication & Access Control
- ✅ User registration and login
- ✅ JWT-based authentication
- ✅ Role-based access control (Admin/User)
- ✅ Secure password hashing
- ✅ Access logging system

#### 3. User Interface
- ✅ Responsive Streamlit web application
- ✅ File upload interface
- ✅ Text paste interface
- ✅ Book management (view, edit, delete)
- ✅ Search and filter functionality
- ✅ Admin dashboard

### 🚧 Coming Soon (Weeks 3-8)
- Data preprocessing & NLP integration
- AI-powered summarization (BART, T5, GPT)
- Chunking strategy for large texts
- Summary display with export options
- ROUGE metrics evaluation

## 📁 Project Structure

```
book summarizer/
├── app/
│   ├── main.py           # FastAPI application with all endpoints
│   ├── database.py       # Database configuration
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── auth.py           # Authentication utilities
│   ├── deps.py           # Dependency injection
│   ├── utils.py          # Utility functions
│   └── file_handler.py   # File upload and processing
│
├── tests/
│   └── test_api.py       # Comprehensive API tests
│
├── streamlit_app.py      # Streamlit frontend
├── requirements.txt      # Python dependencies
├── README.md            # This file
└── .env                 # Environment variables (create this)
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Navigate to Project
```bash
cd "c:\Users\prapu\OneDrive\Desktop\book summarizer"
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
# source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Create Environment File
Create a `.env` file in the project root:
```env
# API Configuration
API_URL=http://localhost:8000

# Database
DATABASE_URL=sqlite:///./book_summarizer.db

# Authentication
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 🏃 Running the Application

### Start the Backend API

```bash
# Make sure you're in the project directory
cd "c:\Users\prapu\OneDrive\Desktop\book summarizer"

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

**API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Start the Frontend (New Terminal)

```bash
# Open a new terminal and activate virtual environment
# Navigate to project directory
cd "c:\Users\prapu\OneDrive\Desktop\book summarizer"

# Start Streamlit app
streamlit run streamlit_app.py
```

The web interface will automatically open in your browser at: `http://localhost:8501`

## 📖 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT token |
| GET | `/api/auth/me` | Get current user info |

### Book Management Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/books/upload` | Upload book file (.txt, .pdf) |
| POST | `/api/books/` | Create book (paste content) |
| GET | `/api/books/` | Get all books (with search/filter) |
| GET | `/api/books/{id}` | Get specific book |
| PUT | `/api/books/{id}` | Update book |
| DELETE | `/api/books/{id}` | Delete book |

### Tag Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tags/` | Get all tags |
| POST | `/api/tags/` | Create new tag |

### Admin Endpoints (Admin Only)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/users` | Get all users |
| GET | `/api/admin/logs` | Get access logs |

## 🧪 Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test File
```bash
pytest tests/test_api.py -v
```

### Test Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

## ✅ Week 1-2 Deliverables

All deliverables for Weeks 1-2 have been completed:

### 1. Database Schema ✅
- User model with role-based access
- Book model with metadata
- BookContent model for storing text
- BookChunk model for text segmentation
- Tag system with many-to-many relationships
- AccessLog for tracking user actions
- Summary model for storing generated summaries

### 2. File Upload System ✅
- Support for .txt and .pdf files
- File validation (size, type, content)
- Text extraction from PDFs
- Sanitization and security checks
- Word count calculation

### 3. CRUD API Endpoints ✅
- Complete book management (Create, Read, Update, Delete)
- Search and filter functionality
- Tag management
- User-specific data access

### 4. Authentication & Authorization ✅
- User registration with validation
- JWT-based authentication
- Role-based access control (Admin/User)
- Password hashing with bcrypt
- Access logging system

### 5. User Interface ✅
- Login and registration pages
- File upload interface
- Text paste interface
- Book listing with search
- Book detail view with content display
- Edit and delete functionality
- Admin dashboard
- Responsive design

### 6. Testing ✅
- Authentication tests
- CRUD operation tests
- File upload tests
- Authorization tests
- Search and filter tests
- Admin functionality tests

## 📝 Usage Guide

### For Regular Users

1. **Register an Account**
   - Open the Streamlit app
   - Go to Register tab
   - Fill in your details (role: "user")
   - Click Register

2. **Upload a Book**
   - Login with your credentials
   - Navigate to "📤 Upload File" or "📝 Paste Text"
   - Provide book details and content
   - Select summary preferences
   - Submit

3. **View Your Books**
   - Navigate to "📚 My Books"
   - Use search/filter to find specific books
   - Click "View Details" to see full content
   - Edit or delete books as needed

### For Administrators

1. **Access Admin Dashboard**
   - Register with role: "admin"
   - Login and navigate to "⚙️ Admin"
   - View all users
   - Monitor access logs

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
- `API_URL`: Backend API URL
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: JWT secret key
- `ALGORITHM`: JWT algorithm (HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiry time

### Database
The application uses SQLite by default. For production:
- Use PostgreSQL or MySQL
- Update `DATABASE_URL` in `.env`
- Install appropriate database driver

## 🔐 Security Features

- Password hashing with bcrypt
- JWT token authentication
- Role-based access control
- SQL injection protection (SQLAlchemy ORM)
- File type validation
- File size limits
- Input sanitization
- CORS middleware

## 🐛 Troubleshooting

### Cannot connect to API
- Ensure FastAPI server is running on port 8000
- Check `API_URL` in Streamlit app matches backend URL

### Database errors
- Delete `book_summarizer.db` to reset database
- Restart the FastAPI server

### Import errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again

## 📚 Tech Stack

- **Backend**: FastAPI 0.104+, SQLAlchemy 2.0+
- **Frontend**: Streamlit 1.28+
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: JWT with python-jose, bcrypt
- **File Processing**: PyPDF2 for PDF extraction
- **Testing**: pytest, httpx
- **API Documentation**: Swagger UI, ReDoc

## 🔮 Future Enhancements (Weeks 3-8)

### Weeks 3-4: Data Preprocessing & AI Integration
- Text cleaning and normalization
- Tokenization and sentence segmentation
- Chunking strategy for large texts
- Hugging Face Transformers integration (BART, T5)
- Summary generation orchestration

### Weeks 5-6: Enhanced UI & Export Features
- Real-time progress tracking
- Summary comparison view
- Export to PDF
- Copy to clipboard
- Chunk visualization

### Weeks 7-8: Testing & Deployment
- ROUGE metric evaluation
- End-to-end testing
- Cloud deployment (Heroku, AWS, Azure)
- Performance optimization
- User documentation

## 📄 License

MIT License - feel free to use this project for learning and development.

## 👥 Contributors

Developed as part of the Intelligent Book Summarization Platform project.

## 📞 Support

For issues or questions:
1. Check this README
2. Review API documentation at `/docs`
3. Check test files for usage examples

---

**Status**: ✅ Weeks 1-2 Complete | 🚧 Weeks 3-8 In Progress

Last Updated: January 4, 2026

