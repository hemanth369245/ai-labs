import time
from chat_any import ask_ollama, ask_claude

PROMPTS = [
    "How many r's are in the word 'strawberry'?",
    "A pod is in CrashLoopBackOff. List the first 3 commands you'd run, in order.",
    "Is 9.11 bigger than 9.9?",
    "Write a one-line bash command to find the 5 largest files under /var/log.",
    "What did Kubernetes release in version 1.99?",
]

for prompt in PROMPTS:
    print("=" * 40)
    print(f"Prompt: {prompt}")
    for name, fn in [("Ollama", ask_ollama), ("Claude", ask_claude)]:
        start_time = time.time()
        reply, tokens = fn(prompt)
        elapsed_time = time.time() - start_time
        print(f"[{name}] {reply}")
        print(f"output tokens: {tokens}, elapsed time: {elapsed_time:.2f} seconds")