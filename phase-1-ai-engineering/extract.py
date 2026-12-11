import httpx   
from pydantic import BaseModel, ValidationError

class Incident(BaseModel):
    service: str
    severity: str
    summary: str

log_line = "2026-12-08 03:12 ERROR payment-api: connection pool exhausted, 500s on /checkout"

prompt = f"""Extract an incident from this log line.
severity must be one of: low, medium, high.

Log: {log_line}"""

payload = {
    "model": "llama3.2",
    "messages": [{"role": "system", "content": prompt}],
    "format": Incident.model_json_schema(),
    "stream": False,
    "options": {"temperature": 0},
}
response = httpx.post("http://localhost:11434/api/chat", json=payload, timeout=60)
response.raise_for_status()
reply = response.json()["message"]["content"] 
print("Model output:", reply)

try:
    incident = Incident.model_validate_json(reply)
    print("service: ", incident.service)
    print("severity:", incident.severity)
    print("summary: ", incident.summary)
except ValidationError as e:
    print("Model returned bad data:")
    print(e)