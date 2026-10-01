# AI Labs

Hands-on workspace for the AI Engineering → MLOps → AIOps roadmap. One folder per phase,
each with its own isolated Python environment managed by [uv](https://docs.astral.sh/uv/).

## First-time setup (Mac, Apple Silicon)

```bash
cd ~/"AI labs"
./setup.sh                 # add --with-model to also download a small local LLM
```

The script is safe to re-run. It stops and tells you what to do if it needs something only
you can do (installing Xcode tools or Homebrew, which ask for your password).

| Installed | Why |
|---|---|
| uv + Python 3.12 | Python versions, virtual envs, packages: no sudo, no system Python |
| PyTorch, scikit-learn, pandas, Jupyter | Phase 0 ML foundations (PyTorch runs on the M4 GPU via MPS) |
| git, VS Code + Python/Jupyter/Ruff/K8s extensions | Editing and version control |
| OrbStack | Docker for Apple Silicon (skipped if you already have Docker Desktop or Colima) |
| kubectl, helm, kind, k9s | Local Kubernetes for Phase 2 |
| Ollama | Run open LLMs locally for free in Phase 1 |

## Layout

```
setup.sh                 one-shot installer
scripts/k8s-up.sh        create local kind cluster "ai-labs" (k8s-down.sh to delete)
phase-0-foundations/     Python + ML + PyTorch   ← start here
phase-1-ai-engineering/  LLM apps, RAG, evals
phase-2-mlops/           MLOps / LLMOps on K8s
phase-3-aiops/           ML for operations
.env                     API keys (git-ignored, created from .env.example)
```

## Daily use

```bash
cd phase-0-foundations
uv run jupyter lab       # or open the folder in VS Code and choose the .venv interpreter
```

## Notes for an M4 Air

- RAM is the constraint, not compute: stop the kind cluster (`./scripts/k8s-down.sh`) and
  Ollama (`brew services stop ollama`) when you're not using them.
- Local LLMs: 3B–8B models (llama3.2:3b, qwen2.5:7b) run fine. Use cloud GPUs for vLLM and anything bigger.
- vLLM and the NVIDIA GPU Operator need NVIDIA GPUs, so that part of Phase 2 runs on EKS, not locally.
