# LOG

## 2026-12-06 · Day 1 — Local LLM running
- Ollama installed, `llama3.2` pulled and chatting in the terminal. Repo and LOG.md created.
- Next: call the model from Python.

## 2026-12-06 · Day 2 — `chat.py`
- Sent one prompt to Ollama's `/api/chat` with `httpx` and printed the reply and output token count.
- Answer lives at `data["message"]["content"]`; output tokens at `data["eval_count"]`.
- Gotchas: the file was unsaved (0 bytes), so nothing printed. The `VIRTUAL_ENV ... does not match` warning came from the phase-0 venv still being active; fixed with `deactivate`.
- Next: a chat loop with history.

## 2026-12-07 · Day 3 — `chat_loop.py`
- `while True` loop that keeps a `messages` list and resends the whole list every turn; `quit` exits.
- Memory lives in my `messages` list, not in the model. The model is stateless, like an HTTP API.
- Next: system prompt, temperature and max tokens.

## 2026-12-07 · Day 4 — `chat_tuned.py`
- Added a system prompt ("senior SRE, max 2 sentences") and `options: {temperature, num_predict}`.
- temperature 0 vs 1: TODO — what I saw
- num_predict 10: TODO — what I saw
- pirate system prompt: TODO — what I saw
- Next: Day 5, watch tokens grow and the context window overflow (`chat_tokens.py`).

## 2026-12-08 · Day 5 — `chat_tokens.py`
- Printed `prompt_eval_count` (tokens in) and `eval_count` (tokens out) every turn; set `num_ctx` to shrink the context window.
- Tokens in grows every turn because the whole history is resent each call.
- num_ctx 256, tokens in per turn: TODO — numbers I saw; remembered my name? TODO
- num_ctx 4096, tokens in per turn: TODO — numbers I saw; remembered my name? TODO
- Why long chats get slower and cost more: every turn resends the full history, so tokens in (and time and cost per call) keep growing until the window overflows and the oldest messages are silently dropped.
- Next: Day 6, make the model return JSON and validate it with Pydantic.

## 2026-12-08 · Day 6 — `extract.py`
- Defined an `Incident` Pydantic model (service, severity, summary) and passed `Incident.model_json_schema()` as Ollama's `format`, so the model can only return JSON in that shape.
- Log line `ERROR payment-api: connection pool exhausted, 500s on /checkout` → `{"service": "payment-api", "severity": "high", "summary": "Connection pool exhausted, 500s on /checkout"}`, validated with `Incident.model_validate_json()`.
- Wrapped validation in `try/except ValidationError` so bad output prints a clean error instead of crashing.
- Without `format`: TODO — what the raw reply looked like and whether validation failed
- Why validate: LLM output is untrusted input; check the shape before any code acts on it.
- Next: Day 7, stream tokens as they arrive.

## 2026-12-08 · Day 7 — `chat_stream.py`
- Set `"stream": True` and read the response with `httpx.stream(...)` + `iter_lines()`: Ollama sends one JSON chunk per line, each with a small piece of text.
- Printed each piece with `end="", flush=True` so the answer appears word by word; the last chunk has `"done": true` plus stats (616 output tokens for the liveness vs readiness question).
- TTFT (time to first token): TODO — add the timer, record TTFT vs total time
- Why streaming feels faster: total time is about the same, but the user sees the first words almost immediately instead of waiting for the whole answer.
- Next: Day 8, make the same script work with a hosted model (Claude or OpenAI) as well as local Ollama.

## 2026-12-09 · Day 8 — `chat_any.py`
- One script, two providers: `ask_ollama()` (local llama3.2 over httpx) and `ask_claude()` (anthropic SDK, `claude-haiku-4-5`). Both take a prompt and return `(text, output_tokens)`, so the rest of the script doesn't care which model answered.
- Switch = `sys.argv[1]`: `uv run chat_any.py ollama` or `uv run --env-file ../.env chat_any.py claude`. API key lives in the git-ignored `.env`, never in code.
- Ollama answer to the liveness probe question: one sentence, 36 output tokens.
- Claude answer: TODO — paste the reply + token count, and compare quality/speed with Ollama
- Bug hit: a trailing comma after the payload dict (`{...},`) made it a tuple, so httpx sent a JSON array and Ollama returned 400 Bad Request.
- Next: Day 9, 5 tricky prompts, local vs hosted, log quality and latency.

## 2026-12-09 · Day 9 — `compare.py`
- Ran 5 tricky prompts through `ask_ollama` (llama3.2, local) and `ask_claude` (claude-haiku-4-5), timing each call.

| Prompt | Ollama right? | Claude right? | Ollama s | Claude s |
| --- | --- | --- | --- | --- |
| r's in "strawberry" | No (said 2) | Yes (3) | 1.07 | 1.20 |
| CrashLoopBackOff: first 3 commands | Partly (describe, logs, top; missed `logs --previous`) | Yes (describe, logs, logs --previous) | 3.62 | 3.23 |
| Is 9.11 bigger than 9.9? | No (said yes) | Yes | 0.45 | 1.01 |
| 5 largest files in /var/log | No (`find -exec du` command is broken) | Yes | 4.24 | 2.15 |
| Kubernetes 1.99 (doesn't exist) | Yes (said it doesn't know) | Yes (said it doesn't exist) | 0.47 | 2.14 |

- Score: Ollama 1.5/5, Claude 5/5.
- Speed: Ollama was faster only on very short answers. Throughput on the CrashLoopBackOff answer: Ollama ~43 tokens/s (157 in 3.62s), Claude ~84 tokens/s (271 in 3.23s).
- Neither hallucinated a fake 1.99 release. Claude's answers ran 2–10x longer, so output tokens (cost) are higher.
- Verdict: local for cheap, private, simple tasks and dev loops; hosted when correctness matters (counting, numeric comparison, commands someone will run).
- Bug noticed: importing `chat_any` also ran its bottom code (the extra liveness-probe answer at the top of the output), because there is no `if __name__ == "__main__":` guard yet.
- Next: Day 10, clean up, commit and push, write the README.
