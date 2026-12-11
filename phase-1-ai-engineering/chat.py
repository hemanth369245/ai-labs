import httpx

payload = {
    "model": "llama3.2",
    "messages": [
        {"role": "user", "content": "What is a kubernetes liveness probe? One sentence."}

    ],
    "stream": False,
}

response = httpx.post("http://localhost:11434/api/chat", json=payload, timeout=60)
response.raise_for_status()

data = response.json()

print(data["message"]["content"])
print("output tokens:", data["eval_count"])