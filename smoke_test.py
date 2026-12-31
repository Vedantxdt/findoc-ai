"""
Smoke test — tests the full flow without starting a server.
Run: python smoke_test.py
Part 1: English, Hindi, refusal, upload.
Part 2: compare metrics + % change, compare questions across both documents.
"""

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def check(name, condition, detail=""):
    print(("PASS" if condition else "FAIL"), "-", name, detail)
    assert condition, name


health = client.get("/health").json()
check("health", health["status"] == "ok", str(health))

samples = client.get("/samples").json()["samples"]
check("samples list", len(samples) == 4, str([s["name"] for s in samples]))

doc = client.post("/load-sample/annual-report-sample.pdf").json()
check("sample load", doc["pages"] == 3 and doc["chunks"] > 0, str(doc))

# 1. English question
r = client.post("/ask", json={"doc_id": doc["doc_id"],
                              "question": "What was the total revenue of the company?"}).json()
print("\nQ1 (English):", r["answer"][:160])
print("   citations:", [(c["page"], c["snippet"][:60]) for c in r["citations"]],
      "| confidence:", r["confidence"], "| ms:", r["response_ms"])
check("english answer found", r["found"] and "4,820" in r["answer"])
check("english citations", len(r["citations"]) > 0 and all(c["page"] >= 1 for c in r["citations"]))

# 2. Hindi question
r = client.post("/ask", json={"doc_id": doc["doc_id"],
                              "question": "कंपनी का मुनाफा कितना था?"}).json()
print("\nQ2 (Hindi):", r["answer"][:160])
print("   citations pages:", [c["page"] for c in r["citations"]],
      "| confidence:", r["confidence"])
check("hindi answer found", r["found"] and "486" in r["answer"])

# 3. Answer not in the document -> no guessing, clear refusal
r = client.post("/ask", json={"doc_id": doc["doc_id"],
                              "question": "What is the capital of France?"}).json()
print("\nQ3 (unanswerable):", r["answer"], "| confidence:", r["confidence"])
check("dont-know behaviour", not r["found"] and r["citations"] == [])

# 4. Upload test (upload the GST sample)
with open("samples/gst-notice-sample.pdf", "rb") as f:
    up = client.post("/upload", files={"file": ("gst-notice-sample.pdf", f,
                                                "application/pdf")}).json()
r = client.post("/ask", json={"doc_id": up["doc_id"],
                              "question": "Reply bhejne ki last date kya hai?"}).json()
print("\nQ4 (upload + Hinglish):", r["answer"][:160])
print("   citations pages:", [c["page"] for c in r["citations"]])
check("upload + date answer", r["found"] and "15 January 2027" in r["answer"])

# 5. Compare mode: FY 2024-25 (A) vs FY 2025-26 (B), table se numbers
old = client.post("/load-sample/annual-report-fy25-sample.pdf").json()
check("fy25 sample load", old["pages"] == 3 and "revenue" in old["metrics_found"],
      str(old["metrics_found"]))
cmp_r = client.post("/compare", json={"doc_id_a": old["doc_id"],
                                      "doc_id_b": doc["doc_id"]}).json()
rows = {row["key"]: row for row in cmp_r["rows"]}
print("\nCompare rows:")
for row in cmp_r["rows"]:
    print(f"   {row['key']}: {row['a']['value']} -> {row['b']['value']} "
          f"({row['change_pct']}%, {row['direction']}, good={row['good']}) "
          f"pages {row['a']['page']}/{row['b']['page']}")
check("compare revenue", rows["revenue"]["a"]["value"] == 4105
      and rows["revenue"]["b"]["value"] == 4820
      and rows["revenue"]["change_pct"] == 17.4)
check("compare net profit", rows["net_profit"]["a"]["value"] == 372
      and rows["net_profit"]["b"]["value"] == 486
      and rows["net_profit"]["change_pct"] == 30.6)
check("compare margin", rows["net_margin"]["a"]["value"] == 9.1
      and rows["net_margin"]["b"]["value"] == 10.1)
check("compare debt down is good", rows["total_debt"]["change_pct"] == -14.2
      and rows["total_debt"]["direction"] == "down"
      and rows["total_debt"]["good"] is True)
check("compare citations page 2", all(
    row["a"]["page"] == 2 and row["b"]["page"] == 2 for row in cmp_r["rows"]))

# 6. Compare question: one question, answer + proof from both documents
r = client.post("/compare/ask", json={
    "doc_id_a": old["doc_id"], "doc_id_b": doc["doc_id"],
    "question": "What was the total revenue and net profit of the company?"}).json()
docs_cited = {c["document"] for c in r["citations"]}
print("\nQ5 (compare English): found", r["found"], "| cited docs:", docs_cited,
      "| confidence:", r["confidence"])
check("compare ask cites both docs", r["found"] and len(docs_cited) == 2
      and "4,105" in r["answer"] and "4,820" in r["answer"])

# 7. Compare question in Hinglish
r = client.post("/compare/ask", json={
    "doc_id_a": old["doc_id"], "doc_id_b": doc["doc_id"],
    "question": "Dono saal me company ka munafa kitna tha?"}).json()
print("Q6 (compare Hinglish): found", r["found"],
      "| cited docs:", {c["document"] for c in r["citations"]})
check("compare ask hinglish", r["found"]
      and len({c["document"] for c in r["citations"]}) == 2)

# 8. No guessing in compare either: refuse when neither document has it
r = client.post("/compare/ask", json={
    "doc_id_a": old["doc_id"], "doc_id_b": doc["doc_id"],
    "question": "What is the capital of France?"}).json()
print("Q7 (compare unanswerable):", r["answer"])
check("compare dont-know", not r["found"] and r["citations"] == [])

print("\nAll smoke tests passed.")
