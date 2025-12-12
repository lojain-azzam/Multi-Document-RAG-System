# Project Summary

## 1. Overview

This system implements a Retrieval-Augmented Generation (RAG) architecture that enables users to query documents through natural language questions. The core concept follows a structured pipeline:

1. **Document Upload**: Users upload documents in supported formats (PDF, TXT, MD, DOCX) through a web interface.

2. **Text Extraction**: The system extracts raw text content from the uploaded document, handling different file formats appropriately.

3. **Text Chunking**: The extracted text is intelligently split into smaller, manageable chunks. These chunks preserve semantic meaning by respecting sentence boundaries and maintaining context through overlapping segments.

4. **Vector Embedding**: Each text chunk is converted into a high-dimensional vector representation that captures its semantic meaning. These vectors enable mathematical similarity comparisons between text pieces.

5. **Storage**: The vector representations, along with their original text and metadata, are stored in a specialized database optimized for similarity search operations.

6. **Question Answering**: When a user asks a question, the system:
   - Converts the question into a vector representation
   - Searches for the most semantically similar chunks
   - Retrieves the top-matching chunks
   - Sends both the question and retrieved chunks to a language model
   - The language model generates an answer based strictly on the provided context
   - Returns the answer along with the source chunks used

This approach ensures that answers are grounded in the actual document content, reducing hallucinations and providing traceability to source material.

---

## 2. High-Level Architecture

The system consists of seven major components that work together to enable document-based question answering:

### File Upload Interface
A web-based interface where users can upload documents. The interface validates file types, handles file uploads, and provides feedback on processing status. It supports drag-and-drop functionality and displays upload progress.

### Document Processor
Responsible for extracting text content from various file formats. This component handles format-specific parsing, text normalization, and error handling. It ensures that text is extracted cleanly regardless of the source format, maintaining document structure where possible.

### Text Chunking Module
Takes the extracted text and divides it into semantically meaningful segments. The chunking strategy balances several factors:
- Chunk size (word count limits)
- Overlap between chunks (to preserve context)
- Sentence boundaries (to avoid breaking thoughts mid-sentence)
- Metadata assignment (linking chunks to their source document)

### Vector Store
A storage system designed for high-dimensional vector data. Each chunk's vector representation is stored alongside its original text and metadata. The store supports efficient similarity search operations, allowing rapid retrieval of relevant chunks based on semantic similarity.

### Retrieval Layer
Implements the search mechanism that finds relevant chunks for a given question. This layer:
- Converts user questions into vector representations
- Performs similarity calculations against stored chunk vectors
- Combines semantic similarity with keyword matching for hybrid retrieval
- Ranks and filters results based on relevance scores
- Returns the top-matching chunks with their scores

### LLM Answer Generator
A language model interface that generates answers based on provided context. The generator:
- Receives the user's question and retrieved chunks
- Uses a carefully crafted prompt that instructs the model to answer only from the provided chunks
- Generates a coherent, concise answer
- Handles cases where the answer cannot be found in the chunks

### Chat Interface with Contextual Sidebar
A dual-panel user interface that provides:
- **Main Panel**: Displays the conversation history, user questions, and generated answers in a chat-like format
- **Sidebar Panel**: Shows the retrieved chunks used for each answer, including:
  - Chunk identification numbers
  - Similarity scores
  - Full chunk text with keyword highlighting
  - Visual indicators of relevance

These components connect in a linear pipeline: Upload → Process → Chunk → Embed → Store → Retrieve → Generate → Display. Each component passes its output to the next, with error handling and logging at each stage.

---

## 3. Document Processing Workflow

The document processing workflow follows a sequential pipeline:

### Step 1: File Upload
When a user uploads a document, the system receives the file and performs initial validation. The file is temporarily stored while processing occurs.

