

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Tuple
import io, re, os, json, requests

from sentence_transformers import SentenceTransformer
import faiss
from PyPDF2 import PdfReader

try:
    from docx import Document
    HAS_DOCX = True
except:
    HAS_DOCX = False

EMBED_MODEL_NAME = "Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2"
OLLAMA_URL = "http://localhost:11434/api/generate"
LLM = "gemma3:4b"

SAVE_DIR = "kb"
SPLIT_FAISS = os.path.join(SAVE_DIR, "split.index")
SPLIT_STORE = os.path.join(SAVE_DIR, "split.jsonl")
TOKEN_FAISS = os.path.join(SAVE_DIR, "token.index")
TOKEN_STORE = os.path.join(SAVE_DIR, "token.jsonl")
os.makedirs(SAVE_DIR, exist_ok=True)

app = FastAPI(title="Arabic RAG — Legal")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

DIGMAP = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
AR_DELIM = r"[^\w\u0600-\u06FF\u0660-\u0669\u06F0-\u06F9]+"

def normalize_ar(s: str) -> str:
    if not s: return ""
    s = re.sub(r"[\u0610-\u061A\u064B-\u065F\u06D6-\u06ED\u0640]", "", s)
    s = s.replace("أ","ا").replace("إ","ا").replace("آ","ا").replace("ى","ي")
    s = s.translate(DIGMAP)
    return re.sub(r"\s+", " ", s).strip()

def sentences(text: str) -> List[str]:
    return [t.strip() for t in re.split(r"(?:\n{2,}|[\.!\?؟؛]+)\s*", text) if t.strip()]

def tokens_ar(s: str) -> List[str]:
    return [t for t in re.split(AR_DELIM, normalize_ar(s)) if t]

def chunk_splitter(text: str, max_chars=520, overlap=140) -> List[str]:
    sents, out, cur = sentences(text), [], ""
    for s in sents:
        if len(cur) + len(s) + 1 <= max_chars:
            cur = (cur + " " + s).strip()
        else:
            if cur: out.append(cur)
            cur = (cur[-overlap:] + " " + s).strip() if cur else s[:max_chars]
    if cur: out.append(cur)
    return out

def chunk_token(text: str, tok_window=400, tok_overlap=80) -> List[str]:
    toks = tokens_ar(text)
    if not toks: return []
    out, i, n = [], 0, len(toks)
    while i < n:
        j = min(n, i + tok_window)
        out.append(" ".join(toks[i:j]))
        i = j - tok_overlap if j < n else j
    return out

def chunk_by_article(text: str) -> List[str]:
    parts = re.split(r"(المادة\s*\(\d+\))", text)
    if not parts or len(parts) < 2:
        return [text]
    chunks = []
    for i in range(1, len(parts), 2):
        title = parts[i].strip()
        body = parts[i+1].strip() if i+1 < len(parts) else ""
        chunks.append(f"{title}\n{body}")
    return chunks

def pdf_to_pages(b: bytes) -> List[Dict]:
    try:
        import fitz
        out = []
        doc = fitz.open(stream=b, filetype="pdf")
        for i, page in enumerate(doc, start=1):
            t = page.get_text("text") or ""
            t = re.sub(r"[ \t]+", " ", t).strip()
            out.append({"page": i, "text": t})
        if any(p["text"] for p in out): return out
    except: pass

    try:
        from pdfminer.high_level import extract_pages
        from pdfminer.layout import LTTextContainer
        out = []
        for i, layout in enumerate(extract_pages(io.BytesIO(b)), start=1):
            buf = [el.get_text() for el in layout if isinstance(el, LTTextContainer)]
            t = re.sub(r"[ \t]+", " ", "".join(buf)).strip()
            out.append({"page": i, "text": t})
        if any(p["text"] for p in out): return out
    except: pass

    r = PdfReader(io.BytesIO(b))
    return [{"page": i+1, "text": (p.extract_text() or "").strip()} for i, p in enumerate(r.pages)]

