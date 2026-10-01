#!/usr/bin/env bash
# Delete the local cluster to free RAM. Recreate any time with ./scripts/k8s-up.sh
set -euo pipefail
kind delete cluster --name ai-labs
