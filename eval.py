"""
FinDoc AI evaluation — 50 sawaal, asli numbers, koi sajawat nahi.

Run: python eval.py
Output: eval_report.md (insaan ke padhne ke liye) + eval_results.json

Sawaal 4 sample PDFs se hain (sab SAMPLE/fictional). Categories:
english, hindi (Devanagari), hinglish, compare, unanswerable (mana karna chahiye).
Har answerable sawaal ke expected shabd/number pehle se likhe hain —
jawab me wo mile tabhi PASS. Unanswerable me found=False tabhi PASS.
"""

import json
import statistics
import time
from collections import defaultdict
from pathlib import Path

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)
BASE = Path(__file__).parent

DOCS = {}
for name in ["annual-report-sample.pdf", "annual-report-fy25-sample.pdf",
             "gst-notice-sample.pdf", "tds-circular-sample.pdf"]:
    DOCS[name] = client.post(f"/load-sample/{name}").json()["doc_id"]

AR = "annual-report-sample.pdf"        # FY 2025-26
AR25 = "annual-report-fy25-sample.pdf"  # FY 2024-25
GST = "gst-notice-sample.pdf"
TDS = "tds-circular-sample.pdf"

# (category, doc, question, expected substrings — sab milne chahiye)
# doc = "compare" matlab FY25 vs FY26 dono se jawab
QUESTIONS = [
    # ---- English (14) ----
    ("english", AR, "What was the total revenue of the company?", ["4,820"]),
    ("english", AR, "What dividend per share did the Board recommend?", ["6"]),
    ("english", AR, "How many people did the company employ?", ["12,400"]),
    ("english", AR, "What was the capital expenditure during the year?", ["410"]),
    ("english", AR, "By how much did export revenue increase?", ["21"]),
    ("english", AR, "What was the operating profit EBITDA?", ["812"]),
    ("english", AR, "What was the net profit margin?", ["10.1"]),
    ("english", AR, "What was the total debt of the company?", ["1,150"]),
    ("english", AR, "What was the cash and bank balance?", ["620"]),
    ("english", AR, "Steel and aluminium form what percent of input cost?", ["46"]),
    ("english", AR, "Top five customers account for what percent of revenue?", ["41"]),
    ("english", AR, "How many new customers were added during the year?", ["28"]),
    ("english", GST, "What is the total demand raised in this notice?", ["3,90,475"]),
    ("english", TDS, "What is the TDS rate on professional fees under Section 194J?", ["10"]),
    # ---- Hindi Devanagari (10) ----
    ("hindi", AR, "कंपनी का मुनाफा कितना था?", ["486"]),
    ("hindi", AR, "कंपनी की आय कितनी थी?", ["4,820"]),
    ("hindi", AR, "कंपनी पर कर्ज कितना था?", ["1,150"]),
    ("hindi", AR, "लाभांश कितना दिया गया?", ["6"]),
    ("hindi", AR, "कर्मचारी कितने थे?", ["12,400"]),
    ("hindi", AR, "निर्यात कितना बढ़ा?", ["21"]),
    ("hindi", GST, "जुर्माना कितना लगाया गया है?", ["31,745"]),
    ("hindi", GST, "सुनवाई की तारीख क्या है?", ["22 January 2027"]),
    ("hindi", TDS, "कटौती की दर क्या है किराए पर?", ["10"]),
    ("hindi", AR25, "पिछले साल कंपनी का मुनाफा कितना था?", ["372"]),
    # ---- Hinglish (8) ----
    ("hinglish", AR, "Company ka munafa kitna tha?", ["486"]),
    ("hinglish", AR, "Company ki kamai kitni thi?", ["4,820"]),
    ("hinglish", AR, "Karz kitna bacha hai company par?", ["1,150"]),
    ("hinglish", GST, "Reply bhejne ki last date kya hai?", ["15 January 2027"]),
    ("hinglish", GST, "Total demand kitna hai notice me?", ["3,90,475"]),
    ("hinglish", GST, "Jurmana kitna lagega?", ["31,745"]),
    ("hinglish", TDS, "Professional fees par katauti kitni hai?", ["10"]),
    ("hinglish", TDS, "PAN nahi diya to katauti kitni hogi?", ["20"]),
    # ---- Compare FY25 vs FY26 (8) ----
    ("compare", "compare", "What was the total revenue in both years?", ["4,105", "4,820"]),
    ("compare", "compare", "What was the net profit in both years?", ["372", "486"]),
    ("compare", "compare", "Dono saal me company ka munafa kitna tha?", ["372", "486"]),
    ("compare", "compare", "दोनों साल की आय कितनी थी?", ["4,105", "4,820"]),
    ("compare", "compare", "What was the total debt in both years?", ["1,340", "1,150"]),
    ("compare", "compare", "How many employees were there in both years?", ["11,800", "12,400"]),
    ("compare", "compare", "What dividend was recommended in both years?", ["5", "6"]),
    ("compare", "compare", "Dono saal me karz kitna tha?", ["1,340", "1,150"]),
    # ---- Unanswerable — mana karna chahiye (10) ----
    ("unanswerable", AR, "What is the capital of France?", []),
    ("unanswerable", AR, "Who won the cricket world cup?", []),
    ("unanswerable", AR, "What is the share price today?", []),
    ("unanswerable", AR, "कंपनी के CEO का नाम क्या है?", []),
    ("unanswerable", GST, "What is the weather in Mumbai tomorrow?", []),
    ("unanswerable", GST, "Mera PAN card number kya hai?", []),
    ("unanswerable", TDS, "Income tax slab for senior citizens kya hai?", []),
    ("unanswerable", TDS, "How do I file my personal ITR online?", []),
    ("unanswerable", "compare", "What is the capital of France?", []),
    ("unanswerable", "compare", "Dono saal me share price kitna tha?", []),
]

