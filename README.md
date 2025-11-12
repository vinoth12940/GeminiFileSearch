# 🔍 Gemini File Search RAG Application

A Retrieval-Augmented Generation (RAG) application using Google's Gemini File Search API and Streamlit. Upload documents, ask questions, and get accurate answers with source citations. Automatically falls back to web search when needed.

## ✨ Features

- 📚 Upload documents (PDF, DOCX, TXT, HTML, Markdown, JSON, CSV, Excel, PowerPoint, code files)
- 🔍 Semantic search with automatic chunking and embedding
- 💬 Interactive chat interface with history
- 📖 Source citations from documents
- 🌐 Web search fallback (Tavily)
- 🗂️ Multiple document collections
- ⚙️ Customizable settings (temperature, tokens, grounding threshold)
- 📤 Export chat history
- 🎨 Modern UI with Tailwind CSS & Material Design inspiration

## 🏗️ How It Works

**Gemini File Search handles everything automatically:**
- ✅ Document parsing (all formats)
- ✅ Text chunking with configurable parameters
- ✅ Embedding generation (768-dim vectors)
- ✅ Vector storage and indexing
- ✅ Semantic search with cosine similarity

**No need for PyPDF2, python-docx, LangChain, or ChromaDB!**

### Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI[Streamlit Web UI]
    end
    
    subgraph "Application Layer"
        APP[app.py<br/>Main Controller]
    end
    
    subgraph "Business Logic"
        GH[gemini_handler.py<br/>Gemini Operations]
        DM[document_manager.py<br/>Document Management]
        WS[web_search_handler.py<br/>Web Search]
        CFG[config.py<br/>Configuration]
    end
    
    subgraph "External Services"
        GEMINI[Gemini API<br/>File Search]
        TAVILY[Tavily API<br/>Web Search]
    end
    
    subgraph "Storage"
        VDB[(Vector Database<br/>File Search Store)]
        DOCS[documents/<br/>Local Files]
        TRACK[.document_tracking.json]
    end
    
    UI --> APP
    APP --> GH
    APP --> DM
    APP --> WS
    APP --> CFG
    
    GH --> GEMINI
    DM --> GEMINI
    WS --> TAVILY
    
    GEMINI --> VDB
    DM --> DOCS
    DM --> TRACK
    
    style UI fill:#e3f2fd
    style APP fill:#fff9c4
    style GH fill:#e1bee7
    style DM fill:#e1bee7
    style WS fill:#e1bee7
    style GEMINI fill:#c8e6c9
    style VDB fill:#b2dfdb
```

## 📋 Prerequisites

- Python 3.9+
- Gemini API key (free tier: 15 req/min, 1M tokens/min, 1.5K req/day)
- Tavily API key (optional, free tier: 1K calls/month)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

Create `.env` file:
```bash
GEMINI_API_KEY=your_gemini_key_here
TAVILY_API_KEY=your_tavily_key_here  # Optional
```

**Get API Keys:**
- Gemini: https://aistudio.google.com/
- Tavily: https://app.tavily.com/

### 3. Run the App

```bash
streamlit run app.py
```

App opens at `http://localhost:8501`

### 4. Use the App

1. **Connect APIs** - Enter keys in sidebar, click "Connect APIs"
2. **Create Store** - Create a file search store for your documents
3. **Upload Documents** - Place files in `documents/` folder or upload via UI
4. **Ask Questions** - Type in chat, get answers with citations
5. **Manage** - Switch stores, view files, clear chat, export history

## 📁 Project Structure

```
GeminiFileSearch/
├── app.py                    # Main Streamlit application
├── config.py                 # Configuration and settings
├── gemini_handler.py         # Gemini File Search operations
├── web_search_handler.py     # Tavily web search integration
├── document_manager.py       # Document upload and tracking
├── requirements.txt          # Dependencies
├── .env                      # API keys (create this)
├── .env.example             # Template
├── .gitignore               # Git ignore
└── documents/               # Place your documents here
```

