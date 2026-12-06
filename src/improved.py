import os
import json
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

dev = []
for r in rows:
    if r["split"] == "dev":
        dev.append(r)

valid_count = 0
correct_fields = 0
results = []

for r in dev:
    result = extract(r["receipt_text"], client, model)
    actual = result["data"]
    if actual is not None:
        valid_count += 1

    fields_right = 0
    if actual is not None:
        for key in ["merchant", "date", "total", "currency"]:
            if actual[key] == r["expected"][key]:
                fields_right += 1
    correct_fields += fields_right

    results.append({"id": r["id"], "expected": r["expected"], "actual": actual,
                    "error": result["error"], "fields_right": fields_right})
    print(r["id"], "fields right:", fields_right, "| error:", result["error"])
    time.sleep(4)

print("Valid answers:", valid_count, "out of", len(dev))
print("Correct fields:", correct_fields, "out of", len(dev) * 4)

json.dump(results, open("results_improved.json", "w"), indent=2)
