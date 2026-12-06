import time
from schema import Receipt

rules = """You extract data from a receipt.
Rules:
- merchant: the shop name. Use null if there is no shop name.
- date: write it as YYYY-MM-DD. Use null if there is no date.
- total: the final amount paid, as a plain number with no commas. Use null if it is missing or unclear.
- Do not use subtotal, tax, cash received or change as the total.
- If two different totals are possible and it is not clear which one is paid, use null.
- currency: a 3-letter code like PKR, USD, EUR. Rs and Rs. mean PKR. Use null if not shown.
- Never guess. If something is not in the receipt, use null.
"""

empty = {"merchant": None, "date": None, "total": None, "currency": None}


def extract(text, client, model, retries=3, wait=10):
    # 1. blank input: do not call the model
    if text is None or text.strip() == "":
        return {"data": dict(empty), "error": None}

    # 2. call the model, retry if the server is busy (503) or rate limited (429)
    response = None
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=rules + "\nReceipt:\n" + text,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": Receipt,
                },
            )
            break
        except Exception as e:
            message = str(e)
            busy = "503" in message or "429" in message
            if busy and attempt < retries - 1:
                time.sleep(wait)
                continue
            return {"data": None, "error": "api error: " + message}

    # 3. empty or refused answer
    if not response.text:
        return {"data": None, "error": "empty or refused response"}

    # 4. check the data (bad JSON, negative total, wrong date...)
    try:
        receipt = Receipt.model_validate_json(response.text)
    except Exception as e:
        return {"data": None, "error": "invalid data: " + str(e)}

    return {"data": receipt.model_dump(mode="json"), "error": None}