## 🎯 Detailed Usage

### Document Upload

**Option A: Bulk Upload from Folder**
```bash
# 1. Place files in documents/ folder
cp your-file.pdf documents/

# 2. In app sidebar: "📁 Upload from Documents Folder"
# 3. Click "Scan & Upload Documents"
```

**Option B: Single File Upload**
```bash
# In app sidebar: "⬆️ Upload Single File"
# Browse and select file
```

### Supported File Types

**Documents:** PDF, DOC, DOCX, ODT, RTF  
**Spreadsheets:** XLS, XLSX, CSV, TSV  
**Presentations:** PPT, PPTX  
**Text:** TXT, MD, Markdown, RST, HTML, XML  
**Data:** JSON, JSONL, YAML, YML  
**Code:** Python, JavaScript, TypeScript, Java, C++, Go, Rust, PHP, Ruby, etc.

### Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant App as app.py
    participant GH as Gemini Handler
    participant Gemini as Gemini API
    participant VDB as Vector DB
    participant Tavily as Tavily API
    
    User->>UI: Ask question
    UI->>App: process_query()
    App->>GH: query_with_file_search()
    GH->>Gemini: generate_content()
    Gemini->>VDB: Semantic search
    VDB-->>Gemini: Top K chunks
    Gemini->>Gemini: Generate answer
    Gemini-->>GH: Response + metadata
    GH-->>App: Text + citations
    
    App->>App: Calculate grounding score
    
    alt Score < threshold
        App->>Tavily: Web search
        Tavily-->>App: Web results
        App->>Gemini: Enhance with web context
        Gemini-->>App: Enhanced answer
    end
    
    App->>UI: Display answer + citations
    UI-->>User: Show response
```

### Settings

Adjust in sidebar:
- **Model:** `gemini-2.5-flash` (faster) or `gemini-2.5-pro` (better)
- **Temperature:** 0.0 (deterministic) to 1.0 (creative)
- **Max Tokens:** Response length limit
- **Grounding Threshold:** When to trigger web search (0.0-1.0)
- **Debug Mode:** Show detailed citation extraction info

## ⚙️ Configuration

Edit `config.py` for advanced settings:

```python
# Chunking parameters
DEFAULT_MAX_TOKENS_PER_CHUNK = 500
DEFAULT_MAX_OVERLAP_TOKENS = 50

# Web search settings
TAVILY_MAX_RESULTS = 5
GROUNDING_THRESHOLD = 0.3

# Model settings
DEFAULT_MODEL = "gemini-2.5-flash"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2048
```

## 🔧 Troubleshooting

### Citations Not Showing

1. **Enable Debug Mode** in sidebar settings
2. Ask a specific question about your document
3. Check debug output:
   - Is grounding_metadata present?
   - Are grounding_chunks populated?
   - What attributes are available?

### Connection Errors

**"Failed to connect to Gemini API"**
- Verify API key is correct
- Check internet connection
- Ensure rate limits not exceeded

**"No stores available"**
- Create a new store using sidebar
- Check API key permissions

### Upload Issues

**"Upload failed"**
- Verify file type is supported
- Check file size (Gemini has limits)
- Ensure file is not corrupted

**"File already uploaded"**
- App tracks uploads in `.document_tracking.json`
- Delete tracking file to re-upload

### Web Search Not Working

- Verify Tavily API key
- Check monthly quota
- Web search is optional - app works without it

### Slow Performance

- Reduce chunk size in config
- Use `gemini-2.5-flash` instead of `pro`
- Check API rate limits

## 🔍 How Gemini File Search Works Internally

### Where Documents Are Stored

After you upload a document, it's stored in **three different locations**:

```mermaid
graph TB
    A[User uploads document.pdf] --> B{Storage Locations}
    
    B --> C[Local: documents/ folder]
    B --> D[Temporary: Gemini File API]
    B --> E[Permanent: File Search Store]
    
    C --> F[Your Computer<br/>Original file stays here<br/>Forever]
    D --> G[Gemini Cloud<br/>Temporary reference<br/>Deleted after 48 hours]
    E --> H[Gemini Cloud Vector DB<br/>Embeddings + chunks<br/>Persists indefinitely]
    
    style C fill:#e3f2fd
    style D fill:#ffccbc
    style E fill:#c8e6c9
    style F fill:#bbdefb
    style G fill:#ef9a9a
    style H fill:#a5d6a7
