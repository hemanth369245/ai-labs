import sys
import httpx
import anthropic

PROMPT = "What is Kubernetes liveness probe? One sentence."

def ask_ollama(prompt):
    payload = {
        "model": "llama3.2",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    response = httpx.post("http://localhost:11434/api/chat", json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()
    return data["message"]["content"], data["eval_count"]

def ask_claude(prompt):
    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-haiku-4-5",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    return text, response.usage.output_tokens

 
if __name__ == "__main__":
    provider = sys.argv[1] if len(sys.argv) > 1 else "ollama"  
    if provider == "claude":
        reply, tokens = ask_claude(PROMPT)
    else:
        reply, tokens = ask_ollama(PROMPT)

    print(f"[{provider}] {reply}")
    print("output tokens:", tokens)