#!/usr/bin/env python
"""
Run script for Multi-Document RAG System
Run from project root: python run.py
"""
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Change to project root directory
os.chdir(project_root)

# Run the Flask app
if __name__ == '__main__':
    from backend.app import app
    print("Starting Multi-Document RAG System...")
    print("Access the web interface at: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=True)

