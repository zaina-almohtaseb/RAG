# Developer Guide

## Development Setup

### Prerequisites
- Python 3.8+
- Node.js 14+ (optional, for frontend development)
- Git

### Local Development Environment

1. **Clone the repository:**
```bash
git clone <repository-url>
cd RAG-App
```

2. **Backend setup:**
```bash
cd server
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate     # Windows

pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies
```

3. **Frontend setup:**
```bash
cd client
# No additional setup needed for vanilla JS
# Optional: install live server for development
npm install -g live-server
```

4. **Start development servers:**
```bash
# Terminal 1: Backend
cd server
uvicorn main:app --reload --port 8000

# Terminal 2: Frontend
cd client
python -m http.server 5173
# or
live-server --port=5173
```

---

## Project Structure

```
RAG-App/
├── server/                 # Backend (FastAPI)
│   ├── main.py            # Main application
│   ├── requirements.txt   # Python dependencies
│   ├── .venv/            # Virtual environment
│   ├── kb/               # Knowledge base storage
│   │   ├── split.index   # FAISS index for chunks
│   │   ├── split.jsonl   # Chunk metadata
│   │   ├── token.index   # FAISS index for tokens
│   │   └── token.jsonl   # Token metadata
│   └── models/           # Downloaded models cache
├── client/                # Frontend (HTML/JS)
│   ├── index.html        # Main UI
│   └── app.js            # Client-side logic
├── docs/                 # Documentation
│   ├── API.md           # API documentation
│   ├── DEPLOYMENT.md    # Deployment guide
│   └── DEVELOPER.md     # This file
└── README.md            # Project overview
```

---

## Code Architecture

### Backend Architecture

#### Core Components

1. **Text Processing Pipeline**
```python
# Text normalization for Arabic
def normalize_ar(s: str) -> str:
    # Remove diacritics, standardize characters
    
# Tokenization
def tokens_ar(s: str) -> List[str]:
    # Split Arabic text into tokens
    
# Chunking
def make_chunks(text: str, max_chars: int = 520) -> List[str]:
    # Split text into overlapping chunks
```

2. **Document Processing**
```python
# PDF extraction
def pdf_to_pages(b: bytes) -> List[Dict]:
    # Extract text from PDF pages
    
# Article detection
def detect_article_at_position(page_text: str, pos: int) -> Optional[str]:
    # Find legal article numbers
    
# Metadata extraction
def extract_metadata(document) -> Dict:
    # Extract source, page, article info
```

3. **Search and Retrieval**
```python
# Hybrid search
def hybrid_search(question: str) -> List[int]:
    # Combine FAISS semantic + BM25 keyword search
    
# Intent detection
def detect_intent(question: str) -> str:
    # Classify question type (branches, definitions, etc.)
    
# Specialized extractors
def extract_insurance_branches(text: str) -> List[str]:
    # Extract insurance branch names from legal text
```

#### API Layer
```python
# FastAPI application
app = FastAPI(title="Arabic RAG — Legal")

# CORS middleware for development
app.add_middleware(CORSMiddleware, ...)

# Route handlers
@app.post("/ingest")  # Document upload
@app.post("/query")   # Question answering
@app.get("/health")   # System status
@app.post("/reset")   # Clear knowledge base
```

### Frontend Architecture

#### Simple Vanilla JavaScript

```javascript
// app.js structure
const API_BASE = 'http://127.0.0.1:8000';

// DOM elements
const ingestBtn = $('#ingestBtn');
const askBtn = $('#askBtn');
const answerDiv = $('#answer');

// API communication
async function postJSON(url, body) {
    // HTTP POST with JSON
}

async function uploadFiles(files) {
    // FormData upload
}

// Event handlers
ingestBtn.onclick = handleFileUpload;
askBtn.onclick = handleQuestion;
```

---

## Development Workflow

### 1. Adding New Features

#### Backend Feature Development

1. **Add intent detection:**
```python
def looks_like_new_feature(question: str) -> bool:
    """Detect if question is about new feature"""
    normalized = normalize_ar(question)
    keywords = {"keyword1", "keyword2", "keyword3"}
    return any(kw in normalized for kw in keywords)
```

2. **Create specialized extractor:**
```python
def extract_new_feature_data(text: str) -> List[str]:
    """Extract specific data from legal text"""
    # Implement extraction logic
    # Use regex patterns for Arabic legal text
    # Return structured data
```

3. **Add to query routing:**
```python
@app.post("/query")
def query(q: Q):
    if looks_like_new_feature(q.question):
        return handle_new_feature(q.question)
    # ... existing logic
```

#### Frontend Feature Development

1. **Add UI elements:**
```html
<!-- Add to index.html -->
<div class="feature-section">
    <button id="newFeatureBtn">New Feature</button>
    <div id="newFeatureResult"></div>
</div>
```

2. **Add JavaScript handlers:**
```javascript
// Add to app.js
$('#newFeatureBtn').onclick = async () => {
    const result = await postJSON('/api/new-feature', {});
    $('#newFeatureResult').textContent = result.data;
};
```

### 2. Testing

#### Backend Testing

```python
# test_main.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    
def test_query():
    response = client.post("/query", json={
        "question": "ما هي فروع التأمين؟"
    })
    assert response.status_code == 200
    assert "answer" in response.json()

# Run tests
pytest test_main.py -v
```

#### Frontend Testing

```javascript
// Simple manual testing
// test.js
function testAPIConnection() {
    fetch('http://localhost:8000/health')
        .then(r => r.json())
        .then(data => console.log('API OK:', data))
        .catch(e => console.error('API Error:', e));
}

testAPIConnection();
```

### 3. Code Quality

#### Python Code Style

```python
# Use black for formatting
pip install black
black server/

# Use flake8 for linting
pip install flake8
flake8 server/ --max-line-length=88

# Use mypy for type checking
pip install mypy
mypy server/main.py
```

#### JavaScript Code Style

```javascript
// Use Prettier for formatting
npm install -g prettier
prettier --write client/app.js

// Use ESLint for linting
npm install -g eslint
eslint client/app.js
```

---

## Debugging

### Backend Debugging

#### 1. Logging
```python
import logging

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Add debug logs
@app.post("/query")
def query(q: Q):
    logger.debug(f"Received question: {q.question}")
    # ... processing
    logger.debug(f"Found {len(candidates)} candidates")
    return result
```

#### 2. Interactive Debugging
```python
# Add breakpoints
import pdb

@app.post("/query")
def query(q: Q):
    pdb.set_trace()  # Debugger will stop here
    # ... rest of function
```

#### 3. Performance Profiling
```python
import time
import cProfile

def profile_query(question: str):
    """Profile query performance"""
    start = time.time()
    result = process_query(question)
    end = time.time()
    print(f"Query took {end - start:.2f} seconds")
    return result

# Full profiling
cProfile.run('process_query("test question")')
```

### Frontend Debugging

#### 1. Browser Developer Tools
```javascript
// Add console logging
console.log('Sending request:', requestData);
console.time('API Call');
const response = await fetch(url, options);
console.timeEnd('API Call');
console.log('Response:', response);

// Network tab: Monitor HTTP requests
// Console tab: View JavaScript errors
// Elements tab: Inspect DOM changes
```

#### 2. Error Handling
```javascript
async function safeAPICall(url, data) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        // Show user-friendly error message
        showError('حدث خطأ في الاتصال بالخادم');
        throw error;
    }
}
```

---

## Performance Optimization

### Backend Optimization

#### 1. Embedding Model Optimization
```python
# Model caching
@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer(EMBED_MODEL_NAME)

# Batch processing
def embed_batch(texts: List[str], batch_size: int = 32):
    model = get_model()
    embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch_embs = model.encode(batch, show_progress_bar=False)
        embeddings.extend(batch_embs)
    return embeddings
```

#### 2. Search Optimization
```python
# Index optimization
def optimize_faiss_index(index):
    # Train index for better performance
    if hasattr(index, 'train'):
        index.train(training_data)
    return index

# Result caching
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_search(question_hash: str):
    # Cache frequent queries
    return search_results
```

#### 3. Memory Management
```python
import gc
import psutil

def monitor_memory():
    process = psutil.Process()
    memory_mb = process.memory_info().rss / 1024 / 1024
    print(f"Memory usage: {memory_mb:.1f} MB")
    
def cleanup_memory():
    gc.collect()  # Force garbage collection
```

### Frontend Optimization

#### 1. Request Optimization
```javascript
// Debounce search requests
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const debouncedSearch = debounce(performSearch, 300);
```