def docx_to_text(b: bytes) -> str:
    if not HAS_DOCX:
        raise HTTPException(status_code=400, detail="DOCX not supported.")
    doc = Document(io.BytesIO(b))
    return "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())

model = SentenceTransformer(EMBED_MODEL_NAME)
dim = model.get_sentence_embedding_dimension()

index_split = faiss.IndexFlatIP(dim)
index_token = faiss.IndexFlatIP(dim)
store_split, store_token = [], []

def emb(texts: List[str]):
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

def add_to_index(chunks: List[str], metas: List[Dict], method: str) -> int:
    if not chunks: return 0
    e = emb(chunks)
    if method == "split":
        index_split.add(e)
        start = len(store_split)
        for i, (c, m) in enumerate(zip(chunks, metas)):
            store_split.append({"id": start+i, "text": c, "meta": m})
    else:
        index_token.add(e)
        start = len(store_token)
        for i, (c, m) in enumerate(zip(chunks, metas)):
            store_token.append({"id": start+i, "text": c, "meta": m})
    return len(chunks)
def kb_save() -> Dict:
    faiss.write_index(index_split, SPLIT_FAISS)
    faiss.write_index(index_token, TOKEN_FAISS)
    with open(SPLIT_STORE, "w", encoding="utf-8") as f:
        for rec in store_split:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    with open(TOKEN_STORE, "w", encoding="utf-8") as f:
        for rec in store_token:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"ok": True, "split": len(store_split), "token": len(store_token)}

def kb_load() -> Dict:
    global index_split, index_token, store_split, store_token
    if os.path.exists(SPLIT_FAISS):
        index_split = faiss.read_index(SPLIT_FAISS)
    if os.path.exists(TOKEN_FAISS):
        index_token = faiss.read_index(TOKEN_FAISS)
    if os.path.exists(SPLIT_STORE):
        with open(SPLIT_STORE, encoding="utf-8") as f:
            store_split = [json.loads(line) for line in f]
    if os.path.exists(TOKEN_STORE):
        with open(TOKEN_STORE, encoding="utf-8") as f:
            store_token = [json.loads(line) for line in f]
    return {
        "ok": True,
        "split": len(store_split),
        "token": len(store_token),
        "split_index": int(index_split.ntotal),
        "token_index": int(index_token.ntotal),
    }

try: kb_load()
except: pass

class Q(BaseModel):
    question: str
    k: int = 6
    temperature: float = 0.1

def choose_store_index(method: str) -> Tuple[List[Dict], faiss.IndexFlatIP]:
    return (store_token, index_token) if method == "token" else (store_split, index_split)

def retrieve(question: str, method: str, k: int = 6) -> List[Dict]:
    store, index = choose_store_index(method)
    if not store or index.ntotal == 0:
        return []
    qv = emb([question])
    D, I = index.search(qv, min(k, index.ntotal))
    return [store[int(idx)] for idx in I[0] if 0 <= idx < len(store)]

