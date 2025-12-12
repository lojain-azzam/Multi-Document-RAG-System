# Multi-Document RAG System

A professional multi-document RAG (Retrieval-Augmented Generation) system built with Python, Flask, Qdrant, and Groq.

## Features

- **Multi-Document Support**: Upload and manage multiple documents (PDF, TXT, MD, DOCX)
- **Per-Document Indexing**: Each document gets its own Qdrant collection
- **LLM-Powered Answers**: Uses Groq API (Llama 3) for answer generation
- **Hybrid Search**: Combines semantic and keyword search for better retrieval
- **Clean UI**: Minimal, modern web interface

## Project Structure

```
backend/
├── app.py                    # Flask application
├── models/                   # Core models
│   ├── document_manager.py   # Document upload & management
│   ├── chunker.py           # Text chunking
│   ├── embedder.py          # Embedding generation
│   ├── vector_store.py      # Qdrant integration
│   ├── retriever.py         # Hybrid retrieval
│   └── llm_client.py        # Groq LLM client
├── services/                 # Business logic
│   ├── indexing_service.py   # Document indexing
│   └── query_service.py     # Query processing
├── templates/                # HTML templates
│   ├── index.html           # Document list
│   ├── upload.html          # Upload page
│   └── document.html        # Query interface
├── static/                  # Static files
│   └── style.css            # Styles
└── data/                    # Data storage
    └── documents/           # Uploaded documents
        └── {doc_id}/
            ├── raw.pdf/txt/md/docx
            └── extracted.txt
```

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

3. **Run the application**:
   ```bash
   # From project root
   python backend/app.py
   ```

4. **Access the web interface**:
   ```
   http://localhost:5001
   ```

## API Endpoints

- `GET /` - Document list page
- `GET /upload` - Upload page
- `GET /document/<doc_id>` - Document query page
- `POST /api/upload` - Upload a document
- `GET /api/documents` - Get all documents
- `GET /api/document/<doc_id>` - Get document metadata
- `POST /api/query/<doc_id>` - Query a document
- `POST /api/reindex/<doc_id>` - Reindex a document

## Configuration

### Chunking
- Chunk size: 250 words
- Overlap: 40 words (16%)
- Sentence-aware chunking

### Embeddings
- Model: `all-MiniLM-L6-v2` (384 dimensions)
- Batch size: 32

### Retrieval
- Top K: 5 chunks
- Min score: 0.3
- Hybrid search: 70% semantic + 30% keyword

### LLM
- Provider: Groq
- Model: `llama-3.1-8b-instant`
- Max tokens: 1000
- Temperature: 0.7

## Usage

1. **Upload a document**:
   - Go to `/upload`
   - Select a file (PDF, TXT, MD, or DOCX)
   - Document will be automatically indexed

2. **Query a document**:
   - Go to `/document/<doc_id>`
   - Enter your question
   - View the answer and retrieved chunks

3. **Manage documents**:
   - View all documents at `/`
   - Reindex documents if needed

## Environment Variables

- `GROQ_API_KEY`: Your Groq API key (required)
- `QDRANT_URL`: Optional remote Qdrant URL

## Notes

- Documents are stored in `backend/data/documents/`
- Qdrant collections are stored in `backend/qdrant_storage/`
- Each document gets its own collection: `rag_doc_{doc_id}`
- Maximum file size: 16MB

