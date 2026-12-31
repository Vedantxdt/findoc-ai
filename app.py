"""
FinDoc AI — FastAPI backend.

Endpoints:
  GET  /            -> website (static/index.html)
  GET  /health      -> health check
  GET  /samples     -> list of ready sample documents
  POST /upload      -> upload a PDF, index it, return doc_id
  POST /load-sample/{name} -> load a sample document
  (note: not /samples/{name} — Vercel treats samples/*.pdf as static
   files and blocks the route with a 405)
  POST /ask         -> {doc_id, question} -> answer + page proof
  POST /compare     -> {doc_id_a, doc_id_b} -> metrics side by side + % change
  POST /compare/ask -> one question, answers + proof from both documents

Documents live in memory; on serverless (Vercel) a sample is
re-indexed from its doc_id, uploads reload best-effort from /tmp.
Run: uvicorn app:app --reload --port 8000
"""

import hashlib
import json
import time
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

import rag

BASE = Path(__file__).parent
SAMPLES_DIR = BASE / "samples"
UPLOAD_DIR = Path("/tmp/findoc-uploads")

app = FastAPI(title="FinDoc AI")
DOCUMENTS: dict[str, dict] = {}


def index_document(name: str, pdf_bytes: bytes, doc_id: str) -> dict:
    """Read the PDF, chunk it, build vectors, keep it in memory.
    doc_id is passed in and deterministic (sample name / upload hash)
    because on Vercel serverless each request may hit a fresh instance
    with empty memory. A deterministic id lets us re-index the document
    and still answer (see _get_doc below)."""
    pages = rag.extract_pages(pdf_bytes)
    chunks = rag.chunk_pages(pages)
    if not chunks:
        raise HTTPException(400, "No readable text found in this PDF. "
                                 "Scanned image PDFs are not supported yet.")
    embedder = rag.Embedder()
    metrics = rag.extract_metrics(pages)  # table metrics for compare
    DOCUMENTS[doc_id] = {
        "name": name,
        "pages": len(pages),
        "chunks": chunks,
        "embedder": embedder,
        "vectors": embedder.fit_transform([c["text"] for c in chunks]),
        "metrics": metrics,
    }
    return {"doc_id": doc_id, "name": name, "pages": len(pages),
            "chunks": len(chunks), "search_mode": embedder.mode,
            "metrics_found": sorted(metrics)}


@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "documents_loaded": len(DOCUMENTS)}


SAMPLE_LABELS = {
    "annual-report-sample.pdf": "Annual Report FY 2025-26",
    "annual-report-fy25-sample.pdf": "Annual Report FY 2024-25",
    "gst-notice-sample.pdf": "GST Notice",
    "tds-circular-sample.pdf": "TDS Circular",
}


@app.get("/samples")
def samples():
    files = sorted(SAMPLES_DIR.glob("*-sample.pdf"))
    return {"samples": [{"name": f.name,
                         "label": SAMPLE_LABELS.get(
                             f.name,
                             f.stem.replace("-sample", "").replace("-", " ").title())}
                        for f in files]}


@app.post("/load-sample/{name}")
def load_sample(name: str):
    path = SAMPLES_DIR / name
    if not path.is_file() or path.parent != SAMPLES_DIR:
        raise HTTPException(404, "Sample not found.")
    return index_document(path.name, path.read_bytes(),
                          doc_id=f"sample:{path.name}")


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")
    pdf_bytes = await file.read()
    digest = hashlib.sha256(pdf_bytes).hexdigest()[:16]
    # Keep a copy in /tmp: if this serverless instance survives, the
    # next request (the question) re-indexes from there. No guarantee —
    # a different instance means the user uploads again.
    try:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (UPLOAD_DIR / f"{digest}.pdf").write_bytes(pdf_bytes)
        (UPLOAD_DIR / f"{digest}.json").write_text(
            json.dumps({"name": file.filename}))
    except OSError:
        pass
    return index_document(file.filename, pdf_bytes,
                          doc_id=f"upload:{digest}")


def _get_doc(doc_id: str) -> dict:
    """Return from memory if present. Otherwise (fresh serverless
    instance) re-index from the doc_id — samples live in the repo,
    uploads in /tmp. If neither is found, a clear 404."""
    doc = DOCUMENTS.get(doc_id)
    if doc:
        return doc
    if doc_id.startswith("sample:"):
        path = SAMPLES_DIR / doc_id.removeprefix("sample:")
        if path.is_file() and path.parent == SAMPLES_DIR:
            index_document(path.name, path.read_bytes(), doc_id=doc_id)
            return DOCUMENTS[doc_id]
    if doc_id.startswith("upload:"):
        digest = doc_id.removeprefix("upload:")
        pdf_path = UPLOAD_DIR / f"{digest}.pdf"
        meta_path = UPLOAD_DIR / f"{digest}.json"
        if pdf_path.is_file():
            name = (json.loads(meta_path.read_text())["name"]
                    if meta_path.is_file() else f"{digest}.pdf")
            index_document(name, pdf_path.read_bytes(), doc_id=doc_id)
            return DOCUMENTS[doc_id]
    raise HTTPException(404, "Upload a document or load a sample first. "
                             "(The server may have restarted — please upload again.)")


class AskRequest(BaseModel):
    doc_id: str
    question: str


@app.post("/ask")
def ask(req: AskRequest):
    doc = _get_doc(req.doc_id)
    if not req.question.strip():
        raise HTTPException(400, "Question is empty.")
    start = time.perf_counter()
    result = rag.answer_question(doc, req.question)
    result["response_ms"] = round((time.perf_counter() - start) * 1000)
    return result


class CompareRequest(BaseModel):
    doc_id_a: str
    doc_id_b: str


class CompareAskRequest(CompareRequest):
    question: str


@app.post("/compare")
def compare(req: CompareRequest):
    """Table metrics of two documents side by side, with % change."""
    doc_a, doc_b = _get_doc(req.doc_id_a), _get_doc(req.doc_id_b)
    start = time.perf_counter()
    rows = rag.compare_documents(doc_a, doc_b)
    return {
        "a": {"name": doc_a["name"], "pages": doc_a["pages"]},
        "b": {"name": doc_b["name"], "pages": doc_b["pages"]},
        "rows": rows,
        "response_ms": round((time.perf_counter() - start) * 1000),
    }


@app.post("/compare/ask")
def compare_ask(req: CompareAskRequest):
    """One question, answers from both documents, proof from both."""
    doc_a, doc_b = _get_doc(req.doc_id_a), _get_doc(req.doc_id_b)
    if not req.question.strip():
        raise HTTPException(400, "Question is empty.")
    start = time.perf_counter()
    result = rag.answer_compare(doc_a, doc_b, req.question)
    result["response_ms"] = round((time.perf_counter() - start) * 1000)
    return result
