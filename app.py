"""
FinDoc AI — FastAPI backend.

Endpoints:
  GET  /            -> website (static/index.html)
  GET  /health      -> server zinda hai ya nahi
  GET  /samples     -> ready sample documents ki list
  POST /upload      -> PDF upload, index banao, doc_id do
  POST /samples/{name} -> sample document load karo
  POST /ask         -> {doc_id, question} -> jawab + page proof
  POST /compare     -> {doc_id_a, doc_id_b} -> metrics side-by-side + % farak
  POST /compare/ask -> ek sawaal, dono documents se jawab + dono ke proof

Documents abhi memory me rehte hain. Database Hissa 3 me.
Run: uvicorn app:app --reload --port 8000
"""

import time
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

import rag

BASE = Path(__file__).parent
SAMPLES_DIR = BASE / "samples"

app = FastAPI(title="FinDoc AI")
DOCUMENTS: dict[str, dict] = {}


def index_document(name: str, pdf_bytes: bytes) -> dict:
    """PDF ko padho, tukde karo, vectors banao, memory me rakho."""
    pages = rag.extract_pages(pdf_bytes)
    chunks = rag.chunk_pages(pages)
    if not chunks:
        raise HTTPException(400, "PDF me padhne layak text nahi mila. "
                                 "Scanned image PDF abhi support nahi hai.")
    embedder = rag.Embedder()
    doc_id = uuid.uuid4().hex[:10]
    metrics = rag.extract_metrics(pages)  # Hissa 2: table se numbers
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


@app.post("/samples/{name}")
def load_sample(name: str):
    path = SAMPLES_DIR / name
    if not path.is_file() or path.parent != SAMPLES_DIR:
        raise HTTPException(404, "Sample nahi mila.")
    return index_document(path.name, path.read_bytes())


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Sirf PDF upload karo.")
    return index_document(file.filename, await file.read())


class AskRequest(BaseModel):
    doc_id: str
    question: str


@app.post("/ask")
def ask(req: AskRequest):
    doc = DOCUMENTS.get(req.doc_id)
    if not doc:
        raise HTTPException(404, "Document pehle upload ya sample se load karo.")
    if not req.question.strip():
        raise HTTPException(400, "Sawaal khaali hai.")
    start = time.perf_counter()
    result = rag.answer_question(doc, req.question)
    result["response_ms"] = round((time.perf_counter() - start) * 1000)
    return result


class CompareRequest(BaseModel):
    doc_id_a: str
    doc_id_b: str


class CompareAskRequest(CompareRequest):
    question: str


def _get_doc(doc_id: str) -> dict:
    doc = DOCUMENTS.get(doc_id)
    if not doc:
        raise HTTPException(404, "Document pehle upload ya sample se load karo.")
    return doc


@app.post("/compare")
def compare(req: CompareRequest):
    """Do documents ke table metrics side-by-side, % farak ke saath."""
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
    """Ek sawaal poochho, jawab dono documents se, dono ke proof ke saath."""
    doc_a, doc_b = _get_doc(req.doc_id_a), _get_doc(req.doc_id_b)
    if not req.question.strip():
        raise HTTPException(400, "Sawaal khaali hai.")
    start = time.perf_counter()
    result = rag.answer_compare(doc_a, doc_b, req.question)
    result["response_ms"] = round((time.perf_counter() - start) * 1000)
    return result
