# 📚 Intelligent Book Summarization Platform

> **AI-powered book summarization using NLP and advanced Transformers for quick insights and key idea extraction.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)](https://streamlit.io/)
[![Transformers](https://img.shields.io/badge/🤗_Transformers-4.35+-FFD21E.svg)](https://huggingface.co/transformers/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

---

## 📖 Overview

The **Intelligent Book Summarization Platform** is a cutting-edge application designed to help students, researchers, and professionals digest large volumes of text efficiently. By leveraging state-of-the-art Natural Language Processing (NLP) models—including BART, PEGASUS, and T5—this platform transforms lengthy books and documents into concise, meaningful summaries.

The system features a robust **FastAPI backend** for heavy-lifting NLP tasks and a beautiful, responsive **Streamlit frontend** for a seamless user experience.

### 🌟 Key Capabilities
*   **Intelligent Summarization**: Extracts key insights using advanced Transformer models.
*   **Smart Chunking**: Automatically handles large texts by preserving sentence boundaries and context.
*   **Customizable Outputs**: Choose summary length, style (paragraph, bullets, numbered), and more.
*   **Format Support**: Upload PDF or TXT files, or paste text directly.
*   **Export Ready**: Download summaries as professional PDFs or formatted text files.

---

## ✨ Features

### 🧩 Core Functionality
*   **Multi-Model Support**: Switch between BART (default), PEGASUS, T5, and DistilBART to find the best summarization style for your needs.
*   **Advanced Preprocessing**:
    *   Automatic language detection and cleaning.
    *   Smart text chunking with configurable overlap to maintain context.
    *   Sentence-boundary preservation.
*   **Orchestration Pipeline**: Seamlessly pipelines preprocessing -> chunking -> summarization -> combination -> post-processing.

### 💻 User Interface
*   **Modern Dashboard**: Glassmorphism-inspired UI with smooth transitions and responsive layout.
*   **Interactive Controls**: Real-time adjustment of summary parameters (length, temperature, beam search).
*   **Visualization**: View compression ratios, text statistics, and processing progress in real-time.
*   **Library Management**: Upload, organize, search, and filter your book collection.

### 🔐 Security & Management
*   **Secure Auth**: JWT-based authentication with role-based access control (Admin/User).
*   **Data Safety**: Encrypted passwords and secure file handling.
*   **Admin Tools**: dedicated dashboard for user management and access logs.

---

## 🛠️ Project Structure

```bash
book-summarizer/
├── app/
│   ├── main.py           # FastAPI entry point
│   ├── orchestration.py  # Summarization pipeline logic
│   ├── summarizer.py     # Model wrapper & factory
│   ├── chunking.py       # Smart text segmentation
│   ├── preprocessing.py  # NLP cleaning & stats
│   ├── file_handler.py   # Secure file upload/processing
│   ├── auth.py           # JWT authentication
│   ├── models.py         # Database schema (SQLAlchemy)
│   └── ...
├── tests/                # Comprehensive test suite
├── streamlit_app.py      # Interactive Frontend
├── requirements.txt      # Dependencies
└── README.md             # Documentation
```

---

## 🚀 Getting Started

### Prerequisites
*   Python 3.8 or higher
*   Git

### Installation

1.  **Clone the repository**
    ```bash
    git clone <repository-url>
    cd book-summarizer
    ```

2.  **Create a virtual environment**
    ```bash
    python -m venv venv
    
    # Windows
    venv\Scripts\activate
    
    # Linux/MacOS
    source venv/bin/activate
    ```

3.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment**
    Create a `.env` file in the root directory:
    ```env
    API_URL=http://localhost:8000
    DATABASE_URL=sqlite:///./book_summarizer.db
    SECRET_KEY=your_secure_secret_key
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```

---

## 🏃 Running the Application

This project uses a split-architecture approach. You will need to run the Backend and Frontend in separate terminals.

### 1. Start the Backend (API)
The backend handles all logic, database interactions, and AI processing.

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
> API Docs available at: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Start the Frontend (UI)
The frontend provides the interactive web interface. Open a new terminal:

```bash
streamlit run streamlit_app.py
```
> The app will open automatically at: [http://localhost:8501](http://localhost:8501)

---

## 🧪 Testing

The project includes a comprehensive test suite using `pytest`.

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html
```

---

## 📚 Technology Stack

| Component | Technology | Description |
|-----------|------------|-------------|
| **Backend** | **FastAPI** | High-performance async API |
| **Frontend** | **Streamlit** | Rapid data app development |
| **NLP Engine** | **Hugging Face** | Transformers (BART, T5, Pegasus) |
| **Database** | **SQLAlchemy** | ORM for SQLite/PostgreSQL |
| **Auth** | **JWT / Bcrypt** | Secure stateless authentication |
| **Processing** | **PyPDF2 / Torch** | PDF extraction & Tensor computation |
| **DevOps** | **Pytest / Docker** | Testing & Containerization (planned) |

---

## 🔮 Roadmap

- [x] **Core Platform**: Auth, DB, CRUD operations.
- [x] **NLP Pipeline**: Preprocessing, Chunking, Summarization.
- [x] **UI/UX**: Dashboard, Visualization, Export tools.
- [ ] **Advanced Metrics**: ROUGE score evaluation for summaries.
- [ ] **Cloud Deployment**: Docker support and cloud configurations (AWS/Azure).
- [ ] **Social Features**: Share summaries with other users.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

### 📞 Support

If you encounter any issues, please verify:
1.  Your virtual environment is active.
2.  Both Backend (port 8000) and Frontend (port 8501) are running.
3.  Dependencies are installed correctly (`pip install -r requirements.txt`).

For further assistance, please open an issue in the repository.
