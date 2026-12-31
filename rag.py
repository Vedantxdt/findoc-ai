"""
FinDoc AI — RAG core.

Pipeline:
  PDF -> page-wise text -> chunks -> vectors (TF-IDF)
  Question -> vector -> closest chunks (cosine similarity)
  -> answer from those chunks + page-number proof. No proof, no answer.
"""

import io
import json
import math
import os
import re
import urllib.request
from collections import Counter

from pypdf import PdfReader

# Below this similarity the answer is treated as not found.
# Saying so clearly beats guessing. This guard is the core of the project.
CONFIDENCE_THRESHOLD = 0.10
TOP_K = 4

# Small finance dictionary so Hindi / Hinglish questions match English
# documents. A Hindi word in the question adds its English equivalent
# to the query.
HINDI_TO_ENGLISH = {
    "आय": "revenue income", "कमाई": "revenue income", "बिक्री": "sales revenue",
    "मुनाफा": "profit", "लाभ": "profit", "नुकसान": "loss", "घाटा": "loss",
    "खर्च": "expense cost", "लागत": "cost expense", "कर": "tax",
    "टैक्स": "tax", "जुर्माना": "penalty", "ब्याज": "interest",
    "कर्ज": "debt loan borrowing", "ऋण": "loan debt", "जोखिम": "risk",
    "खतरा": "risk", "नोटिस": "notice", "तारीख": "date due",
    "अंतिम": "last due date", "जमा": "deposit payment paid",
    "भुगतान": "payment paid", "कटौती": "deduction tds",
    "वापसी": "refund", "रिफंड": "refund", "साल": "year annual",
    "वर्ष": "year annual", "बढ़ा": "growth increased", "बढ़ी": "growth increased",
    "घटा": "decline decreased", "कितना": "how much amount", "कितनी": "how much amount",
    "कंपनी": "company", "निवेश": "investment", "शेयर": "share equity",
    "munafa": "profit", "kamai": "revenue income", "kharcha": "expense cost",
    "karz": "debt loan", "jokhim": "risk", "jurmana": "penalty",
    "kitna": "how much amount", "kitni": "how much amount", "badha": "growth increased",
    "ghata": "loss decline", "bhugtan": "payment paid", "katauti": "deduction tds",
    "aakhri": "last due date", "tareekh": "date due",
    # Compare mode + more finance/tax terms
    "तुलना": "compare comparison", "फर्क": "difference change compare",
    "बढ़ोतरी": "growth increase increased", "गिरावट": "decline decrease decreased",
    "मार्जिन": "margin", "नकद": "cash", "बैंक": "bank balance",
    "संपत्ति": "assets", "देनदारी": "liability liabilities debt",
    "पूंजी": "capital equity", "लाभांश": "dividend",
    "कर्मचारी": "employee employed people", "निर्यात": "export",
    "आयात": "import", "उत्पादन": "production manufacturing",
    "मांग": "demand", "कीमत": "price cost", "दर": "rate percent",
    "प्रतिशत": "percent percentage", "तिमाही": "quarter quarterly",
    "वित्तीय": "financial finance", "रिपोर्ट": "report annual",
    "सुनवाई": "hearing", "जवाब": "reply response",
    "दस्तावेज": "document documents", "धारा": "section",
    "नियम": "rule rules circular", "छूट": "exemption exempt",
    "सीमा": "limit threshold", "पंजीकरण": "registration registered",
    "बकाया": "outstanding dues payable", "वसूली": "recovery recover",
    "लेखा": "audit accounts accounting", "चालान": "challan payment",
    "रिटर्न": "return filing returns", "ग्राहक": "customer customers",
    "कच्चा": "raw material", "माल": "material goods",
    "tulna": "compare comparison", "farak": "difference change compare",
    "badhotri": "growth increase increased", "girawat": "decline decrease decreased",
    "margin": "margin percent", "nakad": "cash", "sampatti": "assets",
    "denaari": "liability debt", "punji": "capital equity",
    "labhansh": "dividend", "karmchari": "employee employed",
    "niryaat": "export", "aayaat": "import", "keemat": "price cost",
    "pratishat": "percent percentage", "timahi": "quarter quarterly",
    "vittiya": "financial finance", "sunwai": "hearing",
    "jawab": "reply response", "dastavej": "document documents",
    "dhara": "section", "niyam": "rule circular", "chhoot": "exemption",
    "seema": "limit threshold", "panjikaran": "registration",
    "bakaya": "outstanding dues", "vasooli": "recovery recover",
    "lekha": "audit accounts", "grahak": "customer customers",
    "dono": "both compare", "saal": "year annual",
}


