import os
import json
import csv
import time
from dotenv import load_dotenv
from google import genai
from extractor import extract

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
model = os.environ["GEMINI_MODEL"]

rows = []
for line in open("receipts.jsonl", encoding="utf-8"):
    rows.append(json.loads(line))

heldout = []
for r in rows:
    if r["split"] == "heldout":
        heldout.append(r)

fields = ["merchant", "date", "total", "currency"]
total_right = 0
valid_count = 0
table = []

for r in heldout:
    result = extract(r["receipt_text"], client, model)
    actual = result["data"]
    if actual is not None:
        valid_count += 1

    right = 0
    if actual is not None:
        for f in fields:
            if actual[f] == r["expected"][f]:
                right += 1
    total_right += right

    table.append({
        "id": r["id"],
        "expected": json.dumps(r["expected"]),
        "actual": json.dumps(actual),
        "error": result["error"],
        "fields_right": right,
    })
    print(r["id"], "fields right:", right, "| error:", result["error"])
    time.sleep(4)

print("Valid answers:", valid_count, "out of", len(heldout))
print("Correct fields:", total_right, "out of", len(heldout) * 4)

with open("results_final.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "expected", "actual", "error", "fields_right"])
    writer.writeheader()
    writer.writerows(table)
