# Learn LLM (local)

A local workspace for running Ed Donner's Udemy LLM course code on your machine—without Google Colab, with Apple Silicon (MPS) or NVIDIA (CUDA) support.

## Prerequisites

- macOS (you're on Apple Silicon), Linux, or Windows
- [Cursor](https://cursor.com) or VS Code with Python + Jupyter extensions
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager (same as Ed Donner's courses)

Install uv (macOS/Linux):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Restart your terminal, then verify: `uv --version`

## Quick start

```bash
cd LLM-UDY/AI-ENG-CORE
uv sync
cp .env.example .env   # add API keys when a notebook needs them
uv run python scripts/check_setup.py
```

Open this folder in Cursor. For notebooks, open `notebooks/` and select kernel **`.venv (Python 3.12.x) Recommended`**.

## Course materials

Official repo: [ed-donner/llm_engineering](https://github.com/ed-donner/llm_engineering)

```bash
git clone https://github.com/ed-donner/llm_engineering.git ../../llm_engineering
```

You can run those notebooks from the cloned repo (with its own `uv sync`) or copy weeks into `notebooks/` here.

Setup guide from the course: [SETUP-new.md](https://github.com/ed-donner/llm_engineering/blob/main/setup/SETUP-new.md)

FAQ (troubleshooting): [edwarddonner.com/faq](https://edwarddonner.com/faq/)

## Local helpers

- `local_helpers.device.get_device()` — picks `cuda`, `mps`, or `cpu`
- `LOCAL_TRANSLATIONS.md` — Colab/CUDA → local/MPS cheat sheet
- `scripts/check_setup.py` — verify PyTorch and env after install

## Adding packages

Same as the course:

```bash
uv add package-name
uv run python your_script.py
```

## Ollama (optional, no API key)

1. Install from [ollama.com](https://ollama.com)
2. `ollama pull llama3.2`
3. Use in notebooks with the `ollama` Python package
