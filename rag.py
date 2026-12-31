"""
FinDoc AI — RAG core.

Pipeline (interview me yahi samjhana hai):
  PDF -> page-wise text -> chhote tukde (chunks) -> vectors (embeddings)
  Sawaal -> vector -> sabse milte-julte chunks (cosine similarity)
  -> unhi chunks se jawab + page number proof. Proof nahi, to jawab nahi.
"""

import io
import json
import math
import os
import re
import urllib.request
from collections import Counter

from pypdf import PdfReader

# Isse kam similarity = document me jawab nahi mila. Guess karne se achha
# hai saaf bol do "nahi mila". Yehi is project ki sabse badi baat hai.
CONFIDENCE_THRESHOLD = 0.10
TOP_K = 4

# Hindi / Hinglish sawaal ko English document se match karane ke liye
# finance shabdon ka chhota dictionary. Sawaal me Hindi shabd mile to
# uska English shabd query me jod dete hain.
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
    # Hissa 2: compare + zyada finance/tax shabd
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
    """PDF se har page ka text alag-alag nikalo (page number proof ke liye)."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    return [(page.extract_text() or "").strip() for page in reader.pages]


def chunk_pages(pages: list[str], chunk_size: int = 700, overlap: int = 120) -> list[dict]:
    """
    Har page ko chhote tukdo me todo. Overlap isliye, taaki do tukdo ke
    beech me kati hui line search me miss na ho jaye.
    Har chunk ke saath uska page number chipka rehta hai = proof.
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
    # employees -> employee, employed -> employ: aakhri "e" bhi hatao
    # taaki dono ek hi stem banein.
    if word.endswith("e") and len(word) >= 5:
        word = word[:-1]
    return word


def _stem_tokens(text: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[a-z]{3,}", text.lower())
            if w not in _STOP]


def _ngrams(tokens: list[str]) -> list[str]:
    """Sirf single shabd (unigram). Pehle sklearn tha — wo callable
    analyzer ke saath ngram_range ignore kar deta tha, matlab asal me
    unigram hi chal raha tha. Wahi rakha hai taaki scores bilkul
    pehle jaise rahein aur eval result na badle."""
    return tokens


