import os
import datetime
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError
from google import genai

load_dotenv()

class Person(BaseModel):
    name: str
    date: datetime.date | None = None

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Extract the name and date: 'Ayesha met us on 2026-03-14.'",
    config={
        "response_mime_type": "application/json",
        "response_schema": Person,
    },
)
print(resp.parsed)

# Test invalid output locally, with no API call
try:
    Person.model_validate_json('{"name": "Ali", "date": "next Tuesday"}')
except ValidationError as e:
    print("Caught invalid output:", e)
