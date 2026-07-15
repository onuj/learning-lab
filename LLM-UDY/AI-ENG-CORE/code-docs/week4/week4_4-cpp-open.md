# week4_4-cpp-open.py — Line-by-Line Guide

**Source file:** `code/week4/week4_4-cpp-open.py`

This script extends **`week4_3-cpp.py`** with:

1. **Local models via Ollama** instead of cloud OpenAI/Anthropic/Gemini.
2. A **Gradio UI** — edit Python, pick a model, convert to C++, see generated C++ in a text box.
3. A **heavier benchmark** (`pi`) — millions of loop iterations to compare Python vs C++ speed.
4. **`run_python`** that **captures stdout** into a string (for UI output — though this file's UI does not wire it yet).

**Note:** `run_python` uses **`io`** and **`sys`** but this file does **not** import them at the top — add `import io` and `import sys` before running `run_python`, or the function will raise `NameError`.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Ollama** | Runs open-weight LLMs locally; exposes an OpenAI-compatible HTTP API on port 11434. |
| **OpenAI-compatible API** | Same `chat.completions.create` Python code; different `base_url`. |
| **Gradio Blocks** | Lower-level UI builder — rows, columns, buttons, callbacks. |
| **stdout capture** | Redirect `print()` into a string so the UI can show output. |

**What this script does:**

1. Connect to Ollama with three coder models.
2. Build UI: Python editor, C++ editor, model dropdown, Convert button.
3. On Convert → call `port()` → show C++ in the right textbox.
4. At import time, also calls `compile_and_run()` at the bottom (runs outside button clicks).

---

## Lines 1–9: Imports

| Line | What | Why |
|------|------|-----|
| **1** `import gradio as gr` | UI framework | Blocks layout + launch. |
| **2–4** `os`, `subprocess`, `time` | Shell / compile | Same as week4_3. |
| **6–9** `Path`, `dotenv`, `OpenAI`, `system_info` | Config + context | `.env` optional for Ollama; `system_info` for prompts. |

**Missing for `run_python`:** Add **`import io`** and **`import sys`** after line 4.

**Alternatives:** Drop unused `load_dotenv` / `Path` if you never use cloud keys in this file.

---

## Lines 11–20: Ollama client setup

```python
ollama_url = "http://localhost:11434/v1"
ollama_api_key = "ollama_api_key"
ollama = OpenAI(api_key=ollama_api_key, base_url=ollama_url)

QWEN_MODEL = "qwen3-coder:30b"
DEEPSEEK_MODEL = "deepseek-coder-v2:16b"
OPENAI_MODEL = "gpt-oss:20b"

models = [QWEN_MODEL, DEEPSEEK_MODEL, OPENAI_MODEL]
clients = {"qwen3-coder:30b": ollama, ...}
```

**What:** Ollama ignores the fake API key string; **`base_url`** is what matters.

**Why:** Run big coder models on your GPU without cloud API bills. Model names must match **`ollama list`** on your machine.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Cloud OpenAI like week4_3 | Remove Ollama; use real API key. |
| Single model | Shorten `models` list and dropdown. |
| Wrong model name | 404 from Ollama — pull with `ollama pull <name>`. |

---

## Line 22: `system_info = retrieve_system_info()`

**What:** Same machine report as week4_3 — embedded in porting prompts.

---

## Lines 24–25: `clear()`

**What:** Clears terminal **without** 5-second sleep (unlike week4_3).

---

## Lines 27–28: Compile commands

Same as week4_3: `clang++ main.cpp -o main`, run `./main`.

---

## Lines 30–57: Prompt helpers

**`system_prompt`**, **`user_prompt_for`**, **`messages_for`** — same roles as week4_3 but renamed with `_for` suffix for clarity in UI code.

**Difference in `user_prompt_for`:** Says "compilation command is `{compile_command}`" — list prints as Python repr, which models usually understand.

---

## Lines 60–62: `write_output`

**What:** Writes C++ to `main.cpp` without `encoding="utf-8"` (default locale).

**Why:** ASCII-only C++ is fine; explicit UTF-8 is safer for comments with Unicode.

---

## Lines 65–73: `port(model, python)`

```python
def port(model, python):
    client = clients[model]
    openai_reasoning_models = {"gpt-5"}
    reasoning_effort = "high" if model in openai_reasoning_models else None
    response = client.chat.completions.create(...)
    reply = reply.replace('```cpp','').replace('```','')
    write_output(reply)
    return reply
```

**What:** Looks up Ollama client by model name, calls API, strips fences, saves file, **returns** C++ text for Gradio output.

**Why return `reply`:** `convert.click(..., outputs=[cpp])` displays generated code in the UI.

**Note:** `openai_reasoning_models` references `gpt-5` but dropdown uses Ollama tags — `reasoning_effort` stays `None` here.

---

## Lines 76–94: Benchmark Python `pi`

**What:** Leibniz-style series for π — **200 million** iterations, prints result and timing.

**Why:** Python is slow on tight numeric loops; ported C++ with `-O3` should be much faster.

**Alternatives:** Lower `200_000_000` for quicker demos on laptops.

---

## Lines 97–112: `run_python(code)`

```python
def run_python(code):
    globals_dict = {"__builtins__": __builtins__}
    buffer = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = buffer
    try:
        exec(code, globals_dict)
        output = buffer.getvalue()
    except Exception as e:
        output = f"Error: {e}"
    finally:
        sys.stdout = old_stdout
    return output
```

**Line by line:**

| Line | What |
|------|------|
| **98** | Namespace for `exec` — avoids polluting global scope. |
| **100–102** | **`StringIO`** acts like a file; assign to **`sys.stdout`** so `print` goes to buffer. |
| **105–106** | Run code; read captured text. |
| **107–108** | On error, return message string instead of crashing UI. |
| **109–110** | **Always** restore real stdout in `finally`. |

**Why:** Gradio needs a **return value**, not terminal spam.

**Requires:** `import io` and `import sys`.

---

## Lines 115–122: `compile_and_run()`

**What:** Compile, then run **`./main` three times** in a row (prints stdout each time).

**Why:** Likely intentional to show timing variance or warm-up; could be simplified to one run.

**On failure:** Prints `e.stderr` from `CalledProcessError`.

---

## Lines 123–131: Gradio UI

```python
with gr.Blocks() as ui:
    with gr.Row():
        python = gr.Textbox(label="Python code:", lines=28, value=pi)
        cpp = gr.Textbox(label="C++ code:", lines=28)
    with gr.Row():
        model = gr.Dropdown(models, label="Select model", value=models[0])
        convert = gr.Button("Convert code")
    convert.click(port, inputs=[model, python], outputs=[cpp])
```

**What:**

| Component | Role |
|-----------|------|
| **`Textbox` python** | Editable source; pre-filled with `pi`. |
| **`Textbox` cpp** | Shows model output after Convert. |
| **`Dropdown`** | Pick Ollama model. |
| **`convert.click`** | `port(model, python)` → updates `cpp`. |

**Not wired in this file:** Run Python / Run C++ buttons (those appear in `week4_5-rust-open.py`).

**Alternatives:**

| Option | Effect |
|--------|--------|
| `gr.Code` instead of `Textbox` | Syntax highlighting. |
| Add `python_run.click(run_python, ...)` | Show Python stdout in third box. |

---

## Lines 134–137: Launch and auto-run

```python
ui.launch(inbrowser=True)
compile_and_run()
```

**What:** Starts web server; **`compile_and_run()`** after launch may not run until server stops unless placed before launch.

**Bug/ordering note:** Typically you put **`compile_and_run()`** inside a button callback, not after `launch()` (which blocks). Line 137 may only run when you stop the app — or behave oddly. **`week4_5`** fixes this pattern.

---

## How to run

```bash
# Terminal 1: ollama serve (if not already running)
# Terminal 2:
cd LLM-UDY/AI-ENG-CORE/code/week4
uv run python week4_4-cpp-open.py
```

Pull models first: `ollama pull qwen3-coder:30b` (etc.).

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **Ollama** | Local LLM server with OpenAI-style API |
| **StringIO** | In-memory file for capturing prints |
| **Gradio click** | Wire button to Python function + inputs/outputs |
| **port()** | LLM converts Python string → C++ file + return text |
