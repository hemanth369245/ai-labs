#!/usr/bin/env bash
# Create (or reuse) the local "ai-labs" kind cluster. Needs Docker running (open OrbStack first).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker info >/dev/null 2>&1 || { echo "Docker isn't running. Open OrbStack (or Docker Desktop) and retry."; exit 1; }
if kind get clusters 2>/dev/null | grep -qx ai-labs; then
  echo "Cluster 'ai-labs' already exists."
else
  kind create cluster --config "$HERE/kind-config.yaml"
fi
kubectl config use-context kind-ai-labs >/dev/null
kubectl get nodes
