# Receipt Information Extractor (Week 1)

This program reads receipt text, asks a Gemini model for the merchant, date, total and currency, and checks the answer with Pydantic. If something is missing in the receipt, the answer is null. Nothing is guessed.

## Setup
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Put your own free Gemini API key in the .env file.

## How to run
```
python src/baseline.py
python src/improved.py
python src/final_eval.py
python -m pytest
```

## Data
receipts.jsonl has 15 made-up receipts: 10 for development and 5 held-out. They include normal receipts, missing dates, unclear totals and blank input.

## Results
| Run | Receipts | Valid answers | Correct fields |
|---|---|---|---|
| Baseline (simple prompt) | 10 dev | 7/10 | 28/40 |
| Improved (rules + structured output) | 10 dev | 10/10 | 40/40 |
| Final (held-out) | 5 held-out | 5/5 | 20/20 |

Tests: 7 passed (they use a fake model, so no API calls).

Why the baseline failed: the date came as "11 March 2026", the currency came as "Rs.", the total came as "2,350", and the blank input gave no JSON. The schema rejected all of these.

Result files: results_baseline.json, results_improved.json, results_final.csv.

## How errors are handled
- Blank input: the model is not called, all fields are null.
- Negative total: rejected by the schema.
- Timeout, empty answer, refusal, bad JSON: saved as an error message, the program does not crash.
- Server busy (503) or rate limit (429): the program tries again up to 3 times.

## Two remaining failure risks
1. Confusing totals: if a receipt has several amounts and it is not clear which one was paid, the model may pick the wrong one.
2. Strange date formats: a date like 05/06/26 can mean 5 June or 6 May, so the model may read it wrongly.

## Known limits
- Only 15 made-up receipts, so the scores are not very strong proof.
- The held-out set is small, and I wrote the rules knowing the types of cases in it, so 20/20 is not a fully blind test.
- Only one model on the free tier. It sometimes returns 503.

## Credits
Videos by Dave Ebbelaar, Gemini API docs, Pydantic docs.