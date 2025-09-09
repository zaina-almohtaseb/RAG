# Arabic Legal RAG Application

## Overview

This is a Retrieval-Augmented Generation (RAG) system designed specifically for Arabic legal documents. The application combines semantic search with keyword matching to provide accurate answers to legal queries in Arabic.

## Features

- **Multi-format Document Support**: PDF, DOCX, and TXT files
- **Arabic Language Optimization**: 
  - Arabic text normalization (diacritics removal, character standardization)
  - Arabic tokenization and processing
  - Specialized Arabic embedding model (Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2)
- **Hybrid Search**: Combines semantic (FAISS) and keyword (BM25) search
- **Legal Document Processing**: 
  - Automatic article detection (المادة patterns)
  - Smart chunking with overlap
  - Legal entity extraction
- **Specialized Query Types**:
  - Insurance branches (فروع التأمين)
  - Legal definitions (تعريفات قانونية)
  - Coverage information (الفئات المشمولة)
  - Deadlines and penalties (المواعيد والغرامات)

## Architecture

```
RAG-App/
├── client/           # Frontend (HTML/JS)
│   ├── index.html   # Main UI
│   └── app.js       # Client-side logic
└── server/          # Backend (FastAPI)
    ├── main.py      # Main application
    ├── requirements.txt
    ├── kb/          # Knowledge base storage
    └── .venv/       # Python virtual environment
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- PowerShell (Windows)

### Quick Start

1. **Clone/Download** the project to `C:\legal2\RAG-App`

2. **Run the setup script** in PowerShell:
```powershell
# Navigate to project directory
cd C:\legal2

# Run the complete setup script
$Root   = 'C:\legal2\RAG-App'
$Server = Join-Path $Root 'server'
$Client = Join-Path $Root 'client'
$Venv   = Join-Path $Server '.venv'

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# Create & prep venv (inside server)
if (-not (Test-Path (Join-Path $Venv 'Scripts\Activate.ps1'))) {
  python -m venv $Venv
}
& "$Venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip

# Install dependencies
pip install -r (Join-Path $Server 'requirements.txt') -q
pip install fastapi "uvicorn[standard]" sentence-transformers faiss-cpu requests python-multipart pypdf -q

# Launch backend
Start-Process powershell -ArgumentList "-NoLogo -NoProfile -ExecutionPolicy Bypass -Command `"cd '$Server'; & '$Venv\Scripts\Activate.ps1'; uvicorn main:app --reload --port 8000`""

# Launch frontend
Start-Process powershell -ArgumentList "-NoLogo -NoProfile -ExecutionPolicy Bypass -Command `"cd '$Client'; python -m http.server 5173`""

Write-Host "`n✅ Backend:  http://localhost:8000/docs"
Write-Host   "✅ Frontend: http://localhost:5173"
```

### Manual Setup

1. **Create virtual environment**:
```bash
cd RAG-App/server
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Start the backend**:
```bash
uvicorn main:app --reload --port 8000
```

4. **Start the frontend** (in another terminal):
```bash
cd ../client
python -m http.server 5173
```

## Usage

### 1. Access the Application
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/docs

### 2. Upload Documents
- Click "أضف إلى الفهرس" (Add to Index)
- Select PDF, DOCX, or TXT files
- The system will:
  - Extract text from documents
  - Split into chunks
  - Generate embeddings
  - Build search indexes

### 3. Ask Questions
- Type questions in Arabic in the text area
- Examples:
  - `ما هي فروع التأمين؟` (What are the insurance branches?)
  - `من هم الأشخاص الخاضعين لأحكام القانون؟` (Who are the people subject to the law?)
  - `ما تعريف العامل؟` (What is the definition of worker?)

### 4. View Results
- The system returns:
  - Direct answer from the knowledge base
  - Supporting context from relevant document chunks
  - Source information (document, page, article)

## API Endpoints

### Health Check
```http
GET /health
```
Returns system status and document count.

### Upload Documents
```http
POST /ingest
Content-Type: multipart/form-data
```
Upload multiple files for indexing.

