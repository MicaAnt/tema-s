# How To Launch The UI

This guide assumes you already installed the project once and that `.venv` already exists.

Important:
When you see a block starting with ````bash``, the word `bash` is only a code-block label.
Do not type `bash` as a command unless a step explicitly tells you to do that.

## Installation

Use this section only when setting up a new environment.

### 1. Go to the project folder

```bash
cd /workspace/tema-s
```

### 2. Create and activate the virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

Why:
This keeps TEMA-S dependencies inside the project.

### 3. Install the project

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Why:
This installs `temas` plus `gradio` and the other dependencies.

### 4. Confirm the installation

```bash
which python
python -m pip show gradio
python -c "from temas.ui.app import build_lab_app; app = build_lab_app(); print(type(app))"
```

Expected:

- `which python` -> `/workspace/tema-s/.venv/bin/python`
- `python -m pip show gradio` -> installed package info
- app type -> Gradio app, not `FallbackLabApp`

## Daily Session Routine

Use this part in normal day-to-day work.

### 1. Enter the container and activate the environment

```bash
docker exec -it dcli_fidle_tuto /bin/bash
cd /workspace/tema-s
source .venv/bin/activate
```

Why:
You do not need to reinstall every session. You only need to reactivate `.venv`.

### 2. Optional quick check

```bash
which python
python -m pip show gradio
```

Why:
This confirms you are using the project Python, not `/usr/local/bin/python`.

### 3. Launch the UI

```bash
python -c 'from temas.ui.app import build_lab_app; app = build_lab_app(); app.launch(server_name="0.0.0.0", server_port=7860)'
```

Why:
- `0.0.0.0` exposes the app from inside Docker
- `7860` is the fixed port to open in VS Code

Expected:
- the terminal stays busy running the server
- you should see a local URL printed
- only after that should you open port `7860` in VS Code

### 4. Open it in VS Code

- Open the `Ports` tab
- Find port `7860`
- Open the forwarded address in the browser

## Fast Test Values

Use these two MIDI files during sessions:

- Source A: `/workspace/tema-s/temas/midiFiles/Nazareth1.mid`
- Source B: `/workspace/tema-s/temas/midiFiles/Paganini1.mid`

## Weights Path

Use one of these two options:

```text
leave blank
```

This works only if a compatible local checkpoint is already available at the default path expected by TEMA-S.

Or provide an explicit `.pt` path in the UI field.

Why:
The current workbench does use the real PolyDis-backed morphing path, but the public repository does not bundle the large checkpoint file.

## One-Command Launch

If everything is already installed, use this:

```bash
cd /workspace/tema-s && source .venv/bin/activate && python -c 'from temas.ui.app import build_lab_app; app = build_lab_app(); app.launch(server_name="0.0.0.0", server_port=7860)'
```

## What Not To Do

Do not do this:

```bash
bash
python -c 'from temas.ui.app import build_lab_app; app = build_lab_app(); app.launch(server_name="0.0.0.0", server_port=7860)'
```

Why:
That extra `bash` just opens another shell and adds confusion.

Do not do this either:

```bash
python
from temas.ui.app import build_lab_app
app = build_lab_app()
app.launch()
```

Why:
This mixes shell and Python REPL input and gets confusing fast.