def rerank_simple(question: str, ctxs: List[dict]) -> List[dict]:
    qn = normalize_ar(question).split()
    seen = set()
    scored = []

    for c in ctxs:
        key = (c["meta"].get("source"), c["meta"].get("page"))
        if key in seen:
            continue
        seen.add(key)
        text_norm = normalize_ar(c["text"])

        score = sum(1 for w in qn if w and w in text_norm)

        if "المادة" in c["text"]:
            score += 3 
        scored.append((score, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored]


def build_prompt_ar(question: str, contexts: List[Dict]) -> str:
    ctx_txt = "\n\n".join(
        f"[{c['meta'].get('source','?')} | ص {c['meta'].get('page','?')}] {c['text'][:900]}"
        for c in contexts
    )
    return f"""أنت مساعد قانوني يعمل محليًا. أجب بإيجاز (٣–٦ أسطر) اعتمادًا فقط على المقاطع أدناه.
اذكر المادة/الصفحة إن ظهرت. إذا لا يوجد نص صريح فقل ذلك بوضوح.

السؤال:
{question}

السياق:
{ctx_txt}

الإجابة:"""

def ask_ollama(prompt: str, model_name: str = LLM, temperature: float = 0.1, num_ctx: int = 4096) -> str:
    r = requests.post(
        OLLAMA_URL,
        json={"model": model_name, "prompt": prompt, "options": {"temperature": temperature, "num_ctx": num_ctx}, "stream": False},
        timeout=120,
    )
    r.raise_for_status()
    return r.json().get("response", "").strip()

@app.get("/health")
def health():
    return {
        "ok": True,
        "split_docs": len(store_split),
        "token_docs": len(store_token),
        "split_index": int(index_split.ntotal),
        "token_index": int(index_token.ntotal),
        "model": EMBED_MODEL_NAME,
        "llm": LLM,
    }

@app.post("/reset")
def reset(wipe_disk: bool = False):
    global index_split, index_token, store_split, store_token
    index_split = faiss.IndexFlatIP(dim)
    index_token = faiss.IndexFlatIP(dim)
    store_split, store_token = [], []
    if wipe_disk:
        for p in (SPLIT_FAISS, TOKEN_FAISS, SPLIT_STORE, TOKEN_STORE):
            try:
                if os.path.exists(p): os.remove(p)
            except: pass
    return {"ok": True, "wiped": wipe_disk}

@app.post("/ingest")
async def ingest(files: List[UploadFile] = File(...), method: str = Query("split", description="split|token|both")):
    if method not in ("split", "token", "both"):
        raise HTTPException(status_code=400, detail="method must be split|token|both")
    total_added = {"split": 0, "token": 0}
    for f in files:
        b = await f.read()
        name = f.filename or "uploaded"
        lower = name.lower()

        if lower.endswith(".pdf"):
            pages = pdf_to_pages(b)
            src = name
        elif lower.endswith(".docx"):
            text = docx_to_text(b)
            pages = [{"page": None, "text": text}]
            src = name
        elif lower.endswith(".txt"):
            text = b.decode("utf-8", "ignore")
            pages = [{"page": None, "text": text}]
            src = name
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file: {name}")

        for page in pages:
            text = page["text"]
            if not text: continue

            def add(which: str):
                chunks = chunk_by_article(text)
                if not chunks or all(not c.strip() for c in chunks):
                        chunks = chunk_splitter(text) if which == "split" else chunk_token(text)
                metas = [{"source": src, "page": page["page"]} for _ in chunks]
                total_added[which] += add_to_index(chunks, metas, which)

            if method in ("split", "both"): add("split")
            if method in ("token", "both"): add("token")

    return {
        "added": total_added["split"] + total_added["token"],
        "added_split": total_added["split"],
        "added_token": total_added["token"],
        "method": method
    }

@app.post("/query")
def query(q: Q, method: str = Query("split", description="split|token")):
    if method not in ("split", "token"):
        raise HTTPException(status_code=400, detail="method must be split|token")
    ctxs = retrieve(q.question, method, q.k)
    if not ctxs:
        return {"answer": "لا توجد بيانات بعد. قم بتحميل ملفات أولاً.", "contexts": []}
    ctxs = rerank_simple(q.question, ctxs)[:q.k]
    prompt = build_prompt_ar(q.question, ctxs)
    answer = ask_ollama(prompt, LLM, q.temperature)
    return {"answer": answer, "contexts": ctxs}

@app.post("/compare")
def compare(cq: Q):
    a = retrieve(cq.question, "split", cq.k)
    b = retrieve(cq.question, "token", cq.k)
    return {
        "question": cq.question,
        "split_first": a[0]["text"][:500] if a else "",
        "token_first": b[0]["text"][:500] if b else "",
        "split_sources": [c["meta"] for c in a],
        "token_sources": [c["meta"] for c in b],
    }

@app.post("/kb/save")
def api_kb_save():
    return kb_save()

@app.post("/kb/load")
def api_kb_load():
    return kb_load()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
