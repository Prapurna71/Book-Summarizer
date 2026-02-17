# 📚 Intelligent Book Summarization Platform

> **Professional-grade AI-powered book summarization using NLP and advanced Transformers for quick insights, key idea extraction, and quality evaluation.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)](https://streamlit.io/)
[![Transformers](https://img.shields.io/badge/🤗_Transformers-4.35+-FFD21E.svg)](https://huggingface.co/transformers/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/Tests-Passing-success.svg)]()

---

## 📖 Overview

The **Intelligent Book Summarization Platform** is a professional-grade application designed to help students, researchers, and professionals digest large volumes of text efficiently. By leveraging state-of-the-art Natural Language Processing (NLP) models—including BART, PEGASUS, and T5—this platform transforms lengthy books and documents into concise, meaningful summaries with quality evaluation metrics.

The system features a robust **FastAPI backend** for heavy-lifting NLP tasks and a beautiful, responsive **Streamlit frontend** for a seamless user experience.

### 🌟 Key Capabilities

| Feature | Description |
|---------|-------------|
| **Multi-Model AI** | BART, PEGASUS, T5, DistilBART transformers |
| **Quality Metrics** | ROUGE-1, ROUGE-2, ROUGE-L evaluation |
| **Multi-Level Summaries** | Executive, detailed, and key points |
| **Smart Preprocessing** | Key phrase & named entity extraction |
| **Professional Export** | Beautifully formatted PDF reports |
| **Real-time Progress** | Animated processing indicators |

---

## ✨ Features

### 🧠 AI Summarization Engine

*   **Multi-Model Support**: Choose from BART (default), PEGASUS, T5, and DistilBART
*   **Quality Enhancement**:
    *   Repetition penalty to avoid redundant text
    *   Diversity penalty for varied output
    *   Key entity preservation during summarization
    *   Post-processing cleanup for professional output
*   **Extractive Fallback**: TF-IDF based simple summarizer when models unavailable

### 📊 Quality Evaluation (ROUGE Metrics)

```python
from app.evaluation import SummaryEvaluator

evaluator = SummaryEvaluator()
metrics = evaluator.evaluate(generated_summary, reference_summary)
# Returns: rouge_1, rouge_2, rouge_l, coherence, coverage, brevity
```

*   **ROUGE-1**: Unigram overlap measurement
*   **ROUGE-2**: Bigram overlap for phrase-level quality
*   **ROUGE-L**: Longest Common Subsequence for fluency
*   **Coherence Score**: Measures summary flow and structure
*   **Coverage Score**: Evaluates information retention
*   **Brevity Score**: Assesses compression efficiency

### 📚 Multi-Level Summarization

Generate hierarchical summaries for different use cases:

```python
from app.multi_level_summary import MultiLevelSummarizer

summarizer = MultiLevelSummarizer(model)
result = summarizer.generate_multi_level_summary(text)
# Returns: executive_summary, detailed_summary, key_points, key_themes
```

| Level | Description | Use Case |
|-------|-------------|----------|
| **Executive Summary** | 2-3 sentence overview | Quick reference |
| **Detailed Summary** | Full summarization | Deep understanding |
| **Key Points** | Bullet-point insights | Study notes |
| **Key Themes** | Main topics identified | Topic mapping |

### 🔬 Advanced Preprocessing

*   **Key Phrase Extraction**: Identifies important phrases using TF-IDF
*   **Named Entity Recognition**: Extracts people, organizations, locations
*   **Smart Sentence Segmentation**: Handles abbreviations (Mr., Dr., etc.)
*   **Language Detection**: Automatic language identification
*   **Text Cleaning**: Removes noise while preserving meaning

### 💾 Professional PDF Export

Beautifully formatted PDF reports with:
*   Custom typography and professional styling
*   Statistics cards with visual metrics
*   Executive summary highlight box
*   Key points with bullet formatting
*   Multi-level summary sections
*   Metadata and timestamp footer

### 💻 User Interface

*   **Progress Manager**: Animated step-by-step processing indicators
*   **Quality Metrics Display**: Visual score cards with color coding
*   **Multi-Level Summary Tabs**: Easy navigation between summary levels
*   **Error Handling**: Professional error messages with suggestions
*   **Comparison View**: Side-by-side original vs. summary

---

## 🛠️ Project Structure

```bash
book-summarizer/
├── app/
│   ├── main.py              # FastAPI entry point & routes
│   ├── orchestration.py     # Summarization pipeline coordinator
│   ├── summarizer.py        # AI model wrapper & factory
│   ├── evaluation.py        # ROUGE metrics & quality scoring
│   ├── multi_level_summary.py # Hierarchical summarization
│   ├── chunking.py          # Smart text segmentation
│   ├── preprocessing.py     # NLP cleaning, key phrases, NER
│   ├── export_utils.py      # Professional PDF/TXT export
│   ├── file_handler.py      # Secure file upload/processing
│   ├── auth.py              # JWT authentication
│   ├── models.py            # Database schema (SQLAlchemy)
│   ├── schemas.py           # Pydantic request/response models
│   ├── config.py            # Configuration management
│   ├── streamlit_components.py # Enhanced UI components
│   └── utils.py             # Utility functions
├── tests/
│   └── test_summarization.py # Comprehensive test suite
├── streamlit_app.py         # Interactive Frontend
├── requirements.txt         # Dependencies
├── migrate_db.py            # Database migration script
└── README.md                # Documentation
```

---

## 🚀 Getting Started

### Prerequisites
*   Python 3.8 or higher
*   Git
*   8GB+ RAM recommended for transformer models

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
    SECRET_KEY=your_secure_secret_key_here
    ALGORITHM=HS256
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ```

5.  **Initialize Database**
    ```bash
    python migrate_db.py
    ```

---

## 🏃 Running the Application

This project uses a split-architecture approach. Run Backend and Frontend in separate terminals.

### 1. Start the Backend (API)
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
> 📚 API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
> 📘 ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 2. Start the Frontend (UI)
```bash
streamlit run streamlit_app.py
```
> 🌐 Web App: [http://localhost:8501](http://localhost:8501)

---

## 🔌 API Reference

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register` | POST | Register new user |
| `/api/auth/login` | POST | Login and get JWT token |
| `/api/auth/me` | GET | Get current user info |

### Summarization

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/summarize` | POST | Summarize text directly |
| `/api/books/{id}/summarize` | POST | Summarize uploaded book |
| `/api/books/export` | POST | Export summary as PDF/TXT |

### Books Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/books` | GET | List user's books |
| `/api/books` | POST | Upload new book |
| `/api/books/{id}` | GET | Get book details |
| `/api/books/{id}` | DELETE | Delete book |

### Example: Summarize Text

```python
import requests

response = requests.post(
    "http://localhost:8000/api/summarize",
    json={
        "text": "Your long text here...",
        "config": {
            "model_type": "huggingface",
            "model_name": "facebook/bart-large-cnn",
            "summary_length_preset": "medium",
            "style": "paragraph"
        }
    },
    headers={"Authorization": "Bearer YOUR_TOKEN"}
)

result = response.json()
print(result["final_summary"])
```

---

## 🧪 Testing

Comprehensive test suite covering all modules:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test class
pytest tests/test_summarization.py::TestTextPreprocessor -v
```

### Test Coverage

| Module | Tests | Coverage |
|--------|-------|----------|
| Preprocessing | 8 | ✅ |
| Chunking | 6 | ✅ |
| Summarization | 10 | ✅ |
| Evaluation | 8 | ✅ |
| Multi-Level | 5 | ✅ |
| Integration | 4 | ✅ |

---

## 📚 Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| **Backend** | FastAPI | 0.104.1 |
| **Frontend** | Streamlit | 1.28.2 |
| **NLP Engine** | Hugging Face Transformers | 4.35+ |
| **Database** | SQLAlchemy + PostgreSQL/SQLite | 2.0.23 |
| **Auth** | python-jose + bcrypt | JWT |
| **PDF Export** | ReportLab | 4.0+ |
| **PDF Parsing** | PyPDF2 | 3.0.1 |
| **Testing** | Pytest + Coverage | 7.0+ |

---

## 🔮 Roadmap

- [x] **Core Platform**: Auth, Database, CRUD operations
- [x] **NLP Pipeline**: Preprocessing, Chunking, Summarization
- [x] **UI/UX**: Dashboard, Visualization, Export tools
- [x] **ROUGE Metrics**: Quality evaluation for summaries
- [x] **Multi-Level Summaries**: Executive, detailed, key points
- [x] **Key Phrase Extraction**: Important phrase identification
- [x] **Professional PDF Export**: Beautifully formatted reports
- [x] **Comprehensive Testing**: Full test suite
- [ ] **Cloud Deployment**: Docker support, AWS/Azure configs
- [ ] **Social Features**: Share summaries with other users
- [ ] **API Rate Limiting**: Production-ready throttling
- [ ] **Batch Processing**: Multiple document summarization

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Support

If you encounter any issues:

1. ✅ Verify your virtual environment is active
2. ✅ Ensure both Backend (port 8000) and Frontend (port 8501) are running
3. ✅ Check dependencies are installed (`pip install -r requirements.txt`)
4. ✅ Verify `.env` file is configured correctly

For further assistance, please open an issue in the repository.

---

<div align="center">
  <b>Built with ❤️ using FastAPI, Streamlit, and Hugging Face Transformers</b>
</div>