### Query Knowledge Base
```http
POST /query
Content-Type: application/json

{
  "question": "ما هي فروع التأمين؟",
  "k": 6,
  "temperature": 0.1
}
```

### Reset Knowledge Base
```http
POST /reset
```
Clears all indexed documents and recreates empty indexes.

## Technical Details

### Text Processing Pipeline

1. **Document Parsing**:
   - PDF: PyPDF2 extraction
   - DOCX: python-docx library
   - TXT: UTF-8 decoding

2. **Arabic Normalization**:
   - Remove diacritics (تشكيل)
   - Standardize Alef variants (أ، إ، آ → ا)
   - Convert Arabic digits to ASCII
   - Remove Tatweel (ـ)

3. **Chunking**:
   - Sentence-based splitting
   - Configurable chunk size (default: 520 chars)
   - Overlap for context preservation (default: 120 chars)

4. **Article Detection**:
   - Regex pattern: `المادة\s*\(\s*(\d+)\s*\)`
   - Associates chunks with legal articles

### Search Strategy

**Hybrid Retrieval**:
- **Semantic Search**: FAISS with Arabic embeddings
- **Keyword Search**: BM25 with Arabic tokenization
- **Combined Scoring**: Weighted combination of both approaches

**Intent Detection**:
- Insurance branches: `فروع|تأمين|أنواع`
- Definitions: `تعريف|يقصد|يعني`
- Coverage: `الفئات|الخاضعة|أحكام`
- Deadlines: `موعد|تاريخ|حد أقصى`

### Specialized Extractors

**Insurance Branches Extractor**:
- Detects enumerated lists
- Handles bullet points and numbered items
- Extracts branch names from legal text

**Definition Extractor**:
- Identifies definition patterns
- Extracts formal legal definitions
- Returns structured definition text

## Configuration

### Environment Variables
```python
EMBED_MODEL_NAME = "Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2"
OLLAMA_URL = "http://localhost:11434/api/generate"  # Optional
LLM = "gemma3:4b"  # For advanced features
```

### Chunking Parameters
```python
max_chars = 520      # Maximum chunk size
overlap_chars = 120  # Overlap between chunks
```

### Search Parameters
```python
faiss_top = 30      # Top semantic results
bm25_top = 30       # Top keyword results
k = 6               # Final results returned
```

## Troubleshooting

### Common Issues

1. **Backend not starting**:
   - Check if port 8000 is available
   - Verify Python virtual environment is activated
   - Install missing dependencies

2. **Frontend not loading**:
   - Check if port 5173 is available
   - Verify backend is running on port 8000
   - Check CORS settings

3. **Document upload fails**:
   - Verify file format (PDF/DOCX/TXT)
   - Check file size limits
   - Ensure proper encoding for Arabic text

4. **Search returns no results**:
   - Verify documents are properly indexed
   - Check Arabic text normalization
   - Try different query formulations

### Error Messages

- `الخادم غير متصل؟ افتح 8000`: Backend not accessible
- `فشل الرفع`: File upload failed
- `لا أجد نصا صريحا`: No relevant text found in knowledge base

## Performance

### Recommended Specifications
- **RAM**: 4GB+ (embedding models are memory-intensive)
- **Storage**: 1GB+ for indexes and documents
- **CPU**: Multi-core recommended for faster processing

### Optimization Tips
1. Use smaller chunk sizes for precise answers
2. Increase overlap for better context
3. Filter documents by relevance before indexing
4. Regular index cleanup for better performance

## Contributing

### Code Structure
- `main.py`: Core application logic
- Arabic processing functions: `normalize_ar()`, `tokens_ar()`
- Intent detection: `looks_like_*()` functions
- Extractors: `_extract_*()` functions
- API routes: FastAPI endpoints

### Adding New Features
1. Add intent detection function
2. Implement specialized extractor
3. Update query routing logic
4. Test with Arabic legal documents

## License

This project is designed for Arabic legal document processing and research purposes.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Verify your setup against the installation guide
3. Test with the provided examples
4. Check browser console for frontend errors
5. Review backend logs for detailed error messages