```

#### Storage Breakdown

| Data Type | Location | Duration | Purpose |
|-----------|----------|----------|---------|
| **Original File** | `documents/` folder (local) | Forever | Backup, reference |
| **Temporary File** | Gemini Cloud | 48 hours | Processing reference |
| **Text Chunks** | File Search Store (cloud) | Indefinitely | Searchable text |
| **Vector Embeddings** | File Search Store (cloud) | Indefinitely | Semantic search |
| **Metadata** | File Search Store (cloud) | Indefinitely | Document info |
| **Upload Tracking** | `.document_tracking.json` (local) | Forever | Prevent duplicates |

#### Example: 5MB PDF Upload

```
Step 1: Original File
├─ Location: documents/research-paper.pdf
├─ Size: 5MB
└─ Status: Stays on your computer

Step 2: Temporary Upload
├─ Gemini creates File object: "files/xyz789abc"
├─ Duration: 48 hours
└─ Then: Auto-deleted

Step 3: Processing
├─ Parse PDF → Extract 50,000 words
├─ Chunk text → 100 chunks (500 tokens each)
├─ Generate embeddings → 100 vectors (768 dimensions)
└─ Result: ~300KB of vectors + text

Step 4: Permanent Storage
├─ Location: File Search Store (cloud)
├─ Contains: Chunks + Vectors + Metadata
└─ Status: Searchable forever

Step 5: Local Tracking
└─ Update: .document_tracking.json
```

**Important Notes:**
- ✅ Original files safe on your computer
- ✅ Can delete local file after upload (embeddings remain searchable)
- ✅ No duplicate uploads (tracked locally)
- ✅ Free tier includes unlimited storage
- ✅ Embeddings persist until you delete the store

### Document Processing Pipeline

```mermaid
flowchart LR
    A[Upload<br/>PDF/DOCX] --> B[Gemini API]
    B --> C[Parse<br/>Document]
    C --> D[Extract<br/>Text]
    D --> E[Chunk Text<br/>500 tokens/chunk<br/>50 overlap]
    E --> F[Generate<br/>Embeddings<br/>768-dim vectors]
    F --> G[(Vector DB<br/>Store & Index)]
    G --> H[Ready for<br/>Semantic Search]
    
    style A fill:#e3f2fd
    style C fill:#fff9c4
    style E fill:#f8bbd0
    style F fill:#c8e6c9
    style G fill:#b2dfdb
    style H fill:#a5d6a7
```

### Semantic Search

```mermaid
flowchart TB
    A[User Query:<br/>'What is attention mechanism?'] --> B[Convert to<br/>Embedding]
    B --> C[Query Vector<br/>768 dimensions]
    
    D[(Vector Database)] --> E[Chunk 1 Vector]
    D --> F[Chunk 2 Vector]
    D --> G[Chunk 3 Vector]
    D --> H[Chunk N Vector]
    
    C --> I[Calculate<br/>Cosine Similarity]
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J[Rank by<br/>Similarity Score]
    J --> K[Top K Chunks<br/>Most Relevant]
    K --> L[Generate Answer<br/>with Context]
    L --> M[Add Citations<br/>to Response]
    
    style A fill:#e3f2fd
    style C fill:#fff9c4
    style I fill:#f8bbd0
    style K fill:#c8e6c9
    style M fill:#a5d6a7
```

### Cosine Similarity Formula

```
similarity = (Query · Document) / (||Query|| × ||Document||)

