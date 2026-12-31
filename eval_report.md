# FinDoc AI — Evaluation Report (50 questions)

Tested on 4 sample documents (all SAMPLE/fictional). No API key,
extractive mode. Expected numbers for answerable questions were
written in advance; PASS only if they appear in the answer. For
unanswerable questions, PASS only if the system refuses — guessing is a FAIL.

> Honest caveat: these are small 3-page sample documents, which is
> why the score is high. On a real 200-page annual report the score
> will be lower. These numbers apply to this test set only.

## Headline numbers

- **Overall accuracy: 50/50 = 100.0%**
- Answerable questions: 40/40 = 100.0%
- **Refusal correctness (wrong answers blocked): 10/10 = 100.0%**
- Avg response time: 3.5 ms (median 3.2 ms, max 5.8 ms)

## Category breakdown

| Category | Pass | Total | % |
|---|---|---|---|
| compare | 8 | 8 | 100.0% |
| english | 14 | 14 | 100.0% |
| hindi | 10 | 10 | 100.0% |
| hinglish | 8 | 8 | 100.0% |
| unanswerable | 10 | 10 | 100.0% |

## Failed questions (nothing hidden)

- None. All 50 passed.

## All questions

| # | Category | Question | Result | Confidence | ms |
|---|---|---|---|---|---|
| 1 | english | What was the total revenue of the company? | PASS | 0.351 | 5.0 |
| 2 | english | What dividend per share did the Board recommend? | PASS | 0.223 | 3.3 |
| 3 | english | How many people did the company employ? | PASS | 0.317 | 2.9 |
| 4 | english | What was the capital expenditure during the year? | PASS | 0.384 | 3.1 |
| 5 | english | By how much did export revenue increase? | PASS | 0.24 | 3.1 |
| 6 | english | What was the operating profit EBITDA? | PASS | 0.376 | 3.2 |
| 7 | english | What was the net profit margin? | PASS | 0.563 | 3.1 |
| 8 | english | What was the total debt of the company? | PASS | 0.258 | 3.5 |
| 9 | english | What was the cash and bank balance? | PASS | 0.159 | 2.9 |
| 10 | english | Steel and aluminium form what percent of input cost? | PASS | 0.245 | 3.5 |
| 11 | english | Top five customers account for what percent of revenue? | PASS | 0.379 | 3.5 |
| 12 | english | How many new customers were added during the year? | PASS | 0.315 | 4.0 |
| 13 | english | What is the total demand raised in this notice? | PASS | 0.507 | 3.0 |
| 14 | english | What is the TDS rate on professional fees under Section 194J? | PASS | 0.516 | 3.7 |
| 15 | hindi | कंपनी का मुनाफा कितना था? | PASS | 0.424 | 3.3 |
| 16 | hindi | कंपनी की आय कितनी थी? | PASS | 0.319 | 3.3 |
| 17 | hindi | कंपनी पर कर्ज कितना था? | PASS | 0.266 | 2.9 |
| 18 | hindi | लाभांश कितना दिया गया? | PASS | 0.325 | 3.0 |
| 19 | hindi | कर्मचारी कितने थे? | PASS | 0.214 | 3.3 |
| 20 | hindi | निर्यात कितना बढ़ा? | PASS | 0.178 | 4.0 |
| 21 | hindi | जुर्माना कितना लगाया गया है? | PASS | 0.257 | 3.3 |
| 22 | hindi | सुनवाई की तारीख क्या है? | PASS | 0.289 | 3.1 |
| 23 | hindi | कटौती की दर क्या है किराए पर? | PASS | 0.426 | 3.0 |
| 24 | hindi | पिछले साल कंपनी का मुनाफा कितना था? | PASS | 0.285 | 4.0 |
| 25 | hinglish | Company ka munafa kitna tha? | PASS | 0.424 | 2.9 |
| 26 | hinglish | Company ki kamai kitni thi? | PASS | 0.319 | 4.4 |
| 27 | hinglish | Karz kitna bacha hai company par? | PASS | 0.304 | 2.5 |
| 28 | hinglish | Reply bhejne ki last date kya hai? | PASS | 0.443 | 3.2 |
| 29 | hinglish | Total demand kitna hai notice me? | PASS | 0.507 | 2.6 |
| 30 | hinglish | Jurmana kitna lagega? | PASS | 0.257 | 3.1 |
| 31 | hinglish | Professional fees par katauti kitni hai? | PASS | 0.274 | 5.5 |
| 32 | hinglish | PAN nahi diya to katauti kitni hogi? | PASS | 0.251 | 5.4 |
| 33 | compare | What was the total revenue in both years? | PASS | 0.374 | 5.8 |
| 34 | compare | What was the net profit in both years? | PASS | 0.561 | 5.5 |
| 35 | compare | Dono saal me company ka munafa kitna tha? | PASS | 0.273 | 5.3 |
| 36 | compare | दोनों साल की आय कितनी थी? | PASS | 0.315 | 4.0 |
| 37 | compare | What was the total debt in both years? | PASS | 0.252 | 4.6 |
| 38 | compare | How many employees were there in both years? | PASS | 0.308 | 5.2 |
| 39 | compare | What dividend was recommended in both years? | PASS | 0.244 | 3.5 |
| 40 | compare | Dono saal me karz kitna tha? | PASS | 0.233 | 3.7 |
| 41 | unanswerable | What is the capital of France? | PASS | 0.2 | 2.3 |
| 42 | unanswerable | Who won the cricket world cup? | PASS | 0.0 | 2.4 |
| 43 | unanswerable | What is the share price today? | PASS | 0.148 | 2.2 |
| 44 | unanswerable | कंपनी के CEO का नाम क्या है? | PASS | 0.207 | 2.7 |
| 45 | unanswerable | What is the weather in Mumbai tomorrow? | PASS | 0.125 | 2.5 |
| 46 | unanswerable | Mera PAN card number kya hai? | PASS | 0.0 | 3.2 |
| 47 | unanswerable | Income tax slab for senior citizens kya hai? | PASS | 0.162 | 2.1 |
| 48 | unanswerable | How do I file my personal ITR online? | PASS | 0.0 | 2.6 |
| 49 | unanswerable | What is the capital of France? | PASS | 0.231 | 3.2 |
| 50 | unanswerable | Dono saal me share price kitna tha? | PASS | 0.238 | 2.8 |

To run again: `python eval.py` (raw data is in `eval_results.json`).
