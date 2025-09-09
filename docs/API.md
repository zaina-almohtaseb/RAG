# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
No authentication required for local development.

## Endpoints

### 1. Health Check

**GET** `/health`

Check the system status and get basic statistics.

**Response:**
```json
{
  "docs": 42,
  "index_size": 42
}
```

**Fields:**
- `docs`: Number of documents in the knowledge base
- `index_size`: Number of indexed chunks

---

### 2. Upload Documents

**POST** `/ingest`

Upload one or more documents to be indexed in the knowledge base.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File upload with field name `files`

**Supported formats:**
- PDF (`.pdf`)
- Microsoft Word (`.docx`) 
- Plain text (`.txt`)

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/ingest" \
  -F "files=@document1.pdf" \
  -F "files=@document2.docx"
```

**Response:**
```json
{
  "added": 15,
  "warnings": []
}
```

**Fields:**
- `added`: Number of text chunks successfully indexed
- `warnings`: Array of warning messages for any processing issues

**Error Response:**
```json
{
  "detail": "Error message here"
}
```

---

### 3. Query Knowledge Base

**POST** `/query`

Submit a question to search the knowledge base and get an answer.

**Request:**
```json
{
  "question": "ما هي فروع التأمين الاجتماعي؟",
  "k": 6,
  "temperature": 0.1
}
```

**Fields:**
- `question` (required): The question in Arabic
- `k` (optional): Number of context chunks to return (default: 8)
- `temperature` (optional): Not currently used (default: 0.1)

**Response:**
```json
{
  "answer": "تأمين إصابات العمل، تأمين الشيخوخة والعجز والوفاة، تأمين الأمومة",
  "contexts": [
    {
      "id": 5,
      "text": "المادة (٣) يشمل نظام الضمان الاجتماعي الفروع التالية: أ- تأمين إصابات العمل...",
      "meta": {
        "source": "social_security_law.pdf",
        "page": 2,
        "article": "3"
      }
    }
  ]
}
```

**Response Fields:**
- `answer`: Direct answer extracted from the knowledge base
- `contexts`: Array of relevant text chunks that support the answer

**Context Object:**
- `id`: Unique identifier for the chunk
- `text`: The actual text content (truncated for display)
- `meta.source`: Source document filename
- `meta.page`: Page number (if available)
- `meta.article`: Legal article number (if detected)

---

### 4. Reset Knowledge Base

**POST** `/reset`

Clear all indexed documents and reset the knowledge base.

**Request:** Empty body

**Response:**
```json
{
  "ok": true
}
```

---

## Query Types and Examples

### Insurance Branches (فروع التأمين)

**Detected patterns:**
- `فروع`، `تأمين`، `أنواع`
- `الضمان الاجتماعي`

**Example questions:**
```json
{"question": "ما هي فروع التأمين؟"}
{"question": "أنواع التأمينات المشمولة في القانون"}
{"question": "ما الفروع التي يشملها نظام الضمان الاجتماعي؟"}
```

### Legal Definitions (التعريفات القانونية)

**Detected patterns:**
- `تعريف`، `يقصد`، `يعني`
- `ما تعريف`

**Example questions:**
```json
{"question": "ما تعريف العامل؟"}
{"question": "يقصد بالمنشأة"}
{"question": "تعريف صاحب العمل في القانون"}
```

### Coverage Information (الفئات المشمولة)

**Detected patterns:**
- `الفئات`، `الأشخاص`، `العاملين`
- `الخاضعة`، `أحكام القانون`

**Example questions:**
```json
{"question": "من هم الأشخاص الخاضعين لأحكام القانون؟"}
{"question": "الفئات المشمولة بالضمان الاجتماعي"}
{"question": "العاملين الخاضعين للقانون"}
```

### Deadlines and Penalties (المواعيد والغرامات)

**Detected patterns:**
- `موعد`، `تاريخ`، `حد أقصى`
- `فائدة`، `غرامة`، `تأخير`

**Example questions:**
```json
{"question": "ما آخر موعد لتوريد الاشتراكات؟"}
{"question": "غرامات التأخير في السداد"}
{"question": "فوائد التأخير على الاشتراكات"}
```

---

## Error Handling

### HTTP Status Codes

- `200`: Success
- `400`: Bad Request (invalid input)
- `422`: Validation Error (missing required fields)
- `500`: Internal Server Error

### Common Error Responses

**File Upload Errors:**
```json
{
  "detail": "Unsupported file type: .xlsx"
}
```

**Query Errors:**
```json
{
  "detail": "Question field is required"
}
```

**System Errors:**
```json
{
  "detail": "Failed to process document: [specific error]"
}
```

---

## Response Time Expectations

- **Health check**: < 100ms
- **Document upload**: 1-10 seconds (depending on file size)
- **Query**: 200-1000ms (depending on knowledge base size)
- **Reset**: < 500ms

---

## Rate Limiting

No rate limiting is currently implemented for local development. For production deployment, consider implementing rate limiting based on your requirements.

---

## CORS Configuration

The API is configured to allow all origins (`*`) for development. For production, update the CORS settings in `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Specify allowed origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```
