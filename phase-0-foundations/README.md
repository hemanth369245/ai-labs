# Phase 0 — ML & Python foundations (Weeks 1–6)

```bash
uv run jupyter lab          # notebooks in ./notebooks
uv run python verify_env.py # re-check the environment
uv add xgboost              # add a package (updates pyproject.toml + uv.lock)
uv run pytest               # run tests
```

PyTorch uses the M4 GPU through `device = "mps"`.
Datasets go in `./data` (git-ignored).
Milestone project: readmission-style prediction on a tabular healthcare dataset, properly evaluated.
