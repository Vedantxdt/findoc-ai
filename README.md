# FinDoc AI

Finance and tax document assistant. Upload an annual report, GST notice or
TDS circular, ask in Hindi or English, and get an answer taken only from the
document, with page-number proof. If the answer is not in the document, it
says so clearly. It never guesses.

**Live:** https://findoc-ai-tau.vercel.app

## Screenshots

| Home | Chat + proof | Compare |
|---|---|---|
| ![Home](screenshots/01-home.png) | ![Chat proof](screenshots/02-chat-proof.png) | ![Compare](screenshots/03-compare.png) |

30-second demo video: `demo.mp4`

## Evaluation (50 questions)

Run `python eval.py`; the report is written to `eval_report.md`.
English 14, Hindi 10, Hinglish 8, compare 8, and 10 unanswerable questions
(whose answers are not in the document at all; refusing is the correct result).

- **Overall: 50/50 = 100%**
- **Refusal correctness: 10/10 = 100%** (no wrong answers)
- Average response: ~3 ms (extractive mode, no API key)

Honest caveat: these are small 3-page sample documents, which is why the
score is high. On a real 200-page annual report the score will be lower.

## Compare mode

Put two documents side by side, for example Annual Report FY 2024-25 vs
FY 2025-26 (both samples are ready). The system reads table lines and
extracts metrics (revenue, EBITDA, net profit, margin, debt, cash), computes
the change and percent change itself, and shows page proof behind every
number. Lower debt is shown green, because for debt, down is good. There is
also a compare question: ask once, get answers from both documents with
proof from both. If neither document has the answer, it refuses clearly.
No guessing.

## How it works

```mermaid
flowchart LR
    A[PDF upload] --> B[Page-wise text<br/>pypdf]
    B --> C[Chunks<br/>with overlap]
    C --> D[Vectors<br/>pure-Python TF-IDF]
    E[Question in Hindi/English] --> F[Hindi terms<br/>mapped to English]
    F --> G[Cosine similarity<br/>closest chunks]
    D --> G
    G --> H{Confidence<br/>high enough?}
    H -- Yes --> I[Answer + page proof]
    H -- No --> J["Not found<br/>no guessing"]
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python samples/make_samples.py   # build the 4 sample PDFs (once)
uvicorn app:app --reload --port 8000
```

Open http://localhost:8000, click a sample document, and ask a question.

Test: `python smoke_test.py` (English and Hindi questions, refusal, upload,
compare metrics with percent change, compare question across both documents).

No API key is required. If `GEMINI_API_KEY` or `OPENAI_API_KEY` is set, an
LLM phrases the answer; otherwise the answer is built from the document's
own lines (extractive). Either way, proof comes with page numbers.

## Deploy

**Vercel (free, no card required), the route used for the live site:**

1. Sign in to vercel.com with GitHub, choose "Add New → Project".
2. Import the `Vedantxdt/findoc-ai` repository. Framework preset "Other",
   no build command, root directory `./`.
3. Deploy. `vercel.json` routes all paths to `api/index.py` (the FastAPI
   serverless function) and `requirements.txt` is installed automatically.
4. Optional: add `GEMINI_API_KEY` or `OPENAI_API_KEY` under Project
   Settings → Environment Variables for LLM-phrased answers. Without a key,
   extractive answers are used.

Serverless note: each request may hit a different instance, so document IDs
are deterministic. A sample document re-indexes itself on a fresh instance.
An uploaded PDF reloads from `/tmp` on a best-effort basis; if the instance
changed, it needs to be uploaded again.

**Routes that did not work (stated honestly):** Render's free plan still
asks for a card for identity verification. Hugging Face Docker Spaces are
now paid. That is why TF-IDF is written in pure Python (scikit-learn and
NumPy removed), so it runs light on Vercel serverless.

- **Docker anywhere:** `docker build -t findoc-ai . && docker run -p 8000:8000 findoc-ai`
- **Render:** `render.yaml` is ready, but a card is required (see above).

## Tech stack

| Part | Tool |
|---|---|
| Backend | FastAPI (Python) |
| PDF reading | pypdf |
| Search | TF-IDF + cosine similarity (pure Python, hand-written, scikit-learn formula) |
| Frontend | One HTML file, Geist style, dark theme |
| Sample PDFs | Built with reportlab (dev-only, all marked SAMPLE, fictional data) |
| Deploy | Vercel serverless (`api/index.py` + `vercel.json`) |

## Design decisions

- **RAG:** Let the system read the document before answering, so it does not
  guess from memory. First find the relevant part (retrieval), then answer
  from it (generation).
- **Chunking with overlap:** A full PDF is not searched at once. Chunks of
  700 characters with 120 overlap, so a line cut in the middle is not missed.
- **Proof with every answer:** Every chunk carries its page number, so the
  citation shows the exact line.
- **Blocking wrong answers:** Below a similarity threshold (0.10), or with
  fewer than 2 question words matched, the system refuses. In finance, a
  wrong number is more dangerous than no answer.
- **Hindi questions:** A Hindi-to-English finance dictionary expands the
  query (मुनाफा → profit, तुलना → compare, बकाया → outstanding), so Hindi and
  Hinglish questions match English documents.
- **Table reading:** A table line like "Total revenue (Rs crore) 4,820 4,105"
  is split by regex into label and number. The first number is the current
  year, stored with page proof. EBITDA margin is not printed in the table,
  so it is computed and labelled "computed". Calling a number that is not in
  the document a document number would be dishonest.
- **Percent change is computed by code, not an LLM:** (new − old) / old × 100.
  Numeric work always goes through code, so it cannot slip. And whether up
  is good depends on the metric: revenue up is good, debt down is good.
- **Runs without an API key:** TF-IDF is the fallback; the LLM is optional.
  The demo never depends on a key or on payment.
- **Evaluation before claims:** 50 labelled questions, 10 of them
  unanswerable. The first run scored 44/50; compare and refusal were weak.
  The fixes were general, not tuned to the test: light stemming
  (employees/employed as one word), generic words (year/company) not counted
  as proof, and question words required to meet in a single line (otherwise
  "share price" passed on a half-match). After that: 50/50, refusal 10/10.
- **Honesty about 100%:** The sample documents are small, so the score is
  high. That is stated openly rather than hidden.

## Honest limitations

- Scanned or image PDFs cannot be read (no OCR).
- Table reading follows a line pattern (label + number). Irregular,
  multi-line or scanned tables are not captured yet; compare then stays
  empty, but chat questions still work.
- Documents live in memory. On serverless, samples reload themselves;
  uploads may need to be repeated (see the deploy note).
- TF-IDF matches words, not meaning. Semantic search (embeddings) is not
  included yet because of serverless size limits.
- The Hindi mapping dictionary is expanded but does not cover every word.
