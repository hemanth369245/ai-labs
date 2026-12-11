import httpx
import json

payload = {
    "model": "llama3.2",
    "messages": [
        {"role": "user", "content": "Explain Kubernetes liveness vs readiness probes."}

    ],
    "stream": True,
}

with httpx.stream("POST", "http://localhost:11434/api/chat", json=payload, timeout=60) as response:

    for lines in response.iter_lines():
        chunk = json.loads(lines)
        print(chunk["message"]["content"], end="", flush=True)
        if chunk["done"]:
            print("\noutput tokens:", chunk["eval_count"])
            break
