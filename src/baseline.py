import os
import json
import time
from dotenv import load_dotenv
from google import genai
from schema import Receipt

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
model = os.environ["GEMINI_MODEL"]

# 1. read the receipts
rows = []
for line in open("receipts.jsonl", encoding="utf-8"):
    rows.append(json.loads(line))

# 2. use only the 10 dev receipts
dev = []
for r in rows:
    if r["split"] == "dev":
        dev.append(r)

valid_count = 0
correct_fields = 0
results = []

# 3. go through each receipt
for r in dev:
    prompt = "Get merchant, date, total and currency from this receipt. Reply in JSON.\n" + r["receipt_text"]
    actual = None
    error = None

    try:
        response = client.models.generate_content(model=model, contents=prompt)
        text = response.text.replace("```json", "").replace("```", "").strip()
        receipt = Receipt(**json.loads(text))   # checks the data
        actual = receipt.model_dump(mode="json")
        valid_count += 1
    except Exception as e:
        error = str(e)

    # 4. count correct fields
    fields_right = 0
    if actual is not None:
        for key in ["merchant", "date", "total", "currency"]:
            if actual[key] == r["expected"][key]:
                fields_right += 1
    correct_fields += fields_right

    results.append({"id": r["id"], "expected": r["expected"], "actual": actual,
                    "error": error, "fields_right": fields_right})
    print(r["id"], "fields right:", fields_right, "| error:", error)
    time.sleep(4)   # wait a little so the free tier doesn't block us

print("Valid answers:", valid_count, "out of", len(dev))
print("Correct fields:", correct_fields, "out of", len(dev) * 4)

json.dump(results, open("results_baseline.json", "w"), indent=2)
