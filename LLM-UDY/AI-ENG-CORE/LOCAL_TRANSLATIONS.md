# Colab → local translations (Ed Donner courses)

Quick reference when porting notebook cells from Google Colab or course repos tuned for CUDA/Linux.

## Package installs

| Colab / pip | Local (this project) |
|-------------|----------------------|
| `!pip install openai` | `uv add openai` |
| `!pip install -q torch` | Already in `pyproject.toml`; or `uv add torch` |

Run code with `uv run python script.py` or pick the `.venv` kernel in Jupyter. You do not need `source .venv/bin/activate`.

## Device selection (CUDA vs MPS)

Course code often looks like:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
```

On Apple Silicon, use MPS when CUDA is not available:

```python
from local_helpers.device import get_device

device = get_device()  # cuda, mps, or cpu
model.to(device)
```

Or inline:

```python
if torch.cuda.is_available():
    device = "cuda"
elif torch.backends.mps.is_available():
    device = "mps"
else:
    device = "cpu"
```

**MPS notes:** Some ops are not implemented on MPS yet. If you hit errors, fall back to CPU for that cell or use `device="cpu"` for debugging.

## Paths and files

| Colab | Local |
|-------|-------|
| `/content/` | Project folder, e.g. `data/` or `notebooks/` |
| Upload widget | Put files in `data/` and read with normal paths |
| `from google.colab import files` | Remove; use local paths |

## Secrets

| Colab secrets / manual paste | Local |
|------------------------------|-------|
| Paste key in notebook | `OPENAI_API_KEY=...` in `.env` (copy from `.env.example`) |

```python
from dotenv import load_dotenv
load_dotenv()
```

## Ollama

Colab sometimes uses remote APIs. Locally you can run models with [Ollama](https://ollama.com):

```bash
ollama pull llama3.2
ollama run llama3.2
```

Python client is already included (`ollama` package).

## When course deps are heavier

The full [llm_engineering](https://github.com/ed-donner/llm_engineering) repo has many more packages (langchain, chromadb, gradio, etc.). Add them as you need:

```bash
uv add langchain langchain-openai chromadb gradio
```

Or copy `pyproject.toml` / `uv.lock` from that repo and run `uv sync` (Ed Donner's FAQ describes this).
