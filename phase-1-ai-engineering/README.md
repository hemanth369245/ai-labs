# Phase 1 — Talking to LLMs from code

Ten small Python scripts that call a local model (Ollama, `llama3.2`) and a hosted model (Claude) directly over their APIs, with no frameworks. They cover chat memory, sampling settings, context windows, structured output, streaming, and a local-vs-hosted comparison.

This is the first phase of a 60-day project to build a runbook Q&A assistant that runs on Kubernetes, with tracing and evals. Daily notes are in [LOG.md](LOG.md).

## Scripts

| Script | What it does |
| --- | --- |
| `chat.py` | Sends one prompt to Ollama's `/api/chat` and prints the reply and output token count |
| `chat_loop.py` | Interactive chat that keeps a `messages` history and resends it every turn |
| `chat_tuned.py` | Adds a system prompt, `temperature` and `num_predict` (max output tokens) |
| `chat_tokens.py` | Prints tokens in and out per turn; shrinks `num_ctx` to show the context window overflowing |
| `extract.py` | Turns a raw log line into a validated `Incident` (service, severity, summary) using a JSON schema and Pydantic |
| `chat_stream.py` | Streams the reply token by token |
| `chat_any.py` | One interface, two providers: `ask_ollama()` and `ask_claude()` both return `(text, output_tokens)` |
| `compare.py` | Runs 5 tricky prompts through both models and times each call |

## How to run

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com) with `llama3.2` pulled.

```bash
cd phase-1-ai-engineering
uv sync

uv run chat.py                     # local model only
uv run chat_loop.py                # type `quit` to exit
uv run extract.py
```

Claude calls need an Anthropic API key. Put `ANTHROPIC_API_KEY=...` in the repo-root `.env`, which is git-ignored, and load it per command:

```bash
uv run chat_any.py ollama
uv run --env-file ../.env chat_any.py claude
uv run --env-file ../.env compare.py
```

## Results: local vs hosted

Five tricky prompts, `llama3.2` (local, 3B) vs `claude-haiku-4-5`:

| Prompt | llama3.2 | Claude Haiku 4.5 | llama3.2 (s) | Claude (s) |
| --- | --- | --- | --- | --- |
| r's in "strawberry" | Wrong (2) | Right (3) | 1.07 | 1.20 |
| CrashLoopBackOff: first 3 commands | Partly (missed `logs --previous`) | Right | 3.62 | 3.23 |
| Is 9.11 bigger than 9.9? | Wrong | Right | 0.45 | 1.01 |
| 5 largest files under /var/log | Wrong (broken command) | Right | 4.24 | 2.15 |
| Kubernetes 1.99 (doesn't exist) | Right (said it didn't know) | Right | 0.47 | 2.14 |

The local model scored 1.5/5 and Claude scored 5/5. Claude also generated about twice as many tokens per second (84 vs 43 on the longest answer). The local model was faster only on very short replies. Its wrong bash command was explained confidently, which is why later phases add evals.

**When to use which:** local for cheap, private, simple tasks and fast dev loops; hosted when correctness matters, such as counting, numeric comparison, or commands someone will run.

## What I learned

- **Models are stateless.** "Memory" is the `messages` list the app resends on every call, like session state sent with each request to a stateless service.
- **Context windows overflow silently.** Each turn resends the whole history, so input tokens, latency and cost keep growing until the oldest messages are dropped without an error.
- **Treat LLM output as untrusted input.** Constraining output with a JSON schema and validating it with Pydantic turns free text into data that code can safely act on.
- **Streaming changes perceived latency, not total time.** Users see the first words almost immediately.
- **Hide providers behind one interface.** When both functions return the same shape, switching models is a one-word change. That's the basis for fallbacks later.
