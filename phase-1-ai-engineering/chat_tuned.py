import httpx

messages = [{"role": "system", "content": "You are a senior SRE. Answer in max 2 sentences."}]
while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break
    messages.append({"role": "user", "content": user_input})

    payload = {
    "model": "llama3.2",
    "messages": messages,
    "stream": False,
    "options": {"temperature": 0, "num_predict": 50},
    }
    response = httpx.post("http://localhost:11434/api/chat", json=payload, timeout=60)
    response.raise_for_status()
    reply = response.json()["message"]["content"]
    print(f"bot: {reply}")
    messages.append({"role": "assistant", "content": reply})
