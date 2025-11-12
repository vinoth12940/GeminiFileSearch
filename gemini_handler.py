"""
Gemini Handler Module
Manages Gemini File Search operations, queries, and citations
"""

from typing import List, Dict, Optional, Tuple
import streamlit as st
from google import genai
from google.genai import types

import config


class GeminiHandler:
    """Handles Gemini API operations for File Search"""
    
    def __init__(self, api_key: str):
        """Initialize Gemini client with API key"""
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
    
    def test_connection(self) -> bool:
        """Test if the API key is valid"""
        try:
            # Try to list file search stores as a connection test
            list(self.client.file_search_stores.list(config={'page_size': 1}))
            return True
        except Exception as e:
            st.error(f"Failed to connect to Gemini API: {str(e)}")
            return False
    
    def create_file_search_store(self, display_name: str) -> Optional[str]:
        """
        Create a new file search store
        
        Args:
            display_name: Human-readable name for the store
            
        Returns:
            Store name if successful, None otherwise
        """
        try:
            store = self.client.file_search_stores.create(
                config={'display_name': display_name}
            )
            return store.name
        except Exception as e:
            st.error(f"Error creating file search store: {str(e)}")
            return None
    
    def list_file_search_stores(self) -> List[Dict]:
        """
        List all file search stores
        
        Returns:
            List of dictionaries with store information
        """
        try:
            stores = []
            for store in self.client.file_search_stores.list():
                stores.append({
                    'name': store.name,
                    'display_name': getattr(store, 'display_name', store.name),
                    'create_time': getattr(store, 'create_time', None),
                    'update_time': getattr(store, 'update_time', None)
                })
            return stores
        except Exception as e:
            st.error(f"Error listing file search stores: {str(e)}")
            return []
    
    def get_file_search_store(self, store_name: str) -> Optional[Dict]:
        """Get information about a specific store"""
        try:
            store = self.client.file_search_stores.get(name=store_name)
            return {
                'name': store.name,
                'display_name': getattr(store, 'display_name', store.name),
                'create_time': getattr(store, 'create_time', None),
                'update_time': getattr(store, 'update_time', None)
            }
        except Exception as e:
            st.error(f"Error getting file search store: {str(e)}")
            return None
    
    def delete_file_search_store(self, store_name: str, force: bool = True) -> bool:
        """
        Delete a file search store
        
        Args:
            store_name: Name of the store to delete
            force: If True, delete all documents in the store as well
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.file_search_stores.delete(
                name=store_name,
                config={'force': force}
            )
            return True
        except Exception as e:
            st.error(f"Error deleting file search store: {str(e)}")
            return False
    
    def query_with_file_search(
        self,
        query: str,
        store_names: List[str],
        model: str = None,
        temperature: float = None,
        max_tokens: int = None
    ) -> Tuple[Optional[str], Optional[Dict], bool]:
        """
        Query documents using File Search
        
        Args:
            query: User's question
            store_names: List of file search store names to query
            model: Model to use (default from config)
            temperature: Temperature setting (default from config)
            max_tokens: Max tokens (default from config)
            
        Returns:
            Tuple of (response_text, grounding_metadata, success)
        """
        try:
            if model is None:
                model = config.DEFAULT_MODEL
            if temperature is None:
                temperature = config.DEFAULT_TEMPERATURE
            if max_tokens is None:
                max_tokens = config.DEFAULT_MAX_TOKENS
            
            # Create the generation config with File Search tool
            generation_config = types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=store_names
                        )
                    )
                ]
            )
            
            # Generate content
            response = self.client.models.generate_content(
                model=model,
                contents=query,
                config=generation_config
            )
            
            # Extract response text
            response_text = response.text if hasattr(response, 'text') else None
            
            # Extract grounding metadata
            grounding_metadata = None
            if (hasattr(response, 'candidates') and 
                len(response.candidates) > 0 and
                hasattr(response.candidates[0], 'grounding_metadata')):
                grounding_metadata = response.candidates[0].grounding_metadata
            
            return response_text, grounding_metadata, True
            
        except Exception as e:
            st.error(f"Error querying with File Search: {str(e)}")
            return None, None, False
    
    def extract_citations(self, grounding_metadata, debug=False) -> List[Dict]:
        """
        Extract citation information from grounding metadata
        
        Args:
            grounding_metadata: Grounding metadata from response
            debug: Whether to show debug information
            
        Returns:
            List of citation dictionaries
        """
        citations = []
        
        if not grounding_metadata:
            return citations
        
        try:
            # Debug: Print the structure to understand what we're getting
            if debug:
                st.write("Debug - Grounding Metadata attributes:", dir(grounding_metadata))
            
            # Check for grounding chunks
            if hasattr(grounding_metadata, 'grounding_chunks'):
                if debug:
                    st.write(f"Debug - Found {len(grounding_metadata.grounding_chunks)} grounding chunks")
                
                for idx, chunk in enumerate(grounding_metadata.grounding_chunks):
                    if debug:
                        st.write(f"Debug - Chunk {idx} attributes:", dir(chunk))
                    citation = {}
                    
                    # Check for web source
                    if hasattr(chunk, 'web'):
                        citation['type'] = 'web'
                        citation['uri'] = getattr(chunk.web, 'uri', '')
                        citation['title'] = getattr(chunk.web, 'title', '')
                        if debug:
                            st.write(f"Debug - Found web citation: {citation}")
                    
                    # Check for retrieved context (document source)
                    if hasattr(chunk, 'retrieved_context'):
                        citation['type'] = 'document'
                        retrieved = chunk.retrieved_context
                        if debug:
                            st.write(f"Debug - Retrieved context attributes:", dir(retrieved))
                        
                        # Try different possible attribute names
                        citation['text'] = getattr(retrieved, 'text', '') or getattr(retrieved, 'snippet', '')
                        citation['uri'] = getattr(retrieved, 'uri', '')
                        citation['title'] = getattr(retrieved, 'title', '')
                        
                        if debug:
                            st.write(f"Debug - Found document citation: {citation}")
                    
                    if citation:
                        citations.append(citation)
            
            # Also check for retrieval_queries
            if debug and hasattr(grounding_metadata, 'retrieval_queries'):
                st.write(f"Debug - Retrieval queries: {grounding_metadata.retrieval_queries}")
            
            # Check for grounding supports (contains confidence scores)
            if hasattr(grounding_metadata, 'grounding_supports'):
                if debug:
                    st.write(f"Debug - Found {len(grounding_metadata.grounding_supports)} grounding supports")
                
                for idx, support in enumerate(grounding_metadata.grounding_supports):
                    if debug:
                        st.write(f"Debug - Support {idx} attributes:", dir(support))
                    
                    # Get the segment text if available
                    segment_text = getattr(support, 'segment_text', None)
                    if debug and segment_text:
                        st.write(f"Debug - Segment text: {segment_text[:100]}...")
                    
                    # Get confidence scores
                    if debug and hasattr(support, 'confidence_scores'):
                        st.write(f"Debug - Confidence scores: {support.confidence_scores}")
            
        except Exception as e:
            st.error(f"Error extracting citations: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
        
        return citations
    
    def calculate_grounding_score(self, grounding_metadata) -> float:
        """
        Calculate a grounding score to determine if web search fallback is needed
        
        Args:
            grounding_metadata: Grounding metadata from response
            
        Returns:
            Score between 0 and 1 (higher is better grounded)
        """
        if not grounding_metadata:
            return 0.0
        
        try:
            # Count grounding chunks
            chunk_count = 0
            if hasattr(grounding_metadata, 'grounding_chunks'):
                chunk_count = len(grounding_metadata.grounding_chunks)
            
            # Count grounding supports
            support_count = 0
            if hasattr(grounding_metadata, 'grounding_supports'):
                support_count = len(grounding_metadata.grounding_supports)
            
            # Simple scoring: more chunks and supports = better grounding
            # Normalize to 0-1 range
            score = min(1.0, (chunk_count * 0.3 + support_count * 0.2))
            
            return score
            
        except Exception:
            return 0.0
    
    def generate_answer_with_context(
        self,
        query: str,
        context: str,
        model: str = None,
        temperature: float = None
    ) -> Optional[str]:
        """
        Generate an answer using provided context (e.g., from web search)
        
        Args:
            query: User's question
            context: Context to use for answering
            model: Model to use
            temperature: Temperature setting
            
        Returns:
            Generated answer or None
        """
        try:
            if model is None:
                model = config.DEFAULT_MODEL
            if temperature is None:
                temperature = config.DEFAULT_TEMPERATURE
            
            prompt = f"""Based on the following context, please answer the question.

Context:
{context}

Question: {query}

Answer:"""
            
            response = self.client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature
                )
            )
            
            return response.text if hasattr(response, 'text') else None
            
        except Exception as e:
            st.error(f"Error generating answer: {str(e)}")
            return None
