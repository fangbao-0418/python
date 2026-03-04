# FastAPI CopilotKit + CrewAI Web Agent

A minimal FastAPI server that exposes a CopilotKit-compatible endpoint backed by a CrewAI Flow.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## CrewAI Install (macOS x86_64)

`crewai==0.130.x` depends on `onnxruntime==1.22.0`, which has no macOS x86_64 wheel on PyPI.
Install CrewAI in two steps to avoid that hard pin:

```bash
pip install -r requirements-agent-deps.txt
pip install --no-deps -r requirements-agent-core.txt
```

If you see missing dependency errors, run:

```bash
pip check
```

Then install any missing packages it reports.

## CrewAI Install (Conda, Recommended for macOS x86_64)

This is the only way to fully satisfy `onnxruntime==1.22.0` on macOS x86_64 and get a clean `pip check`.

```bash
conda create -n crewai311 python=3.11 -y
conda activate crewai311
conda install -c conda-forge onnxruntime=1.22.0 -y

pip install -r requirements.txt
pip install -r requirements-agent-deps.txt
pip install --no-deps -r requirements-agent-core.txt
pip check
```

## Run

```bash
uvicorn app.main:app --reload
```

Server endpoints:

- `GET /health`
- `GET /copilotkit/info`
- `POST /copilotkit`

## Environment

Set your model provider key (example for OpenAI):

```
OPENAI_API_KEY=...
```

## Notes

- The agent logic lives in `app/flow.py`. Update the system prompt, model, or tools as needed.
- This uses LiteLLM for provider-agnostic model calls.

## Frontend (Next.js)

A minimal CopilotKit UI is included in `web/`.

```bash
cd web
npm install
npm run dev
```

Open `http://localhost:3000` and ensure the FastAPI server is running at `http://localhost:8000`.

## Lock Dependencies

Generate a fully pinned `requirements-lock.txt`:

```bash
scripts/lock.sh
```

Then install with:

```bash
pip install -r requirements-lock.txt
```

## One-Click Conda Bootstrap

```bash
scripts/conda-bootstrap.sh
```

This will create `crewai311`, install `onnxruntime=1.22.0`, then install all Python deps and run `pip check`.

### Conda Note

When using conda, install `onnxruntime=1.22.0` via conda-forge and use `requirements-agent-core-conda.txt` (it does not pin onnxruntime).
