# Multi-Document RAG System - Project Summary

## 🎯 Project Overview

A professional multi-document RAG (Retrieval-Augmented Generation) system that allows users to upload multiple PDF/TXT documents, index them separately, and query them individually using LLM-powered answers.

## 🏗️ Architecture

### Backend Structure

```
backend/
├── app.py                    # Flask application (main entry point)
├── models/                   # Core data models
│   ├── document_manager.py   # Document upload, storage, text extraction
│   ├── chunker.py           # Text chunking (250 words, 40 overlap)
│   ├── embedder.py          # Embedding generation (all-MiniLM-L6-v2)
│   ├── vector_store.py      # Qdrant vector database integration
│   ├── retriever.py         # Hybrid retrieval (semantic + keyword)
│   ├── llm_client.py        # Groq LLM client (Llama 3)
│   └── exceptions.py        # Custom exceptions
├── services/                # Business logic services
│   ├── indexing_service.py  # Document indexing pipeline
│   └── query_service.py     # Query processing with LLM
├── templates/               # HTML templates
│   ├── index.html          # Document list page
│   ├── upload.html         # Upload page
│   └── document.html       # Query interface
└── static/                 # Static assets
    └── style.css           # Stylesheet
```

### Data Storage

```
backend/data/documents/
└── {doc_id}/
    ├── raw.pdf (or raw.txt)  # Original uploaded file
    └── extracted.txt         # Extracted text

backend/qdrant_storage/       # Qdrant database
└── {collection_name}/        # Per-document collections
```

## 🔄 Workflow

### 1. Document Upload
- User uploads PDF or TXT file via web UI
- Document is saved to `backend/data/documents/{doc_id}/`
- Text is extracted (PDF → pypdf, TXT → direct read)
- Extracted text saved to `extracted.txt`

### 2. Document Indexing
- Text is chunked: 250 words per chunk, 40-word overlap
- Sentence-aware chunking preserves context
- Each chunk is embedded using `all-MiniLM-L6-v2` (384D)
- Embeddings stored in Qdrant collection: `rag_doc_{doc_id}`
- Metadata stored with each chunk

### 3. Query Processing
- User asks question about specific document
- Question is embedded using same model
- Hybrid retrieval finds top 5 chunks:
  - Semantic search (70% weight)
  - Keyword boosting (30% weight)
- Chunks + question sent to Groq LLM (Llama 3)
- LLM generates answer using only provided chunks
- Answer + chunks displayed to user

## 🛠️ Technology Stack

### Backend
- **Flask 3.0+** - Web framework
- **Qdrant** - Vector database (local storage)
- **Sentence Transformers** - Embedding model (`all-MiniLM-L6-v2`)
- **Groq API** - LLM provider (Llama 3 8B)
- **pypdf** - PDF text extraction

### Frontend
- **HTML5/CSS3** - Clean, minimal UI
- **Vanilla JavaScript** - No frameworks
- **Responsive Design** - Mobile-friendly

## 📋 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Document list page |
| GET | `/upload` | Upload page |
| GET | `/document/<id>` | Document query page |
| POST | `/api/upload` | Upload document |
| GET | `/api/documents` | Get all documents |
| GET | `/api/document/<id>` | Get document metadata |
| POST | `/api/query/<id>` | Query document |
| POST | `/api/reindex/<id>` | Reindex document |

## ⚙️ Configuration

### Chunking
- **Chunk size**: 250 words
- **Overlap**: 40 words (16%)
- **Method**: Sentence-aware word-count chunking

### Embeddings
- **Model**: `all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Batch size**: 32

### Retrieval
- **Top K**: 5 chunks
- **Min score**: 0.3
- **Hybrid search**: 70% semantic + 30% keyword

### LLM
- **Provider**: Groq
- **Model**: `llama3-8b-8192`
- **Max tokens**: 1000
- **Temperature**: 0.7

## 🚀 Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add GROQ_API_KEY
   ```

3. **Run the application**:
   ```bash
   python run.py
   ```

4. **Access web interface**:
   ```
   http://localhost:5001
   ```

## 📝 Key Features

✅ **Multi-Document Support** - Upload and manage multiple documents  
✅ **Per-Document Indexing** - Each document has its own Qdrant collection  
✅ **LLM-Powered Answers** - Uses Groq API for answer generation  
✅ **Hybrid Search** - Combines semantic and keyword search  
✅ **PDF & TXT Support** - Handles both file types  
✅ **Clean UI** - Minimal, modern web interface  
✅ **Error Handling** - Comprehensive error handling and logging  
✅ **Reindexing** - Ability to reindex documents  

## 🔐 Environment Variables

- `GROQ_API_KEY` (required) - Groq API key for LLM
- `QDRANT_URL` (optional) - Remote Qdrant URL

## 📊 Data Flow Example

**Query**: "What is the main topic?"

1. Question embedded → 384D vector
2. Semantic search in `rag_doc_{doc_id}` → top 20 candidates
3. Keyword boosting → reorder by relevance
4. Filter by min_score (0.3) → top 5 chunks
5. Format prompt with chunks + question
6. Send to Groq LLM → generate answer
7. Return answer + chunks to user

## 🎨 UI Pages

1. **Document List** (`/`) - View all uploaded documents
2. **Upload** (`/upload`) - Upload new documents
3. **Document Query** (`/document/<id>`) - Query specific document

## 📦 Dependencies

```
flask>=3.0.0
sentence-transformers>=2.2.0
numpy>=1.24.0
torch>=2.0.0
transformers>=4.30.0
qdrant-client>=1.7.0
tqdm>=4.65.0
pypdf>=3.0.0
groq>=0.4.0
python-dotenv>=1.0.0
```

## 🔍 Key Design Decisions

1. **Per-Document Collections**: Each document gets its own Qdrant collection for isolation
2. **Hybrid Retrieval**: Combines semantic similarity with keyword matching
3. **LLM Integration**: Uses Groq for fast, cost-effective answer generation
4. **Sentence-Aware Chunking**: Preserves context better than simple word-count
5. **Clean Architecture**: Separated models, services, and presentation layers

## 📈 Performance

- **Indexing**: ~5-10 seconds per document (depends on size)
- **Query**: ~1-3 seconds (includes LLM generation)
- **Storage**: ~2-5 MB per document (Qdrant + files)

## 🐛 Troubleshooting

**Import errors**: Run from project root, not from `backend/` directory  
**Groq errors**: Check `GROQ_API_KEY` in `.env` file  
**PDF errors**: Install `pypdf`: `pip install pypdf`  
**Template errors**: Ensure Flask app is run from project root  

## 📚 Documentation

- `backend/README.md` - Backend documentation
- `MIGRATION_GUIDE.md` - Migration from old system
- `PROJECT_SUMMARY.md` - This file

## ✨ Future Enhancements

- [ ] Support for more file types (DOCX, etc.)
- [ ] User authentication
- [ ] Document versioning
- [ ] Query history
- [ ] Export functionality
- [ ] Advanced filtering options
- [ ] Multi-document queries

