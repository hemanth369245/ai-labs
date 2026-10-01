#!/usr/bin/env bash
# AI Labs — one-shot setup for macOS on Apple Silicon. Safe to re-run any time.
# Usage:  ./setup.sh               install everything + verify
#         ./setup.sh --with-model  also download a small local LLM (llama3.2:3b, ~2 GB)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PULL_MODEL=0
for arg in "$@"; do
  case "$arg" in
    --with-model) PULL_MODEL=1 ;;
    -h|--help) sed -n '2,4p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg (try --help)"; exit 1 ;;
  esac
done

bold() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }
ok()   { printf '   \033[32m✓\033[0m %s\n' "$*"; }
warn() { printf '   \033[33m!\033[0m %s\n' "$*"; }
die()  { printf '\n\033[31m✗ %s\033[0m\n' "$*"; exit 1; }

[[ "$(uname -s)" == "Darwin" ]] || die "This script is for macOS."
[[ "$(uname -m)" == "arm64" ]] || warn "Not Apple Silicon: continuing, but the GPU (MPS) check will fail."
[[ $EUID -ne 0 ]] || die "Don't run this with sudo. Run it as your normal user."

# ---------------------------------------------------------------------------
bold "1/7 Xcode Command Line Tools"
if xcode-select -p >/dev/null 2>&1; then
  ok "installed"
else
  xcode-select --install >/dev/null 2>&1 || true
  die "A macOS dialog opened to install Command Line Tools. Finish it, then re-run ./setup.sh"
fi

# ---------------------------------------------------------------------------
bold "2/7 Homebrew"
if ! command -v brew >/dev/null 2>&1 && [[ -x /opt/homebrew/bin/brew ]]; then
  eval "$(/opt/homebrew/bin/brew shellenv)"
fi
if command -v brew >/dev/null 2>&1; then
  ok "$(brew --version | head -1)"
else
  cat <<'MSG'

   Homebrew isn't installed. It needs your Mac password, so run this yourself:

     /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

   When it finishes, run the two "Next steps" commands it prints (they add brew
   to your PATH), open a new Terminal window, and re-run ./setup.sh
MSG
  exit 1
fi

# ---------------------------------------------------------------------------
bold "3/7 Command-line tools"
# uv: Python + packages | kubernetes-cli: kubectl | kind: local K8s clusters
# ollama: local LLMs    | k9s: K8s TUI           | jq: JSON on the CLI
brew_install() {
  if brew list --formula "$1" >/dev/null 2>&1; then ok "$1 (already installed)"
  elif brew install "$1" >/dev/null; then ok "$1"
  else warn "couldn't install $1, try: brew install $1"; return 1; fi
}
brew_install uv || die "uv is required, fix the error above and re-run."
for f in git kubernetes-cli helm kind k9s ollama jq; do brew_install "$f" || true; done

# ---------------------------------------------------------------------------
bold "4/7 Apps: container runtime + VS Code"
if [[ -d /Applications/OrbStack.app || -d /Applications/Docker.app ]] || command -v colima >/dev/null 2>&1; then
  ok "container runtime already installed ($( [[ -d /Applications/OrbStack.app ]] && echo OrbStack || { [[ -d /Applications/Docker.app ]] && echo 'Docker Desktop' || echo Colima; } ))"
elif brew install --cask orbstack >/dev/null; then
  ok "OrbStack (lightweight Docker for Apple Silicon)"
else
  warn "couldn't install OrbStack, install it from https://orbstack.dev or use: brew install colima docker"
fi

if [[ -d "/Applications/Visual Studio Code.app" ]]; then ok "VS Code (already installed)"
elif brew install --cask visual-studio-code >/dev/null; then ok "VS Code"
else warn "couldn't install VS Code, get it from https://code.visualstudio.com"; fi

CODE_BIN="$(command -v code || true)"
[[ -z "$CODE_BIN" && -x "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code" ]] && \
  CODE_BIN="/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"
if [[ -n "$CODE_BIN" ]]; then
  for ext in ms-python.python ms-toolsai.jupyter charliermarsh.ruff ms-kubernetes-tools.vscode-kubernetes-tools; do
    "$CODE_BIN" --install-extension "$ext" >/dev/null 2>&1 && ok "VS Code extension: $ext" || warn "extension $ext failed"
  done
fi

# ---------------------------------------------------------------------------
bold "5/7 Python 3.12 + Phase 0 environment"
uv python install 3.12
cd "$ROOT/phase-0-foundations"
uv sync
ok "virtual environment at phase-0-foundations/.venv"
uv run python -m ipykernel install --user --name ai-labs-phase0 \
  --display-name "AI Labs · Phase 0 (py3.12)" >/dev/null
ok "Jupyter kernel 'AI Labs · Phase 0' registered"

# ---------------------------------------------------------------------------
bold "6/7 Ollama (local LLM server)"
if command -v ollama >/dev/null 2>&1; then
  brew services start ollama >/dev/null 2>&1 && ok "ollama running in the background (stop: brew services stop ollama)" \
    || warn "couldn't start ollama, try: brew services start ollama"
  if [[ $PULL_MODEL -eq 1 ]]; then
    for _ in {1..20}; do curl -fs http://127.0.0.1:11434/api/version >/dev/null 2>&1 && break; sleep 1; done
    ollama pull llama3.2:3b && ok "model llama3.2:3b downloaded"
  else
    ok "skipping model download (re-run with --with-model, or later: ollama pull llama3.2:3b)"
  fi
fi

# ---------------------------------------------------------------------------
bold "7/7 Verify"
[[ -d "$ROOT/.git" ]] || { git -C "$ROOT" init -q -b main && ok "git repo initialised"; }
[[ -f "$ROOT/.env" ]] || { cp "$ROOT/.env.example" "$ROOT/.env" && ok "created .env (add your API keys there later)"; }
uv run python verify_env.py

cat <<'MSG'

All set. Next:
  1. Open OrbStack once from Applications so it can finish setup (Docker for later phases).
  2. Start learning:   cd phase-0-foundations && uv run jupyter lab
     or open the "AI labs" folder in VS Code and pick the ".venv" interpreter.
  3. When you reach Phase 2:  ./scripts/k8s-up.sh   (local Kubernetes cluster)
MSG
