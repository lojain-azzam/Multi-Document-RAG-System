# Multi-Document RAG System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**A professional Retrieval-Augmented Generation (RAG) system with multi-document support, modern UI, and LLM-powered question answering.**

[Features](#-features) • [Quick Start](#-quick-start) • [Documentation](#-documentation) • [Architecture](#-architecture)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Screenshots](#-screenshots)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Architecture](#-architecture)
- [Configuration](#-configuration)
- [API Endpoints](#-api-endpoints)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [License](#-license)

## 🎯 Overview

Multi-Document RAG System is a production-ready application that enables users to upload multiple documents, automatically index them using vector embeddings, and query them using natural language. The system uses Retrieval-Augmented Generation (RAG) to ensure answers are grounded in the actual document content, providing accuracy and traceability.

### Key Capabilities

- **Multi-Document Management**: Upload and manage multiple documents independently
- **Intelligent Indexing**: Automatic semantic chunking and vector embedding
- **Hybrid Search**: Combines semantic similarity and keyword matching
- **LLM Integration**: Powered by Groq API with strict context-only answering
- **Modern UI**: Dark-themed interface with 3D animations and smooth transitions
- **Per-Document Isolation**: Each document has its own vector collection

## 📸 Screenshots

### Documents List Page
The main page displays all uploaded documents as interactive 3D cards with hover effects.

![Documents List Page](docs/images/documents-list.png)

### Upload Page
Modern drag-and-drop interface for uploading documents with real-time progress feedback.

![Upload Page](docs/images/upload-page.png)

### Chat Interface
Query documents with natural language questions and view retrieved source chunks.

![Chat Interface](docs/images/chat-interface.png)

> **Note**: To add screenshots, save your images as:
> - `docs/images/documents-list.png` - Main documents list page
> - `docs/images/upload-page.png` - Document upload page  
> - `docs/images/chat-interface.png` - Document query/chat page

## ✨ Features

### Core Functionality
- ✅ **Multi-Format Support**: PDF, TXT, MD, and DOCX files
- ✅ **Automatic Indexing**: Documents are automatically chunked and embedded after upload
- ✅ **Semantic Search**: Vector-based similarity search for accurate retrieval
- ✅ **Hybrid Retrieval**: Combines semantic and keyword search for optimal results
- ✅ **Context-Aware Answers**: LLM generates answers strictly from retrieved chunks
- ✅ **Source Traceability**: View the exact chunks used to generate each answer

### User Interface
- 🎨 **Modern Dark Theme**: Premium aesthetic with emerald green accents
- 🎭 **3D Animations**: Parallax effects, hover tilts, and smooth transitions
- 📱 **Fully Responsive**: Works seamlessly on desktop, tablet, and mobile
- ⚡ **Real-time Feedback**: Upload progress, typing animations, and loading indicators
- 🎯 **Intuitive Design**: Clean, minimal interface with excellent UX

### Technical Features
- 🔒 **Isolated Collections**: Each document has its own Qdrant collection
- 🚀 **Efficient Chunking**: Sentence-aware chunking with overlap preservation
- 📊 **Metadata Tracking**: Comprehensive document and chunk metadata
- 🔍 **Keyword Highlighting**: Highlights relevant terms in retrieved chunks
- 🗑️ **Document Management**: Upload, view, delete, and reindex documents

## 🛠 Tech Stack

### Backend
- **Framework**: Flask 3.0+
- **Vector Database**: Qdrant (local storage)
- **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM**: Groq API (`llama-3.1-8b-instant`)
- **Text Processing**: `pypdf`, `python-docx`

### Frontend
- **HTML5/CSS3**: Modern web standards
- **JavaScript**: Vanilla JS (no frameworks)
- **Animations**: CSS keyframes and transforms
- **Responsive Design**: Mobile-first approach

### Infrastructure
- **Python**: 3.8+
- **Environment Management**: `python-dotenv`
- **Logging**: Python logging module

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Groq API key ([Get one here](https://console.groq.com/))

### Installation

1. **Clone the repository**:
   ```bash
   git clone git@github.com:lojain-azzam/Multi-Document-RAG-System.git
   cd Multi-Document-RAG-System
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your Groq API key:
   ```
   GROQ_API_KEY=your_api_key_here
   ```

5. **Run the application**:
   ```bash
   python run.py
   ```

6. **Access the web interface**:
   Open your browser and navigate to `http://localhost:5001`

### First Steps

1. **Upload a Document**: Go to the Upload page and drag & drop a PDF, TXT, MD, or DOCX file
2. **Wait for Indexing**: The document will be automatically processed and indexed
3. **Query the Document**: Click "Open Chat" on any document to start asking questions
4. **View Sources**: Check the "Retrieved Chunks" panel to see the source material used

## 📁 Project Structure

```
Multi-Document-RAG-System/
├── backend/
│   ├── app.py                 # Flask application and routes
│   ├── models/                # Core data models
│   │   ├── document_manager.py    # Document upload and metadata management
│   │   ├── chunker.py            # Text chunking logic
│   │   ├── embedder.py           # Vector embedding generation
│   │   ├── vector_store.py       # Qdrant integration
│   │   ├── retriever.py          # Hybrid retrieval logic
│   │   └── llm_client.py         # LLM API client
│   ├── services/              # Business logic services
│   │   ├── indexing_service.py   # Document indexing orchestration
│   │   └── query_service.py      # Query processing and answer generation
│   ├── templates/             # HTML templates
│   │   ├── index.html            # Documents list page
│   │   ├── upload.html           # Document upload page
│   │   └── document.html         # Document query interface
│   ├── static/                # Static assets
│   │   └── style.css             # All CSS styles and animations
│   └── data/                  # Data storage (gitignored)
│       ├── documents/            # Uploaded documents
│       └── uploads/              # Temporary uploads
├── Plans/                     # Documentation
│   ├── QUICKSTART.md            # Quick start guide
│   ├── PROJECT_SUMMARY.md       # Complete project overview
│   ├── BACKEND_README.md        # Backend architecture docs
│   └── MIGRATION_GUIDE.md       # Migration guide
├── run.py                     # Application entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## 🏗 Architecture

### System Flow

```
User Upload → Text Extraction → Chunking → Embedding → Vector Storage
                                                              ↓
User Question → Query Embedding → Similarity Search → Chunk Retrieval
                                                              ↓
                    LLM Prompt (Question + Chunks) → Answer Generation
```

### Key Components

1. **Document Manager**: Handles file uploads, text extraction, and metadata storage
2. **Chunker**: Splits text into semantic chunks (250 words, 40-word overlap)
3. **Embedder**: Converts text chunks to 384-dimensional vectors
4. **Vector Store**: Manages Qdrant collections (one per document)
5. **Retriever**: Implements hybrid search (semantic + keyword)
6. **Query Service**: Orchestrates retrieval and LLM answer generation
7. **LLM Client**: Interfaces with Groq API for answer generation

### Data Isolation

Each document is stored in its own Qdrant collection named `rag_doc_{document_id}`, ensuring:
- Complete isolation between documents
- Independent indexing and querying
- Easy document deletion (removes entire collection)

## ⚙️ Configuration

### Chunking Parameters
- **Chunk Size**: 250 words
- **Overlap**: 40 words
- **Strategy**: Sentence-aware chunking

### Embedding Model
- **Model**: `all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Provider**: Sentence Transformers

### LLM Configuration
- **Provider**: Groq API
- **Model**: `llama-3.1-8b-instant`
- **Max Tokens**: 1000
- **Temperature**: 0.7

### Retrieval Settings
- **Top K**: 5 chunks per query
- **Min Score**: 0.3 similarity threshold
- **Hybrid Weights**: 70% semantic, 30% keyword

### File Limits
- **Max File Size**: 16MB
- **Supported Formats**: `.pdf`, `.txt`, `.md`, `.docx`

## 📡 API Endpoints

### Document Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Documents list page |
| `GET` | `/upload` | Upload page |
| `GET` | `/document/<doc_id>` | Document query page |
| `POST` | `/api/upload` | Upload a document |
| `GET` | `/api/documents` | Get all documents |
| `GET` | `/api/document/<doc_id>` | Get document details |
| `DELETE` | `/api/document/<doc_id>` | Delete a document |

### Query & Indexing

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/query/<doc_id>` | Query a document |
| `POST` | `/api/reindex/<doc_id>` | Reindex a document |

### Example API Usage

**Upload Document**:
```bash
curl -X POST http://localhost:5001/api/upload \
  -F "file=@document.pdf"
```

**Query Document**:
```bash
curl -X POST http://localhost:5001/api/query/{doc_id} \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic?"}'
```

## 📚 Documentation

Comprehensive documentation is available in the `Plans/` directory:

- **[QUICKSTART.md](Plans/QUICKSTART.md)**: Step-by-step setup guide
- **[PROJECT_SUMMARY.md](Plans/PROJECT_SUMMARY.md)**: Complete system overview and architecture
- **[BACKEND_README.md](Plans/BACKEND_README.md)**: Backend implementation details
- **[MIGRATION_GUIDE.md](Plans/MIGRATION_GUIDE.md)**: Migration from previous versions

## 🔧 Development

### Running in Development Mode

The application runs with Flask debug mode enabled by default (`run.py`). This provides:
- Automatic code reloading on changes
- Detailed error messages
- Debug toolbar (if installed)

### Logging

Logs are written to `logs/rag_pipeline.log` and include:
- Document upload and indexing events
- Query processing details
- Error messages and stack traces
- Performance metrics

### Testing

To test the system:
1. Upload a test document (PDF, TXT, MD, or DOCX)
2. Wait for indexing to complete
3. Query the document with various questions
4. Verify answers are based on document content
5. Check retrieved chunks match the answers

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add comments for complex logic
- Update documentation for new features

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Qdrant](https://qdrant.tech/) for vector database technology
- [Groq](https://groq.com/) for LLM API services
- [Sentence Transformers](https://www.sbert.net/) for embedding models
- [Flask](https://flask.palletsprojects.com/) for the web framework

## 📧 Contact

For questions, issues, or contributions, please open an issue on GitHub.

---

<div align="center">

**Built with ❤️ for efficient document-based question answering**

⭐ Star this repo if you find it useful!

</div>