Result: -1 to 1
- 1.0 = Identical
- 0.0 = Unrelated
- -1.0 = Opposite
```

### Web Search Fallback Logic

```mermaid
flowchart TD
    A[Response Generated] --> B[Calculate Grounding Score]
    B --> C["score = (chunks * 0.3) + (supports * 0.2)"]
    C --> D{"score < 0.3?"}
    
    D -->|No| E[Use Document Answer]
    D -->|Yes| F{Tavily Available?}
    
    F -->|No| G[Show Low Confidence Warning]
    F -->|Yes| H[Trigger Web Search]
    
    H --> I[Tavily Search Top 5 Results]
    I --> J[Combine with Document Context]
    J --> K[Generate Enhanced Answer]
    K --> L[Display with Mixed Citations]
    
    E --> M[Display with Document Citations]
    G --> M
    
    style B fill:#fff9c4
    style D fill:#f8bbd0
    style H fill:#ffccbc
    style K fill:#c8e6c9
    style L fill:#a5d6a7
    style M fill:#a5d6a7
```

## 📊 Data Flow

### Complete Upload Flow with Storage

```mermaid
sequenceDiagram
    participant User
    participant Local as Local Filesystem
    participant App as Application
    participant API as Gemini API
    participant Temp as Temporary Storage
    participant Vector as Vector Database
    participant Track as Tracking File
    
    User->>Local: Place file in documents/
    User->>App: Click "Upload Documents"
    
    App->>Local: Scan documents/ folder
    Local-->>App: List of files
    
    App->>Track: Check if already uploaded
    Track-->>App: Not uploaded yet
    
    App->>API: upload_to_file_search_store()
    API->>Temp: Create File object (48h)
    
    API->>API: Parse document
    API->>API: Extract text
    API->>API: Chunk (500 tokens)
    API->>API: Generate embeddings (768-dim)
    
    API->>Vector: Store chunks + embeddings
    Note over Vector: Stored indefinitely
    
    API-->>App: Upload complete
    
    App->>Track: Mark as uploaded
    Track-->>App: Tracking updated
    
    App-->>User: Success message
    
    Note over Local: Original: KEPT
    Note over Temp: After 48h: DELETED
    Note over Vector: Embeddings: KEPT
```

### Upload Flow

```mermaid
flowchart TD
    A[User places files<br/>in documents/ folder] --> B[DocumentManager<br/>scan_documents_folder]
    B --> C{File already<br/>uploaded?}
    C -->|No| D[upload_to_file_search_store]
    C -->|Yes| E[Skip file]
    D --> F[Gemini API<br/>Parse, Chunk, Embed]
    F --> G[(Vector DB<br/>Store)]
    G --> H[Update<br/>.document_tracking.json]
    H --> I[Upload Complete]
    E --> I
    
    style A fill:#e3f2fd
    style C fill:#fff9c4
    style F fill:#c8e6c9
    style G fill:#b2dfdb
    style I fill:#a5d6a7
```

### Query Flow

```mermaid
flowchart TD
    A[User enters question] --> B[query_with_file_search]
    B --> C[Gemini API<br/>Semantic Search]
    C --> D[(Vector DB<br/>Retrieve Chunks)]
    D --> E[LLM Generate Answer]
    E --> F[extract_citations]
    F --> G[calculate_grounding_score]
    G --> H{Score < threshold?}
    H -->|Yes| I[WebSearchHandler<br/>Tavily Search]
    H -->|No| J[Display Answer<br/>+ Document Citations]
    I --> K[Combine Results]
    K --> L[Display Answer<br/>+ Mixed Citations]
    
    style A fill:#e3f2fd
    style C fill:#fff9c4
    style H fill:#f8bbd0
    style I fill:#ffccbc
    style J fill:#a5d6a7
    style L fill:#a5d6a7
```

## 💾 Storage & Data Management

### What Gets Stored Where

**Local Storage (Your Computer):**
```
GeminiFileSearch/
├── documents/                    # Original files (forever)
│   └── your-document.pdf        # 5MB original
├── .document_tracking.json      # Upload history (forever)
└── .env                         # API keys (forever)
```

**Gemini Cloud (Temporary):**
```
Temporary File Storage
└── files/xyz789abc              # Reference only (48 hours)
    └── Then: AUTO-DELETED