### Step 2: Text Extraction
The system identifies the file format and applies the appropriate extraction method:
- For PDFs: Extracts text from each page, handling various PDF structures
- For text files: Reads the content directly
- For other formats: Uses format-specific parsers to extract text content

The extraction process handles encoding issues, special characters, and formatting artifacts.

### Step 3: Text Normalization
The extracted text undergoes cleaning and normalization:
- Removes excessive whitespace
- Normalizes line breaks and paragraph separators
- Handles encoding issues
- Preserves important structural elements (paragraphs, sections)

### Step 4: Intelligent Chunking
The normalized text is split into chunks using a sentence-aware algorithm:
- Respects sentence boundaries to avoid breaking thoughts
- Creates chunks of approximately 250 words each
- Implements a 40-word overlap between consecutive chunks to preserve context
- Ensures chunks are semantically complete units

This approach maintains context while creating manageable pieces for processing.

### Step 5: Metadata Assignment
Each chunk receives comprehensive metadata:
- **Unique Identifier**: A sequential ID within the document
- **Document Reference**: Link back to the source document
- **Position Information**: Where the chunk appears in the original document
- **Word Count**: Size information for the chunk
- **Creation Timestamp**: When the chunk was created

This metadata enables traceability and helps users understand the source of information.

---

## 4. Vectorization & Storage

The vectorization and storage process transforms text into a searchable format:

### Vector Transformation
Each text chunk undergoes vectorization:
- The chunk text is processed through an embedding model
- The model generates a high-dimensional vector representation
- This vector mathematically represents the semantic meaning of the text
- Similar meanings produce vectors that are mathematically close in vector space

### Storage Architecture
Vectors are stored in a specialized database structure:
- Each vector is associated with its original text chunk
- Metadata is linked to each vector entry
- The storage system is optimized for fast similarity calculations
- Collections are organized by document, allowing per-document isolation

### Vector-Text Linkage
The system maintains bidirectional links:
- **Vector → Text**: Given a vector, the system can retrieve its original text
- **Text → Vector**: Given text, the system can locate its vector representation
- **Metadata Preservation**: All metadata remains accessible through the vector

This structure enables efficient retrieval while maintaining full traceability to source material.

---

## 5. Retrieval Logic

The retrieval system finds relevant information through semantic similarity:

### Question Embedding
When a user asks a question:
- The question text is processed through the same embedding model used for chunks
- A vector representation is generated for the question
- This vector captures the semantic intent of the question

### Similarity Search
The system performs a similarity search:
- Calculates the mathematical distance between the question vector and all stored chunk vectors
- Uses cosine similarity or similar distance metrics
- Optionally combines semantic similarity with keyword matching for hybrid retrieval
- Ranks all chunks by their relevance score

### Top-K Retrieval
The system selects the most relevant chunks:
- Retrieves the top K chunks (typically 5) with the highest similarity scores
- Applies a minimum similarity threshold to filter out irrelevant results
- Preserves the ranking order and scores for display

### Context Preparation
The retrieved chunks are prepared for the language model:
- Chunks are formatted with their IDs and scores
- They are ordered by relevance (highest score first)
- The full text of each chunk is included
- Metadata is preserved for traceability

This retrieval mechanism ensures that only the most relevant document sections are used for answer generation.

---

## 6. Question Answering Workflow

The answer generation pipeline follows a strict context-based approach:

### Input Preparation
The system prepares inputs for the language model:
- **User Question**: The original question from the user
- **Retrieved Chunks**: The top K most relevant chunks with their scores
- **System Instructions**: A prompt that instructs the model to:
  - Answer only using information from the provided chunks
  - State clearly if the answer cannot be found in the chunks
  - Provide concise, accurate answers
  - Avoid making up information

### LLM Processing
The language model processes the inputs:
- Receives the formatted prompt containing the question and chunks
- Analyzes the semantic relationship between the question and chunks
- Generates a coherent answer based solely on the provided context
- Ensures the answer is relevant and accurate

