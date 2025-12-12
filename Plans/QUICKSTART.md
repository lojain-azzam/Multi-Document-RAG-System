# Quick Start Guide

## Prerequisites

- Python 3.8+
- Groq API key (get from https://console.groq.com/)

## Setup (5 minutes)

1. **Clone/Navigate to project**:
   ```bash
   cd "RAG project"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

4. **Run the application**:
   ```bash
   python run.py
   ```

5. **Open browser**:
   ```
   http://localhost:5001
   ```

## First Steps

1. **Upload a document**:
   - Click "Upload" in navigation
   - Select a file (PDF, TXT, MD, or DOCX)
   - Wait for indexing (progress bar will show)

2. **Query the document**:
   - Click on the document in the list
   - Enter your question
   - View the answer and retrieved chunks

## Example Queries

- "What is the main topic of this document?"
- "Summarize the key points"
- "What are the main conclusions?"
- "Explain the methodology"

## Troubleshooting

**Port 5001 already in use?**
- Change port in `run.py` or `backend/app.py`

**Groq API error?**
- Check `GROQ_API_KEY` in `.env` file
- Verify API key is valid at https://console.groq.com/

**PDF extraction fails?**
- Install pypdf: `pip install pypdf`

**DOCX extraction fails?**
- Install python-docx: `pip install python-docx`

**Import errors?**
- Make sure you're running from project root
- Check Python path includes project root

## File Structure

```
RAG project/
├── run.py                 # Run script
├── backend/
│   ├── app.py            # Flask app
│   ├── models/           # Core models
│   ├── services/         # Services
│   ├── templates/        # HTML pages
│   └── static/           # CSS
├── requirements.txt       # Dependencies
└── .env                  # Environment variables
```

## Next Steps

- Upload multiple documents
- Query different documents
- Explore the retrieved chunks
- Check logs in `logs/rag_pipeline.log`

