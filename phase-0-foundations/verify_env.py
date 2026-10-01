"""Smoke test for the Phase 0 environment. Run with:  uv run python verify_env.py"""

import platform
import sys
import time

failures: list[str] = []


def step(name: str):
    def wrap(fn):
        try:
            detail = fn()
            print(f"  \033[32m✓\033[0m {name}" + (f"  ({detail})" if detail else ""))
        except Exception as exc:  # noqa: BLE001 - we want every failure reported
            failures.append(name)
            print(f"  \033[31m✗\033[0m {name}: {exc}")
        return fn
    return wrap


print(f"\nPython {platform.python_version()} on {platform.system()} {platform.machine()}\n")


@step("core libraries import")
def _():
    import matplotlib, numpy, pandas, sklearn  # noqa: E401, F401
    return f"numpy {numpy.__version__}, pandas {pandas.__version__}, sklearn {sklearn.__version__}"


@step("scikit-learn trains and evaluates a model")
def _():
    from sklearn.datasets import load_breast_cancer
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import train_test_split

    X, y = load_breast_cancer(return_X_y=True)  # bundled, no download
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0, stratify=y)
    model = HistGradientBoostingClassifier(random_state=0).fit(X_tr, y_tr)
    auc = roc_auc_score(y_te, model.predict_proba(X_te)[:, 1])
    assert auc > 0.9, f"AUC unexpectedly low: {auc:.3f}"
    return f"test AUC {auc:.3f}"


@step("PyTorch imports")
def _():
    import torch
    return f"torch {torch.__version__}"


@step("Apple GPU (MPS) available")
def _():
    import torch
    if not torch.backends.mps.is_available():
        raise RuntimeError("MPS not available; training will fall back to CPU")
    return "training can run on the M4 GPU"


@step("PyTorch trains a tiny network (backprop works)")
def _():
    import torch
    from sklearn.datasets import load_breast_cancer
    from sklearn.preprocessing import StandardScaler

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    X, y = load_breast_cancer(return_X_y=True)
    X = torch.tensor(StandardScaler().fit_transform(X), dtype=torch.float32, device=device)
    y = torch.tensor(y, dtype=torch.float32, device=device).unsqueeze(1)

    torch.manual_seed(0)
    net = torch.nn.Sequential(torch.nn.Linear(30, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1)).to(device)
    opt = torch.optim.Adam(net.parameters(), lr=1e-2)
    loss_fn = torch.nn.BCEWithLogitsLoss()

    t0 = time.perf_counter()
    first = None
    for _ in range(200):
        opt.zero_grad()
        loss = loss_fn(net(X), y)
        loss.backward()
        opt.step()
        first = first if first is not None else loss.item()
    final = loss.item()
    assert final < first * 0.5, f"loss didn't drop enough ({first:.3f} -> {final:.3f})"
    return f"{device}: loss {first:.3f} -> {final:.3f} in {time.perf_counter() - t0:.1f}s"


@step("Jupyter installed")
def _():
    import jupyterlab
    return f"jupyterlab {jupyterlab.__version__}"


print()
if failures:
    print(f"\033[31m{len(failures)} check(s) failed:\033[0m {', '.join(failures)}")
    sys.exit(1)
print("\033[32mEnvironment ready. Happy learning.\033[0m\n")
