# FinDoc AI

Finance + tax document assistant. Annual report, GST notice ya TDS circular
upload karo, Hindi ya English me sawaal poochho — jawab document se aayega,
page number ke proof ke saath. Document me jawab nahi hai to saaf bolega
"nahi mila", guess kabhi nahi karega.

> Status: **Hissa 3** (upload + sawaal + proof + compare + **50-sawaal
> eval + screenshots + deploy-ready**). Live deploy aur GitHub push
> Vedant ki haan ke baad — plan `PLAN.md` me hai.

## Screenshots

| Home | Chat + proof | Compare |
|---|---|---|
| ![Home](screenshots/01-home.png) | ![Chat proof](screenshots/02-chat-proof.png) | ![Compare](screenshots/03-compare.png) |

30-second demo video: `demo.mp4`

## Evaluation (50 sawaal)

`python eval.py` chalao, report `eval_report.md` me banti hai.
English 14, Hindi 10, Hinglish 8, compare 8, aur 10 unanswerable
(jinka jawab document me hai hi nahi — mana karna hi sahi hai).

- **Overall: 50/50 = 100%**
- **Refusal correctness: 10/10 = 100%** (galat jawab ek bhi nahi)
- Avg response: ~3 ms (extractive mode, bina API key)

Imaandari wali baat: ye 3-page ke chhote sample documents hain, isliye
score uncha hai. Asli 200-page annual report par score kam hoga.

## Compare mode (Hissa 2)

Do documents side-by-side rakho — jaise Annual Report FY 2024-25 vs
FY 2025-26 (dono sample ready hain). System table ki lines padh ke
metrics nikalta hai (revenue, EBITDA, net profit, margin, karz, cash),
farak aur % farak khud compute karta hai, aur har number ke saath
page proof deta hai. Karz kam hona green dikhta hai, kyunki karz me
"down" hi achha hai. Compare sawaal bhi hai: ek sawaal poochho,
jawab dono documents se aayega, dono ke proof ke saath. Dono me
jawab nahi hai to waha bhi saaf mana — guess kabhi nahi.

## Kaise chalta hai

```mermaid
flowchart LR
    A[PDF upload] --> B[Page-wise text<br/>pypdf]
    B --> C[Chhote tukde<br/>chunks + overlap]
    C --> D[Vectors<br/>TF-IDF / embeddings]
    E[Sawaal Hindi/English] --> F[Hindi shabd<br/>English me map]
    F --> G[Cosine similarity<br/>sabse milte chunks]
    D --> G
    G --> H{Confidence<br/>kaafi hai?}
    H -- Haan --> I[Jawab + page proof]
    H -- Nahi --> J["Nahi mila<br/>guess nahi"]
```

