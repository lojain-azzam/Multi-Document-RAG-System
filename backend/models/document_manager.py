"""
Document Manager - handles upload, metadata, and text extraction
"""
import os
import uuid
import json
import logging
from typing import Optional, Dict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False
    logger.warning("pypdf not available. PDF extraction will fail.")

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False
    logger.warning("python-docx not available. DOCX extraction will fail.")


class DocumentManager:
    """
    Manages document uploads, storage, and text extraction
    """
    
    def __init__(self, documents_dir: str = "backend/data/documents"):
        """
        Initialize document manager
        
        Args:
            documents_dir: Base directory for storing documents
        """
        self.documents_dir = Path(documents_dir)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.documents_dir / "metadata.json"
        self._load_metadata()
    
    def _load_metadata(self):
        """Load document metadata from file"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    self.metadata = json.load(f)
            except Exception as e:
                logger.error(f"Error loading metadata: {e}")
                self.metadata = {}
        else:
            self.metadata = {}
    
    def _save_metadata(self):
        """Save document metadata to file"""
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")
            raise
    
    def upload_document(
        self,
        file_path: str,
        filename: str,
        file_type: str
    ) -> Dict[str, str]:
        """
        Upload and process a document
        
        Args:
            file_path: Temporary file path
            filename: Original filename
            file_type: File type ('pdf', 'txt', 'md', or 'docx')
        
        Returns:
            Dictionary with document_id and metadata
        
        Raises:
            ValueError: If file type is not supported
            Exception: If extraction fails
        """
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        doc_dir = self.documents_dir / doc_id
        doc_dir.mkdir(exist_ok=True)
        
        # Determine file extension
        file_type_lower = file_type.lower()
        if file_type_lower == 'pdf':
            ext = '.pdf'
        elif file_type_lower == 'txt':
            ext = '.txt'
        elif file_type_lower == 'md':
            ext = '.md'
        elif file_type_lower == 'docx':
            ext = '.docx'
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        # Save raw file
        raw_file = doc_dir / f"raw{ext}"
        try:
            import shutil
            shutil.copy2(file_path, raw_file)
            logger.info(f"Saved raw file: {raw_file}")
        except Exception as e:
            logger.error(f"Error saving raw file: {e}")
            raise
        
        # Extract text
        try:
            extracted_text = self.extract_text(str(raw_file), file_type)
            
            # Save extracted text
            extracted_file = doc_dir / "extracted.txt"
            with open(extracted_file, 'w', encoding='utf-8') as f:
                f.write(extracted_text)
            
            logger.info(f"Extracted text saved: {extracted_file}")
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            raise
        
        # Create metadata
        metadata = {
            "doc_id": doc_id,
            "filename": filename,
            "file_type": file_type,
            "uploaded_at": datetime.now().isoformat(),
            "text_length": len(extracted_text),
            "chunk_count": 0,  # Will be updated after indexing
            "indexed": False
        }
        
        # Save metadata
        self.metadata[doc_id] = metadata
        self._save_metadata()
        
        logger.info(f"Document uploaded successfully: {doc_id}")
        return metadata
    
    def extract_text(self, file_path: str, file_type: str) -> str:
        """
        Extract text from PDF, TXT, MD, or DOCX file
        
        Args:
            file_path: Path to file
            file_type: File type ('pdf', 'txt', 'md', or 'docx')
        
        Returns:
            Extracted text
        
        Raises:
            ValueError: If file type is not supported
            Exception: If extraction fails
        """
        file_type_lower = file_type.lower()
        if file_type_lower == 'pdf':
            return self._extract_from_pdf(file_path)
        elif file_type_lower == 'txt':
            return self._extract_from_txt(file_path)
        elif file_type_lower == 'md':
            return self._extract_from_md(file_path)
        elif file_type_lower == 'docx':
            return self._extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        if not HAS_PYPDF:
            raise ImportError("pypdf is required for PDF extraction. Install with: pip install pypdf")
        
        try:
            reader = PdfReader(file_path)
            text_parts = []
            
            for page_num, page in enumerate(reader.pages):
                try:
                    text = page.extract_text()
                    if text.strip():
                        text_parts.append(text)
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1}: {e}")
                    continue
            
            extracted_text = "\n\n".join(text_parts)
            logger.info(f"Extracted {len(extracted_text)} characters from PDF")
            return extracted_text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise Exception(f"PDF extraction failed: {e}")
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            logger.info(f"Extracted {len(text)} characters from TXT file")
            return text
        except Exception as e:
            logger.error(f"Error reading TXT file: {e}")
            raise Exception(f"TXT extraction failed: {e}")
    
    def _extract_from_md(self, file_path: str) -> str:
        """Extract text from Markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            logger.info(f"Extracted {len(text)} characters from MD file")
            return text
        except Exception as e:
            logger.error(f"Error reading MD file: {e}")
            raise Exception(f"MD extraction failed: {e}")
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        if not HAS_DOCX:
            raise ImportError("python-docx is required for DOCX extraction. Install with: pip install python-docx")
        
        try:
            doc = Document(file_path)
            text_parts = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_parts.append(" | ".join(row_text))
            
            extracted_text = "\n\n".join(text_parts)
            logger.info(f"Extracted {len(extracted_text)} characters from DOCX file")
            return extracted_text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            raise Exception(f"DOCX extraction failed: {e}")
    
    def get_document_path(self, doc_id: str) -> Optional[Path]:
        """Get path to extracted text file for a document"""
        doc_dir = self.documents_dir / doc_id
        extracted_file = doc_dir / "extracted.txt"
        if extracted_file.exists():
            return extracted_file
        return None
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get document metadata"""
        return self.metadata.get(doc_id)
    
    def get_all_documents(self) -> Dict[str, Dict]:
        """Get all documents metadata"""
        return self.metadata
    
    def update_document_metadata(self, doc_id: str, updates: Dict):
        """Update document metadata"""
        if doc_id in self.metadata:
            self.metadata[doc_id].update(updates)
            self._save_metadata()
        else:
            raise ValueError(f"Document {doc_id} not found")
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document and its files"""
        if doc_id not in self.metadata:
            return False
        
        try:
            # Delete document directory
            doc_dir = self.documents_dir / doc_id
            if doc_dir.exists():
                import shutil
                shutil.rmtree(doc_dir)
            
            # Remove from metadata
            del self.metadata[doc_id]
            self._save_metadata()
            
            logger.info(f"Document deleted: {doc_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting document {doc_id}: {e}")
            return False

