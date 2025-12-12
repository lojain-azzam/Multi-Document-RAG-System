# Multi-Document RAG System

A professional multi-document RAG (Retrieval-Augmented Generation) system with modern dark-themed UI, 3D animations, and LLM-powered answers.

## 🚀 Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY to .env
   ```

3. **Run the application**:
   ```bash
   python run.py
   ```

4. **Access the web interface**:
   ```
   http://localhost:5001
   ```

## 📁 Project Structure

```
RAG project/
├── backend/                 # Main application
│   ├── app.py              # Flask application
│   ├── models/             # Core models
│   │   ├── document_manager.py
│   │   ├── chunker.py
│   │   ├── embedder.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   └── llm_client.py
│   ├── services/           # Business logic
│   │   ├── indexing_service.py
│   │   └── query_service.py
│   ├── templates/          # HTML templates
│   ├── static/             # CSS & assets
│   └── data/               # Document storage
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## ✨ Features

- **Multi-Document Support**: Upload and manage multiple documents (PDF, TXT, MD, DOCX)
- **Per-Document Indexing**: Each document gets its own Qdrant collection
- **LLM-Powered Answers**: Uses Groq API (Llama 3) for answer generation
- **Modern UI**: Dark theme with 3D animations and smooth transitions
- **Hybrid Search**: Combines semantic and keyword search for better retrieval

## 📚 Documentation

- `QUICKSTART.md` - Quick start guide
- `PROJECT_SUMMARY.md` - Complete project overview
- `MIGRATION_GUIDE.md` - Migration from old system
- `backend/README.md` - Backend documentation

## 🔧 Configuration

- **Chunking**: 250 words per chunk, 40-word overlap
- **Embeddings**: all-MiniLM-L6-v2 (384 dimensions)
- **LLM**: Groq API with llama-3.1-8b-instant
- **Vector DB**: Qdrant (local storage)

## 📝 License

This project is provided as-is for educational and demonstration purposes.
