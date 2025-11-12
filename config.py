"""
Configuration module for Gemini File Search RAG Application
Handles API keys, settings, and supported file types
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

# Project Paths
PROJECT_ROOT = Path(__file__).parent
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"

# Ensure documents folder exists
DOCUMENTS_FOLDER.mkdir(exist_ok=True)

# Gemini Settings
DEFAULT_MODEL = "gemini-2.5-flash"
ALTERNATIVE_MODEL = "gemini-2.5-pro"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2048

# Chunking Configuration
DEFAULT_MAX_TOKENS_PER_CHUNK = 500
DEFAULT_MAX_OVERLAP_TOKENS = 50

# Web Search Settings
TAVILY_MAX_RESULTS = 5
GROUNDING_THRESHOLD = 0.3  # Threshold for triggering web search fallback

# Supported File Extensions (based on Gemini File Search documentation)
SUPPORTED_EXTENSIONS = {
    # Documents
    '.pdf', '.doc', '.docx', '.odt', '.rtf',
    # Spreadsheets
    '.xls', '.xlsx', '.csv', '.tsv',
    # Presentations
    '.ppt', '.pptx',
    # Text files
    '.txt', '.md', '.markdown', '.rst',
    # Web
    '.html', '.htm', '.xml',
    # Data
    '.json', '.jsonl', '.yaml', '.yml',
    # Code files
    '.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.cpp', '.c', '.h',
    '.cs', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala',
    '.sh', '.bash', '.zsh', '.sql',
    # Other
    '.tex', '.latex', '.log'
}

# MIME Type Mappings (for reference)
MIME_TYPE_MAP = {
    '.pdf': 'application/pdf',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.doc': 'application/msword',
    '.txt': 'text/plain',
    '.md': 'text/markdown',
    '.html': 'text/html',
    '.json': 'application/json',
    '.csv': 'text/csv',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
}

# UI Settings
APP_TITLE = "Gemini File Search RAG"
APP_ICON = "🔍"
SIDEBAR_STATE = "expanded"

def is_supported_file(filename: str) -> bool:
    """Check if a file is supported based on its extension"""
    return Path(filename).suffix.lower() in SUPPORTED_EXTENSIONS

def get_files_in_documents_folder():
    """Get all supported files in the documents folder"""
    if not DOCUMENTS_FOLDER.exists():
        return []
    
    all_files = []
    for file_path in DOCUMENTS_FOLDER.rglob('*'):
        if file_path.is_file() and is_supported_file(file_path.name):
            all_files.append(file_path)
    
    return all_files