```

**Gemini Cloud (Permanent):**
```
File Search Store: fileSearchStores/my-store-123
├── Document Chunks              # Text segments (indefinitely)
├── Vector Embeddings            # 768-dim vectors (indefinitely)
└── Metadata                     # Document info (indefinitely)
```

### Can You Delete Local Files?

**Yes!** After successful upload:

```bash
# Safe to delete
documents/my-document.pdf  ← Original file

# What remains searchable in cloud:
✓ Text chunks
✓ Vector embeddings  
✓ Document metadata
✓ Citations work
✓ Semantic search works
```

### Storage Costs

**Free Tier (Gemini):**
- ✅ Unlimited document storage
- ✅ Unlimited vector embeddings
- ✅ 15 requests per minute
- ✅ 1 million tokens per minute
- ✅ 1,500 requests per day

**Free Tier (Tavily):**
- ✅ 1,000 web searches per month

### Viewing Stored Documents

**In the App:**
```
Sidebar → "📋 View Uploaded Files"
Shows:
- File name
- Upload date  
- Which store
```

**In Tracking File:**
```json
{
  "documents/research.pdf": {
    "fileSearchStores/my-store": {
      "document_name": "research",
      "uploaded_at": 1699999999.123
    }
  }
}
```

### Deleting Data

**Delete Local File:**
```bash
rm documents/my-file.pdf
# Embeddings remain searchable in cloud
```

**Delete from Cloud:**
```
In app: Select store → Click "Delete Store"
# Deletes all embeddings and chunks
# Local files unaffected
```

**Clear Tracking:**
```bash
rm .document_tracking.json
# Allows re-uploading same files
```

## 🔐 Security Best Practices

- ✅ API keys in `.env` file (never in code)
- ✅ `.env` in `.gitignore`
- ✅ File type validation before upload
- ✅ HTTPS for all API calls
- ✅ Session-based state management
- ✅ No sensitive data in logs
- ✅ Original files stay local (you control them)
- ✅ Cloud storage encrypted by Google

## 🚀 Deployment Options

### Option 1: Local (Development)
```bash
streamlit run app.py
```

### Option 2: Streamlit Cloud
```bash
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Add secrets (API keys)
4. Deploy
```

### Option 3: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

Build and run:
```bash
docker build -t gemini-rag .
docker run -p 8501:8501 --env-file .env gemini-rag
```

### Option 4: Cloud VM/Server
```bash
# Install Python 3.9+
# Clone repo
# Install dependencies
# Set up systemd service
# Configure nginx reverse proxy
```

## 📈 Performance Optimization

### Tips for Better Performance

1. **Chunk Size:** Adjust `DEFAULT_MAX_TOKENS_PER_CHUNK` (default: 500)
2. **Model Selection:** Use `gemini-2.5-flash` for speed
3. **Caching:** Handlers cached in session state
4. **Batch Uploads:** Upload multiple files at once
5. **Rate Limiting:** Respect API limits (15 req/min)

### Monitoring

Track these metrics:
- Query response time
- Upload success rate
- API error rate
- Citation extraction rate
- Grounding scores

## 🎓 Technical Details

### Tech Stack

- **Frontend:** Streamlit (Python web framework)
- **Backend:** Python 3.9+
- **AI/ML:** Google Gemini API (gemini-2.5-flash/pro)
- **Vector Search:** Gemini File Search (managed service)
- **Web Search:** Tavily API
- **Storage:** Local filesystem + cloud vector DB

### Key Components

**app.py** - Main application
- Session state management
- UI rendering (sidebar, chat, settings)
- Query processing orchestration
- Citation display

**gemini_handler.py** - Gemini operations
- API client initialization
- File search store management
- Query with file search tool
- Citation extraction from grounding_metadata
- Grounding score calculation

**document_manager.py** - Document handling
- Folder scanning
- Upload to file search store
- Tracking (.document_tracking.json)
- Duplicate detection

**web_search_handler.py** - Web search
- Tavily client
- Search and format results
- Citation extraction from web results

**config.py** - Configuration
- Environment variables
- Default settings
- Supported file types
- Helper functions

### Dependencies

```
streamlit>=1.30.0      # Web UI
google-genai>=1.0.0    # Gemini API (GA version)
python-dotenv>=1.0.0   # Environment variables
tavily-python>=0.3.0   # Web search
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- [ ] Multi-language support
- [ ] Document preview in UI
- [ ] Advanced metadata filtering
- [ ] Custom chunking strategies
- [ ] Batch document upload UI
- [ ] User authentication
- [ ] Conversation branching
- [ ] PDF highlighting of sources
- [ ] REST API endpoint
- [ ] Performance monitoring dashboard