class Tfidf:
    """
    Pure-Python TF-IDF (pehle scikit-learn tha; Vercel serverless pe
    sklearn+numpy bohot bhaari padte hain, isliye khud likha).
    Formula wahi jo sklearn ka default hai:
      idf = log((1 + total_docs) / (1 + docs_jisme_shabd_hai)) + 1
      vector = shabd-count x idf, phir L2 normalize.
    Vector sparse dict hai {shabd_index: value} — zero wale hisse
    store hi nahi hote, isliye numpy ki zaroorat nahi.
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
        # Vocabulary ka order fix rakho taaki result har baar same aaye.
        self.vocab = {term: i for i, term in enumerate(sorted(doc_freq))}
        n = len(texts)
        self.idf = [0.0] * len(self.vocab)
        for term, i in self.vocab.items():
            self.idf[i] = math.log((1 + n) / (1 + doc_freq[term])) + 1.0
        return [self._vectorize(t) for t in texts]

    def transform(self, text: str) -> dict[int, float]:
        return self._vectorize(text)


class Embedder:
    """Text ko TF-IDF vector me badalta hai. Bina API key, bina bhaari library."""

    def __init__(self):
        self.mode = "tfidf"
        self.vectorizer = Tfidf()

    def fit_transform(self, texts: list[str]) -> list[dict[int, float]]:
        # Halka stemming _stem_tokens me hai: employees/employed,
        # recommended/recommends ek shabd maane jayein, warna sahi
        # chunk match hi nahi hota.
        return self.vectorizer.fit_transform(texts)

    def transform(self, text: str) -> dict[int, float]:
        return self.vectorizer.transform(text)


def expand_query(question: str) -> str:
    """Hindi/Hinglish shabdon ke English matlab query me jod do."""
    extra = []
    for word, english in HINDI_TO_ENGLISH.items():
        if word.isascii():
            # Hinglish shabd pura match ho ("dar" galti se "dark" me na ghuse)
            if re.search(rf"\b{re.escape(word)}\b", question.lower()):
                extra.append(english)
        elif word in question:  # Devanagari me substring hi kaafi hai
            extra.append(english)
    return question + " " + " ".join(extra)


def _cosine(a: dict[int, float], b: dict[int, float]) -> float:
    """Cosine similarity: dono vectors ki direction kitni milti hai (0 se 1).
    Vectors pehle se L2-normalized hain, phir bhi pura formula likha hai
    taaki koi vector khaali ho to galat score na aaye."""
    if not a or not b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(value * b.get(i, 0.0) for i, value in a.items())
    denom = (math.sqrt(sum(v * v for v in a.values()))
             * math.sqrt(sum(v * v for v in b.values()))) + 1e-9
    return dot / denom


def search(doc: dict, question: str) -> list[dict]:
    """Sawaal se sabse milte-julte chunks, cosine similarity se."""
    q_vec = doc["embedder"].transform(expand_query(question))
    scored = sorted(
        (( _cosine(vec, q_vec), i) for i, vec in enumerate(doc["vectors"])),
        reverse=True,
    )
    return [{**doc["chunks"][i], "score": float(score)}
            for score, i in scored[:TOP_K]]


def best_sentences(chunks: list[dict], question: str, limit: int = 3) -> list[str]:
    """Top chunks me se wo lines chuno jinme sawaal ke shabd sabse zyada hain."""
    # Generic shabd (year/company/compare) har line me hote hain — inhe
    # ginne se galat line upar aa jati hai. Sirf asli content shabd gino.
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
            # "Kitna / how much" wala sawaal hai to number wali line upar rakho.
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
    Agar API key mili to LLM se saaf jawab banwao, warna None
    (phir extractive jawab chalega). Key na ho to bhi demo pura chalta hai.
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
        return None  # LLM fail = extractive jawab, demo kabhi rukta nahi
    return None


def answer_question(doc: dict, question: str) -> dict:
    """Pura flow: search -> confidence check -> jawab + citations."""
    hits = search(doc, question)
    top_score = hits[0]["score"] if hits else 0.0

    # Sirf score kaafi nahi: "capital of France" me "capital" shabd
    # "Capital expenditure" se match ho jata hai. Isliye sawaal ke kam se
    # kam 2 asli shabd top chunks me milne bhi chahiye.
    stop = {"what", "was", "the", "how", "much", "many", "does", "did", "are",
            "is", "of", "in", "on", "for", "and", "kya", "hai", "tha", "thi",
            # Generic shabd har chunk me hote hain, ye proof nahi hain.
            "year", "annual", "company", "both", "compare", "comparison",
            "amount", "dono", "saal", "kitna", "kitni"}
    q_words = {_stem(w) for w in
               re.findall(r"[a-z]{3,}", expand_query(question).lower())
               if w not in stop}
    # Sawaal ke shabd ek hi line me milne chahiye. Alag-alag lines se
    # jodne par "share price" pass ho jata hai (share ek line me, price
    # dusri me) jabki document me share price hai hi nahi.
    matched = 0
    for hit in hits[:2]:
        for sentence in re.split(r"(?<=[.!?])\s+", hit["text"]):
            stems = {_stem(w) for w in
                     re.findall(r"[a-z]{3,}", sentence.lower())}
            matched = max(matched, sum(1 for w in q_words if w in stems))

    # Ek hi shabd match ho (jaise sirf "dividend") to similarity strong
    # honi chahiye, warna "share price" jaisa aadha-match pass ho jayega.
    weak_match = matched < 2 and not (matched == 1 and top_score >= 0.25)
    if top_score < CONFIDENCE_THRESHOLD or weak_match:
        return {
            "answer": "Document me iska jawab nahi mila. Main guess nahi karunga — "
                      "sawaal document se juda hua poochho.",
            "citations": [],
            "confidence": round(top_score, 3),
            "found": False,
        }

    relevant = [h for h in hits if h["score"] >= CONFIDENCE_THRESHOLD]
    text = llm_answer(question, relevant)
    if not text:
        sentences = best_sentences(relevant, question)
        text = " ".join(sentences) if sentences else relevant[0]["text"][:400]

    # Citation = document ka naam + page number + exact line (proof).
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
# Hissa 2: table structure reading + compare mode
#
# Table ki line PDF se aise aati hai: "Total revenue (Rs crore) 4,820 4,105"
# Matlab: label, phir is saal ka number, phir pichhle saal ka number.
# Hum pehla number lete hain (is document ka saal), page number proof ke saath.
# Table na mile to compare khaali rahega, chat wala RAG phir bhi chalega.
# ---------------------------------------------------------------------------

# key -> (screen pe dikhne wala naam, unit, zyada hona achha hai ya nahi)
METRIC_DEFS = {
    "revenue": ("Total revenue", "Rs crore", True),
    "ebitda": ("Operating profit / EBITDA", "Rs crore", True),
    "ebitda_margin": ("EBITDA margin (computed)", "%", True),
    "net_profit": ("Net profit after tax", "Rs crore", True),
    "net_margin": ("Net profit margin", "%", True),
    "total_debt": ("Total debt", "Rs crore", False),   # karz kam = achha
    "cash": ("Cash and bank balance", "Rs crore", True),
    "total_demand": ("Total demand", "Rs", False),     # GST demand kam = achha
    "penalty": ("Penalty proposed", "Rs", False),
}

# Label dekh ke metric pehchano. Order important hai: "net profit margin"
# pehle check hoga, warna "net profit" use galti se pakad lega.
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

# "Label (unit) 4,820 4,105" ya "Label 10.1 9.1" jaisi line pakdo.
TABLE_ROW = re.compile(
    r"^(?P<label>[A-Za-z][A-Za-z /&()%-]{2,60}?)\s+"
    r"(?P<value>[\d,]+(?:\.\d+)?)"
    r"(?:\s+[\d,]+(?:\.\d+)?)?"
    r"(?:\s+Section\s+[\d()A-Za-z-]+)?\s*$"  # GST table me peeche section hota hai
)


def _metric_key(label: str) -> str | None:
    label = label.lower()
    for key, words in METRIC_PATTERNS:
        if any(w in label for w in words):
            return key
    return None


def extract_metrics(pages: list[str]) -> dict:
    """
    Har page ki lines me table rows dhoondho aur structured metrics banao:
    {"revenue": {"value": 4820.0, "page": 2, "snippet": "Total revenue..."}}
    Pehli mili value hi rakho (table text se pehle aati hai, wahi sahi hai).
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
    # EBITDA margin table me nahi hota, revenue se compute kar sakte hain.
    # "computed" saaf likha hai taaki interview me jhooth na lage.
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
    Do documents ke metrics side-by-side: A value, B value, farak aur % farak.
    Har number ke saath uska page proof. Jo metric ek me nahi hai, wo khaali.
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
    Ek sawaal, dono documents se jawab. Har document apna RAG flow chalata hai
    (confidence guard ke saath), phir jawab aur citations jud jate hain.
    Dono me nahi mila to saaf mana — compare me bhi guess nahi.
    """
    result_a = answer_question(doc_a, question)
    result_b = answer_question(doc_b, question)
    found = [r for r in (result_a, result_b) if r["found"]]
    if not found:
        return {
            "answer": "Dono documents me iska jawab nahi mila. "
                      "Main guess nahi karunga.",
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
            parts.append(f"{doc['name']}: is document me jawab nahi mila.")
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