### Answer Generation
The model generates the final answer:
- Synthesizes information from multiple chunks if needed
- Creates a natural-language response
- Maintains accuracy by referencing only the provided context
- Handles cases where no relevant information exists

### Response Delivery
The system delivers the complete response:
- **Answer Display**: The generated answer is shown in the main chat interface
- **Chunk Sidebar**: The retrieved chunks are displayed in the sidebar with:
  - Visual highlighting of keywords from the question
  - Similarity scores for each chunk
  - Full chunk text for user verification
  - Chunk identification for reference

### User Interaction
Users can:
- View the answer in the main panel
- Examine the source chunks in the sidebar
- Verify the answer's accuracy by reading the original chunks
- Ask follow-up questions that build on previous context
- See the conversation history in a chat-like format

This workflow ensures transparency, accuracy, and user confidence in the system's responses.

---

## System Benefits

This architecture provides several key advantages:

1. **Accuracy**: Answers are grounded in actual document content, reducing errors and hallucinations
2. **Traceability**: Users can verify answers by examining source chunks
3. **Scalability**: Each document is processed independently, allowing parallel processing
4. **Flexibility**: Supports multiple document formats and can handle various document types
5. **Transparency**: Users see exactly which parts of the document were used to generate answers
6. **Efficiency**: Vector-based retrieval is fast, even with large document collections

The system balances performance, accuracy, and user experience to provide a reliable document question-answering solution.

---

## 7. Technical Specifications

This section outlines the specific technical choices and configurations used in the system implementation.

### LLM Configuration

**Provider**: Groq  
**Model**: llama-3.1-8b-instant  
**API Key**: Provided via `GROQ_API_KEY` environment variable  
**Context Restriction**: Yes - The LLM is explicitly instructed to answer ONLY from the retrieved chunks. If information is not found in the chunks, it responds with "The document does not contain this information."

### Vector Storage

**Storage Type**: Qdrant (local file-based vector database)  
**Storage Location**: `./backend/qdrant_storage/`  
**Storage Method**: Vectors are stored in Qdrant collections, not JSON files or SQL tables  
**Collection Structure**: Each document has its own isolated collection named `rag_doc_{document_id}`  
**Similarity Metric**: Cosine similarity

### Chunking Configuration

**Strategy**: Fixed-size chunks with sentence-aware splitting  
**Chunk Size**: 250 words per chunk  
**Overlap**: 40 words between consecutive chunks  
**Method**: Word-count based with sentence boundary preservation  
**Boundary Preservation**: Respects sentence boundaries to avoid breaking thoughts mid-sentence

### Retrieval Configuration

**Chunks Retrieved**: Top 5 chunks per query (`top_k=5`)  
**Minimum Score Threshold**: 0.3 (configurable)  
**Search Type**: Hybrid retrieval (combines semantic similarity with keyword matching)  
**Semantic Weight**: 0.7  
**Keyword Weight**: 0.3

### Multi-Document Support

**Multi-Document Search**: Yes - Each document has its own isolated Qdrant collection  
**Document Filtering**: Yes - Queries are automatically filtered to search only within the selected document's collection  
**Collection Naming**: `rag_doc_{document_id}` format ensures complete isolation between documents

### Chunk Metadata

Each chunk stores the following metadata:
- **chunk_id**: Unique identifier for the chunk
- **document_id**: Reference to source document (via collection name)
- **text**: Original chunk text
- **created_at**: Timestamp when chunk was created
- **Additional metadata**: Any custom metadata passed during indexing

### Document Processing

**Supported Formats**: PDF, TXT, MD (Markdown), DOCX  
**File Size Limit**: 16MB maximum  
**Text Extraction**: Format-specific parsers extract text while handling encoding issues and formatting artifacts  
**Processing**: Automatic indexing occurs immediately after upload

These specifications ensure consistent behavior, optimal performance, and reliable document isolation within the multi-document RAG system.
