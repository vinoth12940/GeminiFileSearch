"""
Web Search Handler Module
Handles Tavily web search integration for fallback when documents lack information
"""

from typing import List, Dict, Optional
import streamlit as st
from tavily import TavilyClient

import config


class WebSearchHandler:
    """Handles web search operations using Tavily API"""
    
    def __init__(self, api_key: str):
        """Initialize Tavily client with API key"""
        self.api_key = api_key
        self.client = TavilyClient(api_key=api_key)
    
    def test_connection(self) -> bool:
        """Test if the API key is valid"""
        try:
            # Perform a simple search to test the connection
            self.client.search(query="test", max_results=1)
            return True
        except Exception as e:
            st.error(f"Failed to connect to Tavily API: {str(e)}")
            return False
    
    def search(
        self,
        query: str,
        max_results: int = None,
        search_depth: str = "basic",
        include_raw_content: bool = False
    ) -> Optional[Dict]:
        """
        Perform a web search using Tavily
        
        Args:
            query: Search query
            max_results: Maximum number of results (default from config)
            search_depth: "basic" or "advanced"
            include_raw_content: Whether to include full page content
            
        Returns:
            Search results dictionary or None
        """
        try:
            if max_results is None:
                max_results = config.TAVILY_MAX_RESULTS
            
            results = self.client.search(
                query=query,
                max_results=max_results,
                search_depth=search_depth,
                include_raw_content=include_raw_content
            )
            
            return results
            
        except Exception as e:
            st.error(f"Error performing web search: {str(e)}")
            return None
    
    def format_search_results(self, results: Dict) -> str:
        """
        Format search results into a readable context string
        
        Args:
            results: Tavily search results
            
        Returns:
            Formatted context string
        """
        if not results or 'results' not in results:
            return ""
        
        context_parts = []
        
        for idx, result in enumerate(results['results'], 1):
            title = result.get('title', 'No title')
            url = result.get('url', '')
            content = result.get('content', '')
            
            context_parts.append(f"""
Source {idx}: {title}
URL: {url}
Content: {content}
""")
        
        return "\n".join(context_parts)
    
    def get_search_citations(self, results: Dict) -> List[Dict]:
        """
        Extract citation information from search results
        
        Args:
            results: Tavily search results
            
        Returns:
            List of citation dictionaries
        """
        citations = []
        
        if not results or 'results' not in results:
            return citations
        
        for result in results['results']:
            citation = {
                'type': 'web',
                'title': result.get('title', 'No title'),
                'url': result.get('url', ''),
                'content': result.get('content', ''),
                'score': result.get('score', 0.0)
            }
            citations.append(citation)
        
        return citations
    
    def search_and_format(
        self,
        query: str,
        max_results: int = None
    ) -> tuple[Optional[str], List[Dict]]:
        """
        Perform search and return both formatted context and citations
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            Tuple of (formatted_context, citations)
        """
        results = self.search(query, max_results)
        
        if not results:
            return None, []
        
        context = self.format_search_results(results)
        citations = self.get_search_citations(results)
        
        return context, citations
