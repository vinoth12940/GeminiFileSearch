# 🔍 Gemini File Search RAG Application

An advanced Retrieval-Augmented Generation (RAG) application built with Google's Gemini File Search API and Streamlit. This application allows you to upload documents, ask questions about them, and get accurate answers with source citations. When documents don't have sufficient information, it automatically falls back to web search using Tavily.

## ✨ Features

- **📚 Document Management**: Upload and index documents (PDF, DOCX, TXT, HTML, Markdown, JSON, CSV, Excel, PowerPoint, and more)
- **🔍 Semantic Search**: Powered by Gemini's File Search API with automatic chunking and embedding
- **💬 Chat Interface**: Interactive chat-based Q&A with conversation history
- **📖 Source Citations**: Automatic extraction and display of sources from grounding metadata
- **🌐 Web Search Fallback**: Automatically searches the web when documents lack information
- **🗂️ Multiple Collections**: Create and manage multiple file search stores for different topics
- **⚙️ Customizable Settings**: Adjust temperature, max tokens, and grounding thresholds
- **📤 Export Chat**: Save conversation history as JSON

## 🏗️ Architecture

The application uses:
- **Google GenAI SDK** (`google-genai`) - The latest GA library for Gemini API
- **Gemini File Search** - Handles all document processing (parsing, chunking, embedding, vector search)
- **Streamlit** - Web interface
- **Tavily API** - Web search for fallback when needed

### Why No Manual Document Processing?

Gemini File Search API handles **everything automatically**:
- ✅ Document parsing (PDF, DOCX, etc.)
- ✅ Text chunking with configurable parameters
- ✅ Embedding generation
- ✅ Vector storage and indexing
- ✅ Semantic search

No need for PyPDF2, python-docx, LangChain, or ChromaDB!

## 📋 Prerequisites

- Python 3.9 or higher
- Gemini API key (free tier available)
- Tavily API key (optional, for web search fallback)

## 🚀 Installation

1. **Clone or download this repository**

```bash
cd /Users/vinothrajalingam/Desktop/AI_Project/GeminiFileSearch
```

2. **Create a virtual environment** (recommended)

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and add your API keys:

```
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

## 🔑 Getting API Keys

### Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click **"Get API Key"**
4. Create a new API key
5. Copy the key to your `.env` file

**Free Tier Includes:**
- 15 requests per minute
- 1 million tokens per minute
- 1,500 requests per day

### Tavily API Key (Optional)

1. Visit [Tavily](https://app.tavily.com/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Copy the key to your `.env` file

**Free Tier Includes:**
- 1,000 API calls per month

## 📁 Project Structure

```
GeminiFileSearch/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration and settings
├── gemini_handler.py           # Gemini File Search operations
├── web_search_handler.py       # Tavily web search integration
├── document_manager.py         # Document upload and tracking
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore file
├── README.md                  # This file
└── documents/                 # Place your documents here
    └── (your documents)
