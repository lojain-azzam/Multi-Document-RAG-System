# Migration Guide: Single-Document to Multi-Document RAG System

## Overview

The RAG system has been completely refactored from a single-document system to a professional multi-document RAG system with LLM integration.

## Key Changes

### 1. Architecture Restructure

**Before:**
```
rag/
├── core/
├── pipeline/
└── ...
app.py
```

**After:**
```
backend/
├── models/          # Core models
├── services/        # Business logic
├── templates/       # Frontend
├── static/         # CSS/JS
└── app.py          # Flask app
```

### 2. New Features

- ✅ Multi-document support (upload multiple files: PDF, TXT, MD, DOCX)
- ✅ Per-document Qdrant collections (`rag_doc_{doc_id}`)
- ✅ LLM integration (Groq API with Llama 3)
- ✅ Document management system
- ✅ Clean web UI with 3 pages (list, upload, query)

### 3. API Changes

**New Endpoints:**
- `POST /api/upload` - Upload document
- `GET /api/documents` - List all documents
- `GET /api/document/<id>` - Get document metadata
- `POST /api/query/<id>` - Query specific document
- `POST /api/reindex/<id>` - Reindex document

### 4. Configuration

**New Requirements:**
- `pypdf` - PDF text extraction
- `python-docx` - DOCX text extraction
- `groq` - LLM API client
- `python-dotenv` - Environment variables

**Environment Variables:**
- `GROQ_API_KEY` - Required for LLM queries

## Migration Steps

1. **Install new dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   # Add your GROQ_API_KEY to .env
   ```

3. **Run the new system**:
   ```bash
   python run.py
   # Or: python backend/app.py
   ```

4. **Access the web interface**:
   ```
   http://localhost:5001
   ```

## Data Migration

- Old data in `data/story_full.txt` and `data/chunks/` is not automatically migrated
- Old Qdrant collections are not migrated
- You can upload the old story file as a new document if needed

## Breaking Changes

1. **Import paths changed**: All imports now use `backend.models.*` and `backend.services.*`
2. **Single document → Multi-document**: System now supports multiple documents
3. **Answer generation**: Now uses LLM (Groq) instead of template-based answers
4. **Collection naming**: Collections are now `rag_doc_{doc_id}` instead of `rag_collection`

## New Workflow

1. **Upload documents** via web UI (`/upload`)
2. **View documents** at home page (`/`)
3. **Query documents** at `/document/<doc_id>`
4. **Reindex** if needed via API or UI

## File Locations

- **Documents**: `backend/data/documents/{doc_id}/`
- **Qdrant storage**: `backend/qdrant_storage/`
- **Logs**: `logs/rag_pipeline.log`
- **Templates**: `backend/templates/`
- **Static files**: `backend/static/`

## Testing

To test the new system:

1. Start the server: `python run.py`
2. Upload a test file (PDF, TXT, MD, or DOCX)
3. Wait for indexing to complete
4. Query the document
5. Verify answer and chunks are displayed

## Troubleshooting

**Issue**: Import errors
- **Solution**: Make sure you're running from project root and `backend/` is in Python path

**Issue**: Groq API errors
- **Solution**: Check `GROQ_API_KEY` is set in `.env` file

**Issue**: PDF extraction fails
- **Solution**: Install `pypdf`: `pip install pypdf`

**Issue**: DOCX extraction fails
- **Solution**: Install `python-docx`: `pip install python-docx`

**Issue**: Templates not found
- **Solution**: Make sure you're running from project root, not from `backend/` directory