## Run karo

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python samples/make_samples.py   # 4 sample PDF banao (ek baar)
uvicorn app:app --reload --port 8000
```

Browser me kholo: http://localhost:8000 — sample button dabao, sawaal poochho.

Test: `python smoke_test.py` (English, Hindi, "nahi mila", upload,
compare metrics + % farak, compare sawaal dono documents se — sab check hota hai)

Koi API key nahi chahiye. Agar `GEMINI_API_KEY` ya `OPENAI_API_KEY` set hai to
jawab LLM se saaf banta hai, warna document ki lines se hi jawab banta hai
(extractive). Dono case me proof page number ke saath aata hai.

## Deploy

**Vercel (free, card nahi chahiye) — yahi route hai:**

1. vercel.com pe GitHub se sign in karo, "Add New → Project".
2. `Vedantxdt/findoc-ai` repo import karo. Framework preset "Other"
   rakho, build command khaali, root directory `./` hi rehne do.
3. Deploy dabao. `vercel.json` saare paths `api/index.py` (FastAPI
   serverless function) pe bhejta hai, `requirements.txt` khud
   install hota hai. Live URL milega `findoc-ai-*.vercel.app` jaisa.
4. Optional: Project Settings → Environment Variables me
   `GEMINI_API_KEY` ya `OPENAI_API_KEY` daalo to jawab LLM se
   banta hai. Bina key ke extractive jawab chalta hai.

Serverless note: har request alag instance pe ja sakti hai, isliye
doc_id deterministic hai — sample document nayi instance pe khud
dobara index ho jata hai. Upload ki hui PDF `/tmp` se best-effort
reload hoti hai; instance badal gaya to dobara upload karna padega.

**Jo route nahi chale (imaandari se):** Render free plan pe bhi
identity verification ke liye card maangta hai. Hugging Face Docker
Spaces ab paid hain. Isliye TF-IDF pure Python me likha (scikit-learn
+ numpy hataye) taaki Vercel serverless pe halka chale.

- **Docker kahin bhi:** `docker build -t findoc-ai . && docker run -p 8000:8000 findoc-ai`
- **Render:** `render.yaml` ready hai, lekin card lagega (upar dekho).

## Tech stack

| Hissa | Tool |
|---|---|
| Backend | FastAPI (Python) |
| PDF padhna | pypdf |
| Search | TF-IDF + cosine similarity (pure Python, khud likha — sklearn wala formula) |
| Frontend | Ek HTML file, Geist style, dark theme |
| Sample PDF | reportlab se bane (dev-only, sab SAMPLE marked, fictional data) |
| Deploy | Vercel serverless (`api/index.py` + `vercel.json`) |

## Interview me bolne layak baatein

- **RAG kya hai:** AI ko document padha ke jawab dilwana, taaki wo apne mann
  se guess na kare. Pehle relevant hissa dhoondho (retrieval), phir usi se
  jawab banao (generation).
- **Chunking + overlap:** Pura PDF ek saath search nahi hota. 700 character
  ke tukde, 120 overlap — taaki beech me kati line miss na ho.
- **Proof har jawab ke saath:** Har chunk ke saath page number chipka hai,
  isliye citation exact line ke saath dikhta hai.
- **Galat jawab rokna:** Similarity score threshold (0.10) aur kam se kam 2 sawaal-shabd match se kam ho to
  system mana kar deta hai. Finance me galat number, jawab na milne se
  zyada khatarnak hai.
- **Hindi sawaal:** Finance shabdon ka Hindi→English dictionary query ko
  expand karta hai (मुनाफा → profit, तुलना → compare, बकाया → outstanding),
  isliye Hindi/Hinglish sawaal English document se match ho jata hai.
- **Table reading:** Table ki line "Total revenue (Rs crore) 4,820 4,105"
  ko regex se tod ke label + number alag karte hain. Pehla number is
  saal ka, page number proof ke saath store hota hai. EBITDA margin
  table me nahi hota, wo compute karke "computed" label ke saath dikhta
  hai — jo number document me nahi, use document ka bolna jhooth hoga.
- **Compare ka % farak code compute karta hai, LLM nahi:** (naya − purana)
  / purana × 100. Number wala kaam hamesha code se, taaki galti na ho.
  Aur "achha/bad" direction metric pe depend karta hai — revenue up
  achha, karz down achha.
- **Bina API key chalta hai:** TF-IDF fallback hai, LLM optional hai.
  Demo kabhi key ya paise pe atakta nahi.
- **Eval pehle, daava baad me:** 50 labelled sawaal, jisme 10 unanswerable
  hain. Pehle run me 44/50 aaya — compare aur refusal kamzor the. Fix
  general the, test ke hisaab se nahi: halka stemming (employees/employed
  ek shabd), generic shabd (year/company) proof me nahi ginna, aur sawaal
  ke shabd ek hi line me milne chahiye (warna "share price" aadha-match
  se pass ho jata tha). Uske baad 50/50, refusal 10/10.
- **100% par imaandari:** Sample documents chhote hain, isliye score uncha
  hai. Interview me yahi bolna hai, chhupana nahi.

## Honest limitations (abhi)

- Scanned/image PDF nahi padh sakta (OCR nahi hai).
- Table reading line-pattern pe hai (label + number). Ulti-seedhi ya
  multi-line table, ya scanned table, abhi nahi pakdega — tab compare
  khaali rahega, lekin chat wala sawaal-jawab phir bhi chalega.
- Documents memory me rehte hain. Serverless pe sample khud reload
  ho jata hai, upload dobara karna pad sakta hai (upar deploy note).
- TF-IDF shabd match karta hai, matlab (meaning) nahi. Semantic
  search (embeddings) serverless size limit ki wajah se abhi nahi hai.
- Hindi mapping dictionary bada kiya hai, phir bhi har shabd cover nahi hota.
