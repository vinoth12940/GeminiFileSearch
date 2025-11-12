"""
Document Manager Module
Handles document scanning, uploading, and tracking for Gemini File Search
"""

import time
import json
from pathlib import Path
from typing import List, Dict, Optional
import streamlit as st
from google import genai

import config


class DocumentManager:
    """Manages document uploads and tracking for Gemini File Search"""
    
    def __init__(self, client: genai.Client):
        self.client = client
        self.tracking_file = config.PROJECT_ROOT / ".document_tracking.json"
        self.uploaded_files = self._load_tracking()
    
    def _load_tracking(self) -> Dict:
        """Load tracking data for uploaded files"""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_tracking(self):
        """Save tracking data for uploaded files"""
        try:
            with open(self.tracking_file, 'w') as f:
                json.dump(self.uploaded_files, f, indent=2)
        except Exception as e:
            st.warning(f"Could not save tracking data: {e}")
    
    def _mark_file_uploaded(self, file_path: Path, store_name: str, document_name: str):
        """Mark a file as uploaded to a specific store"""
        file_key = str(file_path.relative_to(config.PROJECT_ROOT))
        if file_key not in self.uploaded_files:
            self.uploaded_files[file_key] = {}
        
        self.uploaded_files[file_key][store_name] = {
            'document_name': document_name,
            'uploaded_at': time.time()
        }
        self._save_tracking()
    
    def is_file_uploaded(self, file_path: Path, store_name: str) -> bool:
        """Check if a file has already been uploaded to a store"""
        file_key = str(file_path.relative_to(config.PROJECT_ROOT))
        return file_key in self.uploaded_files and store_name in self.uploaded_files[file_key]
    
    def scan_documents_folder(self) -> List[Path]:
        """Scan the documents folder for supported files"""
        return config.get_files_in_documents_folder()
    
    def upload_file_to_store(
        self, 
        file_path: Path, 
        store_name: str,
        display_name: Optional[str] = None,
        show_progress: bool = True
    ) -> bool:
        """
        Upload a file to a Gemini File Search Store
        
        Args:
            file_path: Path to the file to upload
            store_name: Name of the file search store
            display_name: Optional display name for the file
            show_progress: Whether to show progress in Streamlit
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not file_path.exists():
                if show_progress:
                    st.error(f"File not found: {file_path}")
                return False
            
            if not config.is_supported_file(file_path.name):
                if show_progress:
                    st.error(f"Unsupported file type: {file_path.suffix}")
                return False
            
            # Use filename as display name if not provided
            if display_name is None:
                display_name = file_path.stem
            
            if show_progress:
                progress_text = f"Uploading {file_path.name}..."
                with st.spinner(progress_text):
                    operation = self.client.file_search_stores.upload_to_file_search_store(
                        file=str(file_path),
                        file_search_store_name=store_name,
                        config={'display_name': display_name}
                    )
                    
                    # Wait for operation to complete
                    while not operation.done:
                        time.sleep(2)
                        operation = self.client.operations.get(operation)
                    
                    if operation.error:
                        st.error(f"Upload failed: {operation.error}")
                        return False
            else:
                operation = self.client.file_search_stores.upload_to_file_search_store(
                    file=str(file_path),
                    file_search_store_name=store_name,
                    config={'display_name': display_name}
                )
                
                # Wait for operation to complete
                while not operation.done:
                    time.sleep(2)
                    operation = self.client.operations.get(operation)
                
                if operation.error:
                    return False
            
            # Mark file as uploaded
            self._mark_file_uploaded(file_path, store_name, display_name)
            
            if show_progress:
                st.success(f"✓ Uploaded: {file_path.name}")
            
            return True
            
        except Exception as e:
            if show_progress:
                st.error(f"Error uploading {file_path.name}: {str(e)}")
            return False
    
    def upload_documents_folder(self, store_name: str) -> Dict[str, int]:
        """
        Upload all new files from the documents folder to a store
        
        Returns:
            Dictionary with counts: {'uploaded': int, 'skipped': int, 'failed': int}
        """
        files = self.scan_documents_folder()
        
        stats = {'uploaded': 0, 'skipped': 0, 'failed': 0}
        
        if not files:
            st.info("No documents found in the documents folder.")
            return stats
        
        st.info(f"Found {len(files)} file(s) in documents folder.")
        
        for file_path in files:
            # Check if already uploaded
            if self.is_file_uploaded(file_path, store_name):
                st.write(f"⏭️ Skipping (already uploaded): {file_path.name}")
                stats['skipped'] += 1
                continue
            
            # Upload the file
            success = self.upload_file_to_store(file_path, store_name, show_progress=True)
            
            if success:
                stats['uploaded'] += 1
            else:
                stats['failed'] += 1
        
        return stats
    
    def upload_single_file(
        self, 
        uploaded_file, 
        store_name: str
    ) -> bool:
        """
        Upload a single file from Streamlit file uploader
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            store_name: Name of the file search store
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Save uploaded file temporarily
            temp_path = config.PROJECT_ROOT / f"temp_{uploaded_file.name}"
            
            with open(temp_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            # Upload to Gemini
            success = self.upload_file_to_store(
                temp_path, 
                store_name,
                display_name=uploaded_file.name,
                show_progress=True
            )
            
            # Clean up temp file
            if temp_path.exists():
                temp_path.unlink()
            
            return success
            
        except Exception as e:
            st.error(f"Error uploading file: {str(e)}")
            return False
    
    def get_uploaded_files_for_store(self, store_name: str) -> List[Dict]:
        """Get list of files uploaded to a specific store"""
        files = []
        for file_path, stores in self.uploaded_files.items():
            if store_name in stores:
                files.append({
                    'path': file_path,
                    'display_name': stores[store_name]['document_name'],
                    'uploaded_at': stores[store_name]['uploaded_at']
                })
        return files
