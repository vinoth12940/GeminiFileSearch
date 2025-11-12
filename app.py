"""
Gemini File Search RAG Application
Main Streamlit application for document-based Q&A with web search fallback
"""

import streamlit as st
import json
from datetime import datetime
from pathlib import Path

import config
from gemini_handler import GeminiHandler
from web_search_handler import WebSearchHandler
from document_manager import DocumentManager


# Page configuration
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state=config.SIDEBAR_STATE
)


def initialize_session_state():
    """Initialize session state variables"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'gemini_handler' not in st.session_state:
        st.session_state.gemini_handler = None
    
    if 'web_search_handler' not in st.session_state:
        st.session_state.web_search_handler = None
    
    if 'document_manager' not in st.session_state:
        st.session_state.document_manager = None
    
    if 'selected_store' not in st.session_state:
        st.session_state.selected_store = None
    
    if 'stores_list' not in st.session_state:
        st.session_state.stores_list = []
    
    if 'api_keys_validated' not in st.session_state:
        st.session_state.api_keys_validated = False


def validate_and_initialize_apis(gemini_key: str, tavily_key: str) -> bool:
    """Validate API keys and initialize handlers"""
    try:
        # Clear any cached handlers to ensure we use the latest code
        if 'gemini_handler' in st.session_state:
            del st.session_state.gemini_handler
        if 'document_manager' in st.session_state:
            del st.session_state.document_manager
        if 'web_search_handler' in st.session_state:
            del st.session_state.web_search_handler
        
        # Initialize Gemini handler
        if gemini_key:
            with st.spinner("Connecting to Gemini API..."):
                gemini_handler = GeminiHandler(gemini_key)
                if gemini_handler.test_connection():
                    st.session_state.gemini_handler = gemini_handler
                    st.session_state.document_manager = DocumentManager(gemini_handler.client)
                    st.success("✓ Gemini API connected")
                else:
                    st.error("Failed to connect to Gemini API")
                    return False
        else:
            st.warning("Please provide a Gemini API key")
            return False
        
        # Initialize Tavily handler (optional)
        if tavily_key:
            with st.spinner("Connecting to Tavily API..."):
                web_handler = WebSearchHandler(tavily_key)
                if web_handler.test_connection():
                    st.session_state.web_search_handler = web_handler
                    st.success("✓ Tavily API connected")
                else:
                    st.warning("Tavily API connection failed - web search will be unavailable")
        else:
            st.info("Tavily API key not provided - web search fallback will be unavailable")
        
        st.session_state.api_keys_validated = True
        return True
        
    except Exception as e:
        st.error(f"Error initializing APIs: {str(e)}")
        return False


def load_stores():
    """Load available file search stores"""
    if st.session_state.gemini_handler:
        stores = st.session_state.gemini_handler.list_file_search_stores()
        st.session_state.stores_list = stores
        return stores
    return []


def render_sidebar():
    """Render the sidebar with controls"""
    with st.sidebar:
        st.title(f"{config.APP_ICON} {config.APP_TITLE}")
        st.markdown("---")
        
        # API Keys Section
        st.subheader("🔑 API Keys")
        
        gemini_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=config.GEMINI_API_KEY,
            help="Get your key from https://aistudio.google.com/"
        )
        
        tavily_key = st.text_input(
            "Tavily API Key (Optional)",
            type="password",
            value=config.TAVILY_API_KEY,
            help="Get your key from https://app.tavily.com/"
        )
        
        if st.button("Connect APIs", type="primary"):
            validate_and_initialize_apis(gemini_key, tavily_key)
        
        st.markdown("---")
        
        # File Search Store Management
        if st.session_state.api_keys_validated:
            st.subheader("📚 File Search Stores")
            
            # Refresh stores button
            if st.button("🔄 Refresh Stores"):
                load_stores()
            
            # Create new store
            with st.expander("➕ Create New Store"):
                new_store_name = st.text_input("Store Name")
                if st.button("Create Store"):
                    if new_store_name:
                        store_name = st.session_state.gemini_handler.create_file_search_store(
                            new_store_name
                        )
                        if store_name:
                            st.success(f"Created store: {new_store_name}")
                            load_stores()
                            st.rerun()
                    else:
                        st.warning("Please enter a store name")
            
            # Select store
            stores = st.session_state.stores_list
            if stores:
                store_options = {s['display_name']: s['name'] for s in stores}
                selected_display = st.selectbox(
                    "Select Store",
                    options=list(store_options.keys())
                )
                st.session_state.selected_store = store_options[selected_display]
                
                # Store info
                st.info(f"Selected: {selected_display}")
                
                # Delete store
                if st.button("🗑️ Delete Selected Store", type="secondary"):
                    if st.session_state.gemini_handler.delete_file_search_store(
                        st.session_state.selected_store
                    ):
                        st.success("Store deleted")
                        st.session_state.selected_store = None
                        load_stores()
                        st.rerun()
            else:
                st.warning("No stores available. Create one to get started!")
            
            st.markdown("---")
            
            # Document Upload Section
            if st.session_state.selected_store:
                st.subheader("📄 Document Upload")
                
                # Upload from documents folder
                with st.expander("📁 Upload from Documents Folder"):
                    if st.button("Scan & Upload Documents"):
                        stats = st.session_state.document_manager.upload_documents_folder(
                            st.session_state.selected_store
                        )
                        st.success(
                            f"Uploaded: {stats['uploaded']}, "
                            f"Skipped: {stats['skipped']}, "
                            f"Failed: {stats['failed']}"
                        )
                
                # Upload single file
                with st.expander("⬆️ Upload Single File"):
                    uploaded_file = st.file_uploader(
                        "Choose a file",
                        type=list(config.SUPPORTED_EXTENSIONS),
                        help="Upload a document to add to the selected store"
                    )
                    if uploaded_file and st.button("Upload File"):
                        success = st.session_state.document_manager.upload_single_file(
                            uploaded_file,
                            st.session_state.selected_store
                        )
                        if success:
                            st.success("File uploaded successfully!")
                
                # Show uploaded files
                with st.expander("📋 View Uploaded Files"):
                    files = st.session_state.document_manager.get_uploaded_files_for_store(
                        st.session_state.selected_store
                    )
                    if files:
                        for file in files:
                            st.text(f"• {file['display_name']}")
                    else:
                        st.info("No files uploaded yet")
            
            st.markdown("---")
            
            # Settings
            st.subheader("⚙️ Settings")
            
            model = st.selectbox(
                "Model",
                options=[config.DEFAULT_MODEL, config.ALTERNATIVE_MODEL],
                index=0
            )
            
            temperature = st.slider(
                "Temperature",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_TEMPERATURE,
                step=0.1,
                help="Higher values make output more random"
            )
            
            max_tokens = st.number_input(
                "Max Tokens",
                min_value=256,
                max_value=8192,
                value=config.DEFAULT_MAX_TOKENS,
                step=256
            )
            
            grounding_threshold = st.slider(
                "Grounding Threshold",
                min_value=0.0,
                max_value=1.0,
                value=config.GROUNDING_THRESHOLD,
                step=0.1,
                help="Threshold for triggering web search fallback"
            )
            
            debug_mode = st.checkbox(
                "Debug Mode",
                value=False,
                help="Show detailed debugging information for citations"
            )
            
            # Store settings in session state
            st.session_state.model = model
            st.session_state.temperature = temperature
            st.session_state.max_tokens = max_tokens
            st.session_state.grounding_threshold = grounding_threshold
            st.session_state.debug_mode = debug_mode


def render_chat_message(role: str, content: str, citations: list = None):
    """Render a chat message with citations"""
    with st.chat_message(role):
        st.markdown(content)
        
        if citations and len(citations) > 0:
            with st.expander("📚 Sources", expanded=True):
                for idx, citation in enumerate(citations, 1):
                    if citation.get('type') == 'web':
                        # Web citations use 'url' field
                        url = citation.get('url', citation.get('uri', '#'))
                        title = citation.get('title', 'Web Source')
                        st.markdown(f"**Source {idx} (Web):** [{title}]({url})")
                        if citation.get('content'):
                            st.caption(citation['content'][:200] + "...")
                    elif citation.get('type') == 'document':
                        # Document citations use 'uri' and 'text' fields
                        title = citation.get('title', citation.get('uri', 'Document'))
                        st.markdown(f"**Source {idx} (Document):** {title}")
                        if citation.get('text'):
                            st.caption(citation['text'][:200] + "...")
                        elif citation.get('uri'):
                            st.caption(f"URI: {citation['uri']}")
        elif citations is not None:
            st.info("No source citations available for this response.")


def process_query(query: str):
    """Process user query with File Search and optional web search fallback"""
    if not st.session_state.selected_store:
        st.error("Please select a file search store first")
        return
    
    # Query with File Search
    with st.spinner("Searching documents..."):
        response_text, grounding_metadata, success = st.session_state.gemini_handler.query_with_file_search(
            query=query,
            store_names=[st.session_state.selected_store],
            model=st.session_state.get('model', config.DEFAULT_MODEL),
            temperature=st.session_state.get('temperature', config.DEFAULT_TEMPERATURE),
            max_tokens=st.session_state.get('max_tokens', config.DEFAULT_MAX_TOKENS)
        )
    
    if not success or not response_text:
        st.error("Failed to get response from Gemini")
        return
    
    # Extract citations
    debug_mode = st.session_state.get('debug_mode', False)
    
    if debug_mode:
        st.write("🔍 **Debug: Grounding Metadata Present:**", grounding_metadata is not None)
    
    citations = st.session_state.gemini_handler.extract_citations(grounding_metadata, debug=debug_mode)
    
    if debug_mode:
        st.write(f"🔍 **Debug: Extracted {len(citations)} citations**")
        if citations:
            st.json(citations)
    
    # Calculate grounding score
    grounding_score = st.session_state.gemini_handler.calculate_grounding_score(grounding_metadata)
    
    if debug_mode:
        st.write(f"🔍 **Debug: Grounding Score:** {grounding_score:.2f}")
    
    # Check if web search fallback is needed
    threshold = st.session_state.get('grounding_threshold', config.GROUNDING_THRESHOLD)
    use_web_search = grounding_score < threshold and st.session_state.web_search_handler
    
    if use_web_search:
        st.info("Document grounding is low. Searching the web for additional information...")
        
        with st.spinner("Searching the web..."):
            web_context, web_citations = st.session_state.web_search_handler.search_and_format(query)
        
        if web_context:
            # Generate answer with web context
            with st.spinner("Generating answer with web results..."):
                enhanced_response = st.session_state.gemini_handler.generate_answer_with_context(
                    query=query,
                    context=web_context,
                    model=st.session_state.get('model', config.DEFAULT_MODEL),
                    temperature=st.session_state.get('temperature', config.DEFAULT_TEMPERATURE)
                )
            
            if enhanced_response:
                response_text = enhanced_response
                citations.extend(web_citations)
                st.success("Answer enhanced with web search results")
    
    # Add to chat history
    st.session_state.messages.append({
        'role': 'user',
        'content': query
    })
    
    st.session_state.messages.append({
        'role': 'assistant',
        'content': response_text,
        'citations': citations,
        'grounding_score': grounding_score
    })


def render_main_area():
    """Render the main chat area"""
    st.title(f"{config.APP_ICON} Gemini File Search RAG")
    st.markdown("Ask questions about your documents. Web search will be used as fallback when needed.")
    
    # Check if ready
    if not st.session_state.api_keys_validated:
        st.info("👈 Please enter your API keys in the sidebar and click 'Connect APIs' to get started.")
        return
    
    if not st.session_state.selected_store:
        st.warning("👈 Please select or create a file search store in the sidebar.")
        return
    
    # Chat controls
    col1, col2 = st.columns([6, 1])
    with col2:
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
    
    with col1:
        if st.button("💾 Export Chat"):
            if st.session_state.messages:
                export_data = {
                    'exported_at': datetime.now().isoformat(),
                    'messages': st.session_state.messages
                }
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(export_data, indent=2),
                    file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    st.markdown("---")
    
    # Display chat history
    for message in st.session_state.messages:
        render_chat_message(
            role=message['role'],
            content=message['content'],
            citations=message.get('citations')
        )
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        process_query(prompt)
        st.rerun()


def main():
    """Main application entry point"""
    initialize_session_state()
    
    # Load stores if API is validated
    if st.session_state.api_keys_validated and not st.session_state.stores_list:
        load_stores()
    
    # Render UI
    render_sidebar()
    render_main_area()


if __name__ == "__main__":
    main()