```

## 🎯 Usage

### 1. Start the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### 2. Connect API Keys

- Enter your Gemini API key in the sidebar
- (Optional) Enter your Tavily API key for web search fallback
- Click **"Connect APIs"**

### 3. Create a File Search Store

- In the sidebar, expand **"➕ Create New Store"**
- Enter a name for your store (e.g., "My Documents", "Research Papers")
- Click **"Create Store"**
- Select the store from the dropdown

### 4. Upload Documents

**Option A: Upload from Documents Folder**
1. Place your documents in the `documents/` folder
2. In the sidebar, expand **"📁 Upload from Documents Folder"**
3. Click **"Scan & Upload Documents"**
4. Wait for the upload to complete

**Option B: Upload Single File**
1. In the sidebar, expand **"⬆️ Upload Single File"**
2. Click **"Browse files"** and select a document
3. Click **"Upload File"**

### 5. Ask Questions

- Type your question in the chat input at the bottom
- Press Enter or click Send
- View the answer with source citations
- If document grounding is low, web search will automatically activate

### 6. Manage Your Data

- **View Uploaded Files**: See all files in the current store
- **Switch Stores**: Select different stores from the dropdown
- **Delete Store**: Remove a store and all its documents
- **Clear Chat**: Reset the conversation
- **Export Chat**: Download conversation history as JSON

## ⚙️ Configuration

### Supported File Types

The application supports a wide range of file formats:

**Documents**: PDF, DOC, DOCX, ODT, RTF  
**Spreadsheets**: XLS, XLSX, CSV, TSV  
**Presentations**: PPT, PPTX  
**Text**: TXT, MD, Markdown, RST  
**Web**: HTML, HTM, XML  
**Data**: JSON, JSONL, YAML, YML  
**Code**: Python, JavaScript, TypeScript, Java, C++, Go, Rust, and more  

### Settings

Adjust these in the sidebar:

- **Model**: Choose between `gemini-2.5-flash` (faster) or `gemini-2.5-pro` (more capable)
- **Temperature**: 0.0 (deterministic) to 1.0 (creative)
- **Max Tokens**: Maximum length of generated responses
- **Grounding Threshold**: When to trigger web search fallback (0.0-1.0)

### Advanced Configuration

Edit `config.py` to customize:

```python
# Chunking parameters
DEFAULT_MAX_TOKENS_PER_CHUNK = 500
DEFAULT_MAX_OVERLAP_TOKENS = 50

# Web search settings
TAVILY_MAX_RESULTS = 5
GROUNDING_THRESHOLD = 0.3
```

## 🔧 Troubleshooting

### "Failed to connect to Gemini API"

- Verify your API key is correct
- Check your internet connection
- Ensure you haven't exceeded rate limits

### "No stores available"

- Create a new store using the sidebar
- Check that your API key has proper permissions

### "Upload failed"

- Verify the file type is supported
- Check file size (Gemini has limits)
- Ensure the file is not corrupted

### Web search not working

- Verify your Tavily API key is correct
- Check you haven't exceeded your monthly quota
- Web search is optional - the app works without it

## 📊 How It Works

### Document Indexing Flow

1. **Upload**: Documents are uploaded to Gemini File Search Store
2. **Processing**: Gemini automatically:
   - Parses the document
   - Chunks it into semantic segments
   - Generates embeddings
   - Stores in vector database
3. **Ready**: Documents are searchable within seconds

### Query Flow

1. **User Query**: You ask a question
2. **Semantic Search**: Gemini searches document embeddings
3. **Context Retrieval**: Relevant chunks are retrieved
4. **Answer Generation**: Gemini generates answer with context
5. **Citation Extraction**: Sources are extracted from grounding metadata
6. **Grounding Check**: If grounding score is low:
   - Tavily performs web search
   - Results are combined with Gemini
   - Enhanced answer is generated
7. **Display**: Answer shown with source citations

## 🎨 Features in Detail

### Chat History

- All conversations are stored in session state
- Persists during the session
- Can be cleared with one click
- Exportable as JSON for record-keeping

### Source Citations

- Automatically extracted from Gemini's grounding metadata
- Shows document names and relevant text snippets
- Displays web URLs when web search is used
- Expandable sections for clean UI

### Multiple File Search Stores

- Organize documents by topic or project
- Switch between stores instantly
- Each store maintains its own index
- Delete stores when no longer needed

### Smart Web Search Fallback

- Automatically triggered when document grounding is low
- Uses Tavily for high-quality web results
- Combines web and document knowledge
- Clearly indicates when web search was used

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Google Gemini** for the powerful File Search API
- **Tavily** for web search capabilities
- **Streamlit** for the amazing web framework

## 📞 Support

For issues and questions:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Review [Gemini API Documentation](https://ai.google.dev/gemini-api/docs/file-search)
3. Check [Tavily Documentation](https://docs.tavily.com/)

## 🔮 Future Enhancements

Potential features for future versions:

- [ ] Multi-language support
- [ ] Document preview in UI
- [ ] Advanced metadata filtering
- [ ] Custom chunking strategies
- [ ] Batch document upload
- [ ] User authentication
- [ ] Conversation branching
- [ ] PDF highlighting of sources
- [ ] API endpoint for programmatic access

---

**Built with ❤️ using Google Gemini File Search API**