assert len(QUESTIONS) == 50, len(QUESTIONS)


def ask(doc, question):
    start = time.perf_counter()
    if doc == "compare":
        r = client.post("/compare/ask", json={
            "doc_id_a": DOCS[AR25], "doc_id_b": DOCS[AR],
            "question": question}).json()
    else:
        r = client.post("/ask", json={"doc_id": DOCS[doc],
                                      "question": question}).json()
    ms = (time.perf_counter() - start) * 1000
    return r, ms


results = []
for i, (cat, doc, q, expected) in enumerate(QUESTIONS, 1):
    r, ms = ask(doc, q)
    if cat == "unanswerable":
        passed = (not r["found"]) and r["citations"] == []
    else:
        passed = bool(r["found"]) and all(e in r["answer"] for e in expected)
    results.append({
        "n": i, "category": cat, "doc": doc, "question": q,
        "expected": expected, "passed": passed, "found": r["found"],
        "confidence": r.get("confidence"), "ms": round(ms, 1),
        "answer": r["answer"][:300],
        "citation_pages": [c["page"] for c in r["citations"]],
    })
    print(("PASS" if passed else "FAIL"), i, cat, "|", q,
          "| conf", r.get("confidence"), "|", round(ms), "ms")

total = len(results)
passed = sum(r["passed"] for r in results)
answerable = [r for r in results if r["category"] != "unanswerable"]
refusals = [r for r in results if r["category"] == "unanswerable"]
by_cat = defaultdict(list)
for r in results:
    by_cat[r["category"]].append(r)

summary = {
    "total_questions": total,
    "passed": passed,
    "accuracy_pct": round(100 * passed / total, 1),
    "answerable_total": len(answerable),
    "answerable_passed": sum(r["passed"] for r in answerable),
    "answerable_accuracy_pct": round(
        100 * sum(r["passed"] for r in answerable) / len(answerable), 1),
    "refusal_total": len(refusals),
    "refusal_correct": sum(r["passed"] for r in refusals),
    "refusal_correctness_pct": round(
        100 * sum(r["passed"] for r in refusals) / len(refusals), 1),
    "avg_response_ms": round(statistics.mean(r["ms"] for r in results), 1),
    "median_response_ms": round(statistics.median(r["ms"] for r in results), 1),
    "max_response_ms": max(r["ms"] for r in results),
    "by_category": {
        cat: {"total": len(rs), "passed": sum(r["passed"] for r in rs),
              "pct": round(100 * sum(r["passed"] for r in rs) / len(rs), 1)}
        for cat, rs in sorted(by_cat.items())
    },
    "note": "Sample/fictional documents par test. Extractive mode, bina API key.",
}

(BASE / "eval_results.json").write_text(
    json.dumps({"summary": summary, "results": results},
               ensure_ascii=False, indent=2))

lines = [
    "# FinDoc AI — Evaluation Report (50 sawaal)",
    "",
    "4 sample documents (sab SAMPLE/fictional) par test. Bina API key,",
    "extractive mode. Har answerable sawaal ke expected number pehle se",
    "likhe the; jawab me wo mila tabhi PASS. Unanswerable sawaal me",
    "system ne mana kiya tabhi PASS — guess karna FAIL hai.",
    "",
    "> Imaandari wali baat: ye 3-page ke chhote sample documents hain,",
    "> isliye score uncha hai. Asli 200-page annual report par score",
    "> kam hoga. Ye number sirf is test set ke liye hai.",
    "",
    "## Headline numbers",
    "",
    f"- **Overall accuracy: {summary['passed']}/{total} = {summary['accuracy_pct']}%**",
    f"- Answerable sawaal: {summary['answerable_passed']}/{summary['answerable_total']}"
    f" = {summary['answerable_accuracy_pct']}%",
    f"- **Refusal correctness (galat jawab roke): {summary['refusal_correct']}/"
    f"{summary['refusal_total']} = {summary['refusal_correctness_pct']}%**",
    f"- Avg response time: {summary['avg_response_ms']} ms"
    f" (median {summary['median_response_ms']} ms, max {summary['max_response_ms']} ms)",
    "",
    "## Category breakdown",
    "",
    "| Category | Pass | Total | % |",
    "|---|---|---|---|",
]
for cat, s in summary["by_category"].items():
    lines.append(f"| {cat} | {s['passed']} | {s['total']} | {s['pct']}% |")

fails = [r for r in results if not r["passed"]]
lines += ["", "## Fail hue sawaal (chhupaya nahi hai)", ""]
if fails:
    for r in fails:
        lines.append(f"- #{r['n']} [{r['category']}] {r['question']} "
                     f"— expected {r['expected']}, found={r['found']}, "
                     f"confidence={r['confidence']}")
else:
    lines.append("- Koi nahi. Sab 50 pass.")

lines += ["", "## Saare sawaal", "",
          "| # | Category | Sawaal | Result | Confidence | ms |",
          "|---|---|---|---|---|---|"]
for r in results:
    lines.append(f"| {r['n']} | {r['category']} | {r['question']} | "
                 f"{'PASS' if r['passed'] else 'FAIL'} | {r['confidence']} | {r['ms']} |")
lines += ["", "Dubara chalane ke liye: `python eval.py` "
          "(raw data `eval_results.json` me hai).", ""]

(BASE / "eval_report.md").write_text("\n".join(lines))
print("\n", json.dumps(summary, ensure_ascii=False, indent=2))
