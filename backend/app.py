"""
Flask application for Multi-Document RAG system
"""
from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import logging
from werkzeug.utils import secure_filename
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from backend.models.document_manager import DocumentManager
from backend.services.indexing_service import IndexingService
from backend.services.query_service import QueryService

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/rag_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Get the directory where this file is located
BASE_DIR = Path(__file__).parent
app = Flask(__name__, 
            template_folder=str(BASE_DIR / 'templates'), 
            static_folder=str(BASE_DIR / 'static'),
            static_url_path='/static')
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'backend/data/uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('logs', exist_ok=True)

# Initialize services
document_manager = DocumentManager()
indexing_service = IndexingService()
query_service = QueryService()

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'md', 'docx'}


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Render the main page (document list)"""
    return render_template('index.html')


@app.route('/upload')
def upload_page():
    """Render the upload page"""
    return render_template('upload.html')


@app.route('/document/<doc_id>')
def document_page(doc_id):
    """Render the document query page"""
    return render_template('document.html', doc_id=doc_id)


@app.route('/favicon.ico')
def favicon():
    """Return 204 No Content for favicon requests"""
    return '', 204


@app.route('/api/upload', methods=['POST'])
def upload():
    """Handle document upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF, TXT, MD, and DOCX files are allowed.'}), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        file_type = filename.rsplit('.', 1)[1].lower()
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)
        
        try:
            # Process upload
            metadata = document_manager.upload_document(
                file_path=temp_path,
                filename=filename,
                file_type=file_type
            )
            
            # Index document (pass the same document_manager instance)
            logger.info(f"Indexing document: {metadata['doc_id']}")
            chunk_count = indexing_service.index_document(metadata['doc_id'], document_manager=document_manager)
            metadata['chunk_count'] = chunk_count
            
            # Clean up temp file
            os.remove(temp_path)
            
            logger.info(f"Document uploaded and indexed: {metadata['doc_id']}")
            return jsonify({
                'success': True,
                'document': metadata
            }), 200
            
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.remove(temp_path)
            logger.error(f"Error processing upload: {e}")
            return jsonify({'error': f'Error processing document: {str(e)}'}), 500
            
    except Exception as e:
        logger.error(f"Error in upload endpoint: {e}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@app.route('/api/documents', methods=['GET'])
def get_documents():
    """Get all documents"""
    try:
        documents = document_manager.get_all_documents()
        # Convert to list format
        docs_list = [
            {
                'doc_id': doc_id,
                **metadata
            }
            for doc_id, metadata in documents.items()
        ]
        return jsonify({
            'success': True,
            'documents': docs_list
        }), 200
    except Exception as e:
        logger.error(f"Error getting documents: {e}")
        return jsonify({'error': f'Failed to get documents: {str(e)}'}), 500


@app.route('/api/document/<doc_id>', methods=['GET'])
def get_document(doc_id):
    """Get a specific document"""
    try:
        document = document_manager.get_document(doc_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify({
            'success': True,
            'document': document
        }), 200
    except Exception as e:
        logger.error(f"Error getting document: {e}")
        return jsonify({'error': f'Failed to get document: {str(e)}'}), 500


@app.route('/api/query/<doc_id>', methods=['POST'])
def query(doc_id):
    """Handle query for a specific document"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request: JSON body is required'}), 400
        
        question = data.get('question', '').strip()
        if not question:
            return jsonify({'error': 'Question is required'}), 400
        
        if len(question) > 500:
            return jsonify({'error': 'Question is too long. Please limit to 500 characters.'}), 400
        
        if len(question) < 3:
            return jsonify({'error': 'Question is too short. Please provide a more detailed question.'}), 400
        
        # Process query
        result = query_service.query(
            doc_id=doc_id,
            question=question,
            top_k=5,
            min_score=0.3
        )
        
        return jsonify({
            'success': True,
            'answer': result['answer'],
            'chunks': result['chunks'],
            'num_chunks': result['num_chunks'],
            'avg_score': result['avg_score'],
            'query': question
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return jsonify({'error': f'Query failed: {str(e)}'}), 500


@app.route('/api/reindex/<doc_id>', methods=['POST'])
def reindex(doc_id):
    """Reindex a document"""
    try:
        # Check if document exists
        document = document_manager.get_document(doc_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Reindex
        logger.info(f"Reindexing document: {doc_id}")
        chunk_count = indexing_service.index_document(doc_id, document_manager=document_manager)
        
        return jsonify({
            'success': True,
            'message': f'Document reindexed successfully with {chunk_count} chunks',
            'chunk_count': chunk_count
        }), 200
        
    except Exception as e:
        logger.error(f"Error reindexing document: {e}")
        return jsonify({'error': f'Reindexing failed: {str(e)}'}), 500


@app.route('/api/document/<doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    """Delete a document"""
    try:
        # Check if document exists
        document = document_manager.get_document(doc_id)
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Delete Qdrant collection
        try:
            from backend.models.vector_store import VectorStore
            from backend.models.embedder import Embedder
            
            collection_name = f"rag_doc_{doc_id}"
            embedder = Embedder()
            vector_store = VectorStore(
                embedding_dim=embedder.embedding_dimension,
                collection_name=collection_name,
                qdrant_path="./backend/qdrant_storage"
            )
            vector_store.delete_collection()
            logger.info(f"Deleted Qdrant collection: {collection_name}")
        except Exception as e:
            logger.warning(f"Error deleting Qdrant collection (may not exist): {e}")
        
        # Delete document files and metadata
        success = document_manager.delete_document(doc_id)
        
        if success:
            logger.info(f"Document deleted successfully: {doc_id}")
            return jsonify({
                'success': True,
                'message': 'Document deleted successfully'
            }), 200
        else:
            return jsonify({'error': 'Failed to delete document'}), 500
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        return jsonify({'error': f'Deletion failed: {str(e)}'}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 Error: {request.url} - {request.method}")
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 Error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting Multi-Document RAG Flask application...")
    app.run(debug=False, host='0.0.0.0', port=5001)

