import httpx

messages = [{"role": "system", "content": "You are a senior SRE."}]
while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break
    messages.append({"role": "user", "content": user_input})

    payload = {
    "model": "llama3.2",
    "messages": messages,
    "stream": False,
    "options": {"temperature": 0, "num_ctx": 256},
    }
    response = httpx.post("http://localhost:11434/api/chat", json=payload, timeout=60)
    response.raise_for_status()
    data = response.json()
    reply = data["message"]["content"]
    print(f"bot: {reply}")
    print(f"tokens in: {data['prompt_eval_count']}, tokens out: {data['eval_count']}")
    messages.append({"role": "assistant", "content": reply})
