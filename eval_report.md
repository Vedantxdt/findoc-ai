# FinDoc AI — Evaluation Report (50 sawaal)

4 sample documents (sab SAMPLE/fictional) par test. Bina API key,
extractive mode. Har answerable sawaal ke expected number pehle se
likhe the; jawab me wo mila tabhi PASS. Unanswerable sawaal me
system ne mana kiya tabhi PASS — guess karna FAIL hai.

> Imaandari wali baat: ye 3-page ke chhote sample documents hain,
> isliye score uncha hai. Asli 200-page annual report par score
> kam hoga. Ye number sirf is test set ke liye hai.

## Headline numbers

- **Overall accuracy: 50/50 = 100.0%**
- Answerable sawaal: 40/40 = 100.0%
- **Refusal correctness (galat jawab roke): 10/10 = 100.0%**
- Avg response time: 3.6 ms (median 3.4 ms, max 6.0 ms)

## Category breakdown

| Category | Pass | Total | % |
|---|---|---|---|
| compare | 8 | 8 | 100.0% |
| english | 14 | 14 | 100.0% |
| hindi | 10 | 10 | 100.0% |
| hinglish | 8 | 8 | 100.0% |
| unanswerable | 10 | 10 | 100.0% |

## Fail hue sawaal (chhupaya nahi hai)

- Koi nahi. Sab 50 pass.

## Saare sawaal

| # | Category | Sawaal | Result | Confidence | ms |
|---|---|---|---|---|---|
| 1 | english | What was the total revenue of the company? | PASS | 0.351 | 5.1 |
| 2 | english | What dividend per share did the Board recommend? | PASS | 0.223 | 3.5 |
| 3 | english | How many people did the company employ? | PASS | 0.317 | 3.1 |
| 4 | english | What was the capital expenditure during the year? | PASS | 0.384 | 3.1 |
| 5 | english | By how much did export revenue increase? | PASS | 0.24 | 3.6 |
| 6 | english | What was the operating profit EBITDA? | PASS | 0.376 | 3.1 |
| 7 | english | What was the net profit margin? | PASS | 0.563 | 3.1 |
| 8 | english | What was the total debt of the company? | PASS | 0.258 | 3.6 |
| 9 | english | What was the cash and bank balance? | PASS | 0.159 | 3.1 |
| 10 | english | Steel and aluminium form what percent of input cost? | PASS | 0.245 | 3.1 |
| 11 | english | Top five customers account for what percent of revenue? | PASS | 0.379 | 3.7 |
| 12 | english | How many new customers were added during the year? | PASS | 0.315 | 3.3 |
| 13 | english | What is the total demand raised in this notice? | PASS | 0.507 | 2.9 |
| 14 | english | What is the TDS rate on professional fees under Section 194J? | PASS | 0.516 | 4.5 |
| 15 | hindi | कंपनी का मुनाफा कितना था? | PASS | 0.424 | 3.6 |
| 16 | hindi | कंपनी की आय कितनी थी? | PASS | 0.319 | 3.5 |
| 17 | hindi | कंपनी पर कर्ज कितना था? | PASS | 0.266 | 4.4 |
| 18 | hindi | लाभांश कितना दिया गया? | PASS | 0.325 | 3.4 |
| 19 | hindi | कर्मचारी कितने थे? | PASS | 0.214 | 3.3 |
| 20 | hindi | निर्यात कितना बढ़ा? | PASS | 0.178 | 3.3 |
| 21 | hindi | जुर्माना कितना लगाया गया है? | PASS | 0.257 | 3.1 |
| 22 | hindi | सुनवाई की तारीख क्या है? | PASS | 0.289 | 3.1 |
| 23 | hindi | कटौती की दर क्या है किराए पर? | PASS | 0.426 | 4.4 |
| 24 | hindi | पिछले साल कंपनी का मुनाफा कितना था? | PASS | 0.285 | 3.8 |
| 25 | hinglish | Company ka munafa kitna tha? | PASS | 0.424 | 3.4 |
| 26 | hinglish | Company ki kamai kitni thi? | PASS | 0.319 | 3.6 |
| 27 | hinglish | Karz kitna bacha hai company par? | PASS | 0.304 | 2.8 |
| 28 | hinglish | Reply bhejne ki last date kya hai? | PASS | 0.443 | 3.0 |
| 29 | hinglish | Total demand kitna hai notice me? | PASS | 0.507 | 3.6 |
| 30 | hinglish | Jurmana kitna lagega? | PASS | 0.257 | 3.3 |
| 31 | hinglish | Professional fees par katauti kitni hai? | PASS | 0.274 | 3.3 |
| 32 | hinglish | PAN nahi diya to katauti kitni hogi? | PASS | 0.251 | 3.4 |
| 33 | compare | What was the total revenue in both years? | PASS | 0.374 | 6.0 |
| 34 | compare | What was the net profit in both years? | PASS | 0.561 | 4.4 |
| 35 | compare | Dono saal me company ka munafa kitna tha? | PASS | 0.273 | 4.9 |
| 36 | compare | दोनों साल की आय कितनी थी? | PASS | 0.315 | 5.3 |
| 37 | compare | What was the total debt in both years? | PASS | 0.252 | 5.2 |
| 38 | compare | How many employees were there in both years? | PASS | 0.308 | 4.8 |
| 39 | compare | What dividend was recommended in both years? | PASS | 0.244 | 4.1 |
| 40 | compare | Dono saal me karz kitna tha? | PASS | 0.233 | 4.3 |
| 41 | unanswerable | What is the capital of France? | PASS | 0.2 | 2.5 |
| 42 | unanswerable | Who won the cricket world cup? | PASS | 0.0 | 3.4 |
| 43 | unanswerable | What is the share price today? | PASS | 0.148 | 2.9 |
| 44 | unanswerable | कंपनी के CEO का नाम क्या है? | PASS | 0.207 | 2.6 |
| 45 | unanswerable | What is the weather in Mumbai tomorrow? | PASS | 0.125 | 2.8 |
| 46 | unanswerable | Mera PAN card number kya hai? | PASS | 0.0 | 2.8 |
| 47 | unanswerable | Income tax slab for senior citizens kya hai? | PASS | 0.162 | 2.8 |
| 48 | unanswerable | How do I file my personal ITR online? | PASS | 0.0 | 2.5 |
| 49 | unanswerable | What is the capital of France? | PASS | 0.231 | 3.6 |
| 50 | unanswerable | Dono saal me share price kitna tha? | PASS | 0.238 | 3.3 |

Dubara chalane ke liye: `python eval.py` (raw data `eval_results.json` me hai).