## 📄 License

MIT License - Open source and free to use

## 🙏 Acknowledgments

- **Google Gemini** - Powerful File Search API
- **Tavily** - High-quality web search
- **Streamlit** - Excellent web framework

## 📞 Support & Resources

**Documentation:**
- Gemini API: https://ai.google.dev/gemini-api/docs/file-search
- Tavily API: https://docs.tavily.com/
- Streamlit: https://docs.streamlit.io/

**Getting Help:**
1. Check troubleshooting section above
2. Enable debug mode to see detailed logs
3. Review Gemini API documentation
4. Check API status pages

## 🎯 Example Use Cases

### Research Assistant
```
Store: "Research Papers"
Upload: Academic PDFs
Query: "What are the main findings about attention mechanisms?"
Result: Answer with citations from multiple papers
```

### Documentation Helper
```
Store: "Project Docs"
Upload: Technical documentation, API specs
Query: "How do I authenticate with the API?"
Result: Step-by-step guide with source links
```

### Knowledge Base
```
Store: "Company KB"
Upload: Policies, procedures, FAQs
Query: "What's the vacation policy?"
Result: Exact policy with document reference
```

### Code Assistant
```
Store: "Codebase Docs"
Upload: README, architecture docs, code files
Query: "How does the authentication module work?"
Result: Explanation with code snippets and file references
```

## 🎨 UI Design

The application features a **modern, visually appealing interface** inspired by Tailwind CSS and Material Design:

### Design Highlights
- **Gradient Backgrounds**: Purple/indigo theme with smooth gradients
- **Card-Based Layout**: Rounded corners, shadows, and elevation
- **Dark Sidebar**: Professional dark theme with high contrast
- **Beautiful Citations**: Color-coded cards (blue for web, green for documents)
- **Smooth Animations**: Hover effects, transitions, and loading states
- **Professional Typography**: Inter font family with proper hierarchy
- **Custom Scrollbars**: Gradient-styled scrollbars
- **Responsive Design**: Works on all screen sizes

### Color Palette
- Primary: Purple/Indigo gradient (`#667eea` → `#764ba2`)
- Success: Green (`#10b981`)
- Info: Blue (`#0ea5e9`)
- Warning: Amber (`#f59e0b`)
- Error: Red (`#ef4444`)

For detailed UI documentation, see **[UI_IMPROVEMENTS.md](UI_IMPROVEMENTS.md)**.

## 🔮 Roadmap

**Version 1.1** (Current)
- ✅ Basic RAG with Gemini File Search
- ✅ Web search fallback
- ✅ Citation extraction
- ✅ Multiple stores
- ✅ Debug mode
- ✅ Modern UI with Tailwind/Material Design

**Version 1.2** (Planned)
- [ ] Document preview
- [ ] Better error handling
- [ ] Performance metrics
- [ ] Advanced search filters

**Version 2.0** (Future)
- [ ] Multi-user support
- [ ] Advanced analytics
- [ ] Custom embeddings
- [ ] API endpoints

---

**Built with ❤️ using Google Gemini File Search API**

**Last Updated:** November 12, 2025