#### 2. UI Responsiveness
```javascript
// Show loading states
function showLoading() {
    $('#askBtn').disabled = true;
    $('#askBtn').textContent = 'جاري البحث...';
}

function hideLoading() {
    $('#askBtn').disabled = false;
    $('#askBtn').textContent = 'اسأل';
}

// Chunked result display
function displayResultsChunked(results, chunkSize = 10) {
    results.forEach((result, index) => {
        setTimeout(() => {
            displayResult(result);
        }, index * 100);  // Stagger display
    });
}
```

---

## Common Development Tasks

### 1. Adding New Document Types

```python
# In main.py, extend the ingest function
SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.rtf'}

def process_rtf(content: bytes) -> str:
    """Process RTF documents"""
    # Implement RTF parsing
    return extracted_text

@app.post("/ingest")
async def ingest(files: List[UploadFile] = File(...)):
    for file in files:
        ext = pathlib.Path(file.filename).suffix.lower()
        
        if ext == '.rtf':
            content = await file.read()
            text = process_rtf(content)
            # ... rest of processing
```

### 2. Improving Arabic Text Processing

```python
# Enhanced Arabic normalization
def advanced_normalize_ar(text: str) -> str:
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Normalize punctuation
    text = text.replace('؟', '?').replace('؛', ';')
    
    # Handle Arabic numerals
    text = re.sub(r'[٠-٩]', lambda m: str(ord(m.group()) - ord('٠')), text)
    
    # Normalize Arabic characters
    text = text.replace('ة', 'ه')  # Ta marbuta to ha
    text = text.replace('ئ', 'ي')  # Hamza on ya to ya
    
    return text.strip()
```

### 3. Adding Query Analytics

```python
# Track query patterns
query_stats = {
    'total_queries': 0,
    'by_intent': defaultdict(int),
    'response_times': [],
    'popular_questions': defaultdict(int)
}

@app.post("/query")
def query(q: Q):
    start_time = time.time()
    
    # Process query
    intent = detect_intent(q.question)
    result = process_query(q)
    
    # Update stats
    query_stats['total_queries'] += 1
    query_stats['by_intent'][intent] += 1
    query_stats['response_times'].append(time.time() - start_time)
    query_stats['popular_questions'][q.question] += 1
    
    return result

@app.get("/analytics")
def get_analytics():
    return {
        'total_queries': query_stats['total_queries'],
        'avg_response_time': sum(query_stats['response_times']) / len(query_stats['response_times']),
        'intent_distribution': dict(query_stats['by_intent']),
        'popular_questions': dict(sorted(query_stats['popular_questions'].items(), key=lambda x: x[1], reverse=True)[:10])
    }
```

---

## Contributing Guidelines

### 1. Code Review Process

1. **Create feature branch:**
```bash
git checkout -b feature/new-arabic-feature
```

2. **Make changes with tests:**
```python
# Add feature implementation
# Add corresponding tests
# Update documentation
```

3. **Submit pull request:**
- Clear description of changes
- Include test results
- Update relevant documentation

### 2. Commit Message Format

```
feat: add insurance branch extraction for Arabic legal docs

- Implement regex patterns for Arabic legal text
- Add specialized extractor for insurance branches
- Include test cases for various document formats

Fixes #123
```

### 3. Documentation Updates

Always update documentation when:
- Adding new API endpoints
- Changing existing functionality
- Adding new dependencies
- Modifying configuration options

---

## Troubleshooting Development Issues

### Common Issues and Solutions

1. **Model download fails:**
```bash
# Manual model download
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2')"
```

2. **CORS errors in browser:**
```python
# Update CORS settings in main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    # ...
)
```

3. **Arabic text encoding issues:**
```python
# Ensure UTF-8 encoding
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()
```

4. **Memory issues with large documents:**
```python
# Process documents in chunks
def process_large_document(content: str, chunk_size: int = 1000000):
    for i in range(0, len(content), chunk_size):
        chunk = content[i:i + chunk_size]
        yield process_chunk(chunk)
```

### Debug Checklist

- [ ] Backend server running on port 8000
- [ ] Frontend accessible on port 5173
- [ ] CORS configured correctly
- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Model downloaded successfully
- [ ] Knowledge base directory writable
- [ ] No port conflicts
- [ ] Firewall not blocking connections
