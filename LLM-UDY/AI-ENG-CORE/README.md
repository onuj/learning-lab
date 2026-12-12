# LLM Engineering

This is my workspace for [Ed Donner's LLM Engineering course](https://github.com/ed-donner/llm_engineering). The course is built around Google Colab notebooks. I rewrote the exercises as plain Python scripts that run on my own machine, on Apple Silicon (MPS), NVIDIA (CUDA), or CPU.

## What I built

| Week | Topics | Scripts |
|------|--------|---------|
| **3** | Hugging Face pipelines (sentiment, NER, summarization, translation, image, speech), tokenizers and chat templates, 4-bit quantized local models, Whisper speech-to-text | [`week3_2-huggingface.py`](code/week3/week3_2-huggingface.py), [`week3_3-nn.py`](code/week3/week3_3-nn.py), [`week3_4-deepdive.py`](code/week3/week3_4-deepdive.py), [`week3_5-aud2txt.py`](code/week3/week3_5-aud2txt.py) |
| **4** | Using LLMs to port Python to C++ and Rust, comparing cloud models with local Ollama models, Gradio UIs, reporting the local toolchain to the model | [`week4_3-cpp.py`](code/week4/week4_3-cpp.py), [`week4_4-cpp-open.py`](code/week4/week4_4-cpp-open.py), [`week4_5-rust-open.py`](code/week4/week4_5-rust-open.py), [`system_info.py`](code/week4/system_info.py) |
| **5** | RAG: keyword lookup, then LangChain chunking, embeddings, a Chroma vector store, t-SNE plots of the embedding space, and a chat app that shows its sources | [`week5_1-simple.py`](code/week5/week5_1-simple.py), [`week5_2-langchain.py`](code/week5/week5_2-langchain.py), [`week5_3-retriever.py`](code/week5/week5_3-retriever.py), [`app.py`](code/week5/app.py) |

The week 5 knowledge base in [`code/week5/knowledge-base/`](code/week5/knowledge-base/) is a fictional company I wrote for the exercise. All the people, contracts, and products in it are made up.

## Layout

| Path | Purpose |
|------|---------|
| `code/` | Runnable scripts, grouped by course week |
| `code-docs/` | A line-by-line guide for each script (same week folder and name, `.md` instead of `.py`) |
| [`NOTES.md`](NOTES.md) | My reference on LLM concepts, written as I went |
| [`LOCAL_TRANSLATIONS.md`](LOCAL_TRANSLATIONS.md) | How I translate Colab and CUDA code to run locally |
| `local_helpers/` | `get_device()` picks `cuda`, `mps`, or `cpu` |
| `scripts/check_setup.py` | Checks PyTorch, the device, and which API keys are set |
| `pyproject.toml`, `uv.lock` | Locked dependencies, managed with [uv](https://docs.astral.sh/uv/) |
| `.cursor/rules/code-docs.mdc` | The rule that keeps `code-docs/` in step with `code/` |

## Running it

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
cd LLM-UDY/AI-ENG-CORE
uv sync
cp .env.example .env    # add only the keys an exercise needs
uv run python scripts/check_setup.py
```

The scripts use paths relative to their own week folder, so run them from there:

```bash
cd code/week5
uv run python week5_2-langchain.py    # builds the vector store
uv run python week5_3-retriever.py    # chat UI over that store
```

For the full chat app, build its index first. It uses OpenAI embeddings, so it needs `OPENAI_API_KEY`:

```bash
cd code/week5
uv run python -m implementation.ingest
uv run python app.py
```

A few things to know before running:

- Several scripts set `device="mps"` because I work on Apple Silicon. Change it to `"cuda"` or `"cpu"` on other machines.
- `week3_5-aud2txt.py` transcribes `code/week3/sample.mp3`. The audio file is not in this repository, so add your own.
- The week 4 scripts need `clang++` for C++ and a Rust toolchain for Rust. The local-model versions need [Ollama](https://ollama.com) with the models named in each script.

## Environment variables

| Variable | Used for |
|----------|----------|
| `OPENAI_API_KEY` | GPT chat and OpenAI embeddings |
| `ANTHROPIC_API_KEY` | Claude (week 4 porting) |
| `GOOGLE_API_KEY` | Gemini (week 4 porting) |
| `GROQ_API_KEY` | Groq-hosted models |
| `HF_TOKEN` | Gated Hugging Face models such as Llama |

Exercises that use only Ollama or local Hugging Face models need no cloud keys.

## Not committed

These are in `.gitignore` and are created locally:

- `.env` (secrets)
- `.venv/` (created by `uv sync`)
- `vector_db/` (the Chroma index, rebuilt by the week 5 scripts)
- Compiled binaries and generated images and audio

## Attribution

The course structure and exercise ideas come from Ed Donner's [llm_engineering](https://github.com/ed-donner/llm_engineering) repository. The local adaptations, knowledge base, guides, and notes here are my own.