def extract_pages(pdf_bytes: bytes) -> list[str]:
    """Extract text page by page (page numbers are the proof)."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    return [(page.extract_text() or "").strip() for page in reader.pages]


def chunk_pages(pages: list[str], chunk_size: int = 700, overlap: int = 120) -> list[dict]:
    """
    Split each page into chunks. Overlap keeps a line cut across two
    chunks from being missed by search.
    Every chunk keeps its page number = proof.
    """
    chunks = []
    for page_no, text in enumerate(pages, start=1):
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            continue
        start = 0
        while start < len(text):
            piece = text[start:start + chunk_size].strip()
            if len(piece) > 40:
                chunks.append({"page": page_no, "text": piece})
            start += chunk_size - overlap
    return chunks


_STOP = {"the", "and", "for", "was", "were", "are", "with", "that", "this",
         "from", "what", "how", "much", "many", "does", "did", "per"}


def _stem(word: str) -> str:
    for suffix in ("ing", "edly", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[:-len(suffix)]
            break
    # employees -> employee, employed -> employ: drop a trailing "e"
    # so both share one stem.
    if word.endswith("e") and len(word) >= 5:
        word = word[:-1]
    return word


def _stem_tokens(text: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[a-z]{3,}", text.lower())
            if w not in _STOP]


def _ngrams(tokens: list[str]) -> list[str]:
    """Single words only (unigrams). The earlier scikit-learn setup
    ignored ngram_range with a callable analyzer, so unigrams were what
    actually ran. Keeping that keeps scores and eval results unchanged."""
    return tokens


class Tfidf:
    """
    Pure-Python TF-IDF (scikit-learn + NumPy are too heavy for Vercel
    serverless, so this is hand-written).
    Same formula as scikit-learn's default:
      idf = log((1 + total_docs) / (1 + docs_containing_term)) + 1
      vector = term_count x idf, then L2-normalized.
    Vectors are sparse dicts {term_index: value}; zeros are never
    stored, so NumPy is not needed.
    """

    def __init__(self):
        self.vocab: dict[str, int] = {}
        self.idf: list[float] = []

    def _vectorize(self, text: str) -> dict[int, float]:
        counts = Counter(_ngrams(_stem_tokens(text)))
        vec = {self.vocab[term]: count * self.idf[self.vocab[term]]
               for term, count in counts.items() if term in self.vocab}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm:
            vec = {i: v / norm for i, v in vec.items()}
        return vec

    def fit_transform(self, texts: list[str]) -> list[dict[int, float]]:
        docs = [_ngrams(_stem_tokens(t)) for t in texts]
        doc_freq = Counter()
        for terms in docs:
            doc_freq.update(set(terms))
        # Fixed vocabulary order so results are deterministic.
        self.vocab = {term: i for i, term in enumerate(sorted(doc_freq))}
        n = len(texts)
        self.idf = [0.0] * len(self.vocab)
        for term, i in self.vocab.items():
            self.idf[i] = math.log((1 + n) / (1 + doc_freq[term])) + 1.0
        return [self._vectorize(t) for t in texts]

    def transform(self, text: str) -> dict[int, float]:
        return self._vectorize(text)


class Embedder:
    """Turns text into TF-IDF vectors. No API key, no heavy library."""

    def __init__(self):
        self.mode = "tfidf"
        self.vectorizer = Tfidf()

    def fit_transform(self, texts: list[str]) -> list[dict[int, float]]:
        # Light stemming in _stem_tokens: employees/employed and
        # recommended/recommends count as one word, otherwise the right
        # chunk may not match at all.
        return self.vectorizer.fit_transform(texts)

    def transform(self, text: str) -> dict[int, float]:
        return self.vectorizer.transform(text)


def expand_query(question: str) -> str:
    """Add English equivalents of Hindi/Hinglish words to the query."""
    extra = []
    for word, english in HINDI_TO_ENGLISH.items():
        if word.isascii():
            # Match whole Hinglish words ("dar" must not hit "dark")
            if re.search(rf"\b{re.escape(word)}\b", question.lower()):
                extra.append(english)
        elif word in question:  # substring is enough for Devanagari
            extra.append(english)
    return question + " " + " ".join(extra)


def _cosine(a: dict[int, float], b: dict[int, float]) -> float:
    """Cosine similarity between two vectors (0 to 1).
    Vectors are already L2-normalized; the full formula is kept so an
    empty vector never yields a wrong score."""
    if not a or not b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(value * b.get(i, 0.0) for i, value in a.items())
    denom = (math.sqrt(sum(v * v for v in a.values()))
             * math.sqrt(sum(v * v for v in b.values()))) + 1e-9
    return dot / denom


def search(doc: dict, question: str) -> list[dict]:
    """Chunks closest to the question, by cosine similarity."""
    q_vec = doc["embedder"].transform(expand_query(question))
    scored = sorted(
        (( _cosine(vec, q_vec), i) for i, vec in enumerate(doc["vectors"])),
        reverse=True,
    )
    return [{**doc["chunks"][i], "score": float(score)}
            for score, i in scored[:TOP_K]]


def best_sentences(chunks: list[dict], question: str, limit: int = 3) -> list[str]:
    """Pick the lines in top chunks with the most question words."""
    # Generic words (year/company/compare) appear in every line;
    # counting them pushes wrong lines up. Count content words only.
    generic = {"year", "annual", "company", "both", "compare", "comparison",
               "what", "how", "much", "many", "amount", "the", "was", "were",
               "dono", "saal", "kitna", "kitni", "tha", "thi", "hai"}
    words = {_stem(w) for w in re.findall(r"[a-z]{3,}",
                                          expand_query(question).lower())
             if w not in generic}
    scored = []
    for chunk in chunks:
        for sentence in re.split(r"(?<=[.!?])\s+", chunk["text"]):
            sentence = sentence.strip()
            if len(sentence) < 25:
                continue
            sent_stems = {_stem(w) for w in
                          re.findall(r"[a-z]{3,}", sentence.lower())}
            hits = sum(1 for w in words if w in sent_stems)
            # For "how much" questions, prefer lines containing numbers.
            if re.search(r"kitna|kitni|how much|how many|कितना|कितनी",
                         question.lower()) and re.search(r"\d", sentence):
                hits += 1
            scored.append((hits, chunk["score"], sentence))
    scored.sort(reverse=True)
    picked, seen = [], set()
    for hits, _, sentence in scored:
        if hits == 0 or sentence in seen:
            continue
        seen.add(sentence)
        picked.append(sentence)
        if len(picked) == limit:
            break
    return picked


def llm_answer(question: str, chunks: list[dict]) -> str | None:
    """
    With an API key, let an LLM phrase the answer; otherwise None
    (extractive answer is used). The demo works fully without a key.
    """
    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in chunks)
    prompt = (
        "Answer ONLY from the document excerpts below. Cite page numbers like (Page 2). "
        "If the answer is not in the excerpts, say you don't know. "
        f"Answer in the same language as the question.\n\n{context}\n\nQuestion: {question}"
    )
    try:
        if os.getenv("GEMINI_API_KEY"):
            url = ("https://generativelanguage.googleapis.com/v1beta/models/"
                   f"gemini-2.0-flash:generateContent?key={os.environ['GEMINI_API_KEY']}")
            body = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        if os.getenv("OPENAI_API_KEY"):
            body = {"model": "gpt-4o-mini",
                    "messages": [{"role": "user", "content": prompt}]}
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None  # LLM failure falls back to extractive; demo never breaks
    return None


def answer_question(doc: dict, question: str) -> dict:
    """Full flow: search -> confidence check -> answer + citations."""
    hits = search(doc, question)
    top_score = hits[0]["score"] if hits else 0.0

    # Score alone is not enough: in "capital of France", "capital"
    # matches "Capital expenditure". At least 2 real question words must
    # also appear in the top chunks.
    stop = {"what", "was", "the", "how", "much", "many", "does", "did", "are",
            "is", "of", "in", "on", "for", "and", "kya", "hai", "tha", "thi",
            # Generic words appear in every chunk; they are not proof.
            "year", "annual", "company", "both", "compare", "comparison",
            "amount", "dono", "saal", "kitna", "kitni"}
    q_words = {_stem(w) for w in
               re.findall(r"[a-z]{3,}", expand_query(question).lower())
               if w not in stop}
    # Question words must meet in a single line. Joining across lines
    # lets "share price" pass (share in one line, price in another)
    # when the document never mentions share price.
    matched = 0
    for hit in hits[:2]:
        for sentence in re.split(r"(?<=[.!?])\s+", hit["text"]):
            stems = {_stem(w) for w in
                     re.findall(r"[a-z]{3,}", sentence.lower())}
            matched = max(matched, sum(1 for w in q_words if w in stems))

    # A single-word match (e.g. only "dividend") needs strong
    # similarity, otherwise half-matches like "share price" pass.
    weak_match = matched < 2 and not (matched == 1 and top_score >= 0.25)
    if top_score < CONFIDENCE_THRESHOLD or weak_match:
        return {
            "answer": "I could not find the answer in this document. "
                      "I will not guess — please ask something the document covers.",
            "citations": [],
            "confidence": round(top_score, 3),
            "found": False,
        }

    relevant = [h for h in hits if h["score"] >= CONFIDENCE_THRESHOLD]
    text = llm_answer(question, relevant)
    if not text:
        sentences = best_sentences(relevant, question)
        text = " ".join(sentences) if sentences else relevant[0]["text"][:400]

    # Citation = document name + page number + exact line (proof).
    citations, seen_pages = [], set()
    for hit in relevant:
        if hit["page"] in seen_pages:
            continue
        seen_pages.add(hit["page"])
        snippet = best_sentences([hit], question, limit=1)
        citations.append({
            "document": doc["name"],
            "page": hit["page"],
            "snippet": snippet[0] if snippet else hit["text"][:220],
        })

    return {
        "answer": text,
        "citations": citations,
        "confidence": round(top_score, 3),
        "found": True,
    }


# ---------------------------------------------------------------------------
# Table structure reading + compare mode
#
# A table line arrives from the PDF like: "Total revenue (Rs crore) 4,820 4,105"
# That is: label, then this year's number, then last year's number.
# We take the first number (this document's year) with page proof.
# No table means compare stays empty; chat RAG still works.
# ---------------------------------------------------------------------------

# key -> (display label, unit, higher is better)
METRIC_DEFS = {
    "revenue": ("Total revenue", "Rs crore", True),
    "ebitda": ("Operating profit / EBITDA", "Rs crore", True),
    "ebitda_margin": ("EBITDA margin (computed)", "%", True),
    "net_profit": ("Net profit after tax", "Rs crore", True),
    "net_margin": ("Net profit margin", "%", True),
    "total_debt": ("Total debt", "Rs crore", False),   # less debt is good
    "cash": ("Cash and bank balance", "Rs crore", True),
    "total_demand": ("Total demand", "Rs", False),     # less demand is good
    "penalty": ("Penalty proposed", "Rs", False),
}

# Identify metrics by label. Order matters: "net profit margin" is
# checked first, otherwise "net profit" would wrongly capture it.
METRIC_PATTERNS = [
    ("net_margin", ("net profit margin", "profit margin")),
    ("ebitda", ("ebitda", "operating profit")),
    ("net_profit", ("net profit", "profit after tax", "pat")),
    ("revenue", ("total revenue", "revenue", "total income")),
    ("total_debt", ("total debt", "borrowings", "total borrowings")),
    ("cash", ("cash and bank", "cash & bank", "cash balance")),
    ("total_demand", ("total demand",)),
    ("penalty", ("penalty",)),
]

# Match lines like "Label (unit) 4,820 4,105" or "Label 10.1 9.1".
TABLE_ROW = re.compile(
    r"^(?P<label>[A-Za-z][A-Za-z /&()%-]{2,60}?)\s+"
    r"(?P<value>[\d,]+(?:\.\d+)?)"
    r"(?:\s+[\d,]+(?:\.\d+)?)?"
    r"(?:\s+Section\s+[\d()A-Za-z-]+)?\s*$"  # GST tables end with a section
)


def _metric_key(label: str) -> str | None:
    label = label.lower()
    for key, words in METRIC_PATTERNS:
        if any(w in label for w in words):
            return key
    return None


def extract_metrics(pages: list[str]) -> dict:
    """
    Find table rows in each page's lines and build structured metrics:
    {"revenue": {"value": 4820.0, "page": 2, "snippet": "Total revenue..."}}
    Keep the first value found (the table precedes the text; it is authoritative).
    """
    metrics = {}
    for page_no, text in enumerate(pages, start=1):
        for line in text.splitlines():
            match = TABLE_ROW.match(line.strip())
            if not match:
                continue
            key = _metric_key(match.group("label"))
            if not key or key in metrics:
                continue
            value = float(match.group("value").replace(",", ""))
            label, unit, _ = METRIC_DEFS[key]
            metrics[key] = {"label": label, "value": value, "unit": unit,
                            "page": page_no, "snippet": line.strip(),
                            "source": "table"}
    # EBITDA margin is not in the table; compute it from revenue.
    # It is labelled "computed" so it is never passed off as printed.
    if "ebitda" in metrics and metrics.get("revenue", {}).get("value"):
        ebitda = metrics["ebitda"]
        metrics["ebitda_margin"] = {
            "label": METRIC_DEFS["ebitda_margin"][0],
            "value": round(ebitda["value"] / metrics["revenue"]["value"] * 100, 2),
            "unit": "%", "page": ebitda["page"],
            "snippet": ebitda["snippet"] + "  (margin = EBITDA / revenue)",
            "source": "computed",
        }
    return metrics


def compare_documents(doc_a: dict, doc_b: dict) -> list[dict]:
    """
    Metrics of two documents side by side: A value, B value, change and
    % change. Every number carries page proof. Missing metrics stay blank.
    """
    rows = []
    for key, (label, unit, higher_is_better) in METRIC_DEFS.items():
        a = doc_a.get("metrics", {}).get(key)
        b = doc_b.get("metrics", {}).get(key)
        if not a and not b:
            continue

        def side(metric, doc):
            if not metric:
                return None
            return {"value": metric["value"], "page": metric["page"],
                    "snippet": metric["snippet"], "document": doc["name"],
                    "source": metric["source"]}

        change_abs = change_pct = direction = good = None
        if a and b:
            change_abs = round(b["value"] - a["value"], 2)
            if a["value"]:
                change_pct = round(change_abs / a["value"] * 100, 1)
            direction = "up" if change_abs > 0 else "down" if change_abs < 0 else "flat"
            good = (direction == "flat"
                    or (direction == "up") == higher_is_better)
        rows.append({
            "key": key, "label": label, "unit": unit,
            "a": side(a, doc_a), "b": side(b, doc_b),
            "change_abs": change_abs, "change_pct": change_pct,
            "direction": direction, "good": good,
        })
    return rows


def answer_compare(doc_a: dict, doc_b: dict, question: str) -> dict:
    """
    One question, answers from both documents. Each document runs its own
    RAG flow (with the confidence guard), then answers and citations join.
    Found in neither means a clear refusal — no guessing in compare either.
    """
    result_a = answer_question(doc_a, question)
    result_b = answer_question(doc_b, question)
    found = [r for r in (result_a, result_b) if r["found"]]
    if not found:
        return {
            "answer": "I could not find the answer in either document. "
                      "I will not guess.",
            "citations": [], "found": False,
            "confidence": round(max(result_a["confidence"],
                                    result_b["confidence"]), 3),
            "per_document": [
                {"document": doc_a["name"], **result_a},
                {"document": doc_b["name"], **result_b},
            ],
        }
    parts = []
    for doc, result in ((doc_a, result_a), (doc_b, result_b)):
        if result["found"]:
            parts.append(f"{doc['name']}: {result['answer']}")
        else:
            parts.append(f"{doc['name']}: no answer found in this document.")
    return {
        "answer": "\n\n".join(parts),
        "citations": result_a["citations"] + result_b["citations"],
        "found": True,
        "confidence": round(sum(r["confidence"] for r in found) / len(found), 3),
        "per_document": [
            {"document": doc_a["name"], **result_a},
            {"document": doc_b["name"], **result_b},
        ],
    }
