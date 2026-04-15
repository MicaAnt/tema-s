# Lightweight Environment for TEMA-S

Use this when the Docker image already has heavy packages like `torch`.

## Goal

Avoid reinstalling `torch` and related heavy packages inside `.venv`.

## Strategy

Create the virtual environment with access to global packages from the container:

```bash
cd /workspace/tema-s
python -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Why

- The container already has `torch` globally.
- A normal `.venv` does not see those packages.
- `--system-site-packages` lets the project reuse the global install.
- This keeps disk usage much lower.

## Do Not Do

Avoid this unless you really want a full local copy of `torch`:

```bash
python -m pip install -e .[model]
```

## Quick Check

After activating the lightweight `.venv`:

```bash
python - <<'PY'
import importlib.util
print(importlib.util.find_spec("torch").origin)
PY
```

Expected: a path under `/usr/local/lib/python3.11/site-packages/...`

## Backend Check

```bash
python - <<'PY'
from temas.model.backend_polydis import PolyDisBackend
backend = PolyDisBackend().load()
print(backend.contract_summary())
PY
```

Expected:
- weights are loaded from inside `tema-s`
- no reference to external research folders is needed
