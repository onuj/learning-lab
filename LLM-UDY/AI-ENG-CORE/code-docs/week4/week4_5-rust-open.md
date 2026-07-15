# week4_5-rust-open.py — Line-by-Line Guide

**Source file:** `code/week4/week4_5-rust-open.py`

This is the **full Week 4 lab UI**: port heavy Python to **Rust** (or C++ if you change `language`), run both sides, compare timings. It combines:

1. **Ollama** for local coder models.
2. **Optional LLM call at startup** to discover best `rustc` flags for your machine.
3. **Gradio Blocks** with styled layout (`styles.py`).
4. Hard algorithmic benchmark (**max subarray sum** with LCG random numbers).

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Rust / `rustc`** | Systems language and its compiler — often C++-speed with memory safety. |
| **`-O`** | Optimization flag — faster runtime, slower compile. |
| **Target triple** | e.g. `aarch64-apple-darwin` — CPU + OS the binary runs on. |
| **LCG** | Linear congruential generator — simple pseudo-random numbers. |
| **Max subarray sum** | Classic algorithm problem — sum of best contiguous slice. |

**What this script does (in order):**

1. Ask Ollama (first model) for recommended compile/run commands (prints once).
2. Set hard-coded `rustc` command (author's Mac path — **you should customize**).
3. Build Gradio UI: Python code, generated Rust, Run buttons, result panes.
4. Launch browser UI.

---

## Lines 1–11: Imports

| Import | Why |
|--------|-----|
| `gradio`, `io`, `os`, `subprocess`, `sys`, `time` | UI, capture stdout, compile, errors. |
| `OpenAI`, `load_dotenv`, `Path` | Ollama client pattern (dotenv optional). |
| `retrieve_system_info`, `rust_toolchain_info` | Machine + Rust context for prompts. |

---

## Lines 13–23: Ollama + models

```python
ollama_url = "http://localhost:11434/v1"
ollama = OpenAI(api_key="ollama_api_key", base_url=ollama_url)

QWEN_MODEL = "qwen3-coder:30b"
DEEPSEEK_MODEL_V2 = "deepseek-coder-v2:16b"
DEEPSEEK_MODEL = "deepseek-coder:33b"
OPENAI_MODEL = "gpt-oss:20b"

models = [QWEN_MODEL, DEEPSEEK_MODEL_V2, DEEPSEEK_MODEL, OPENAI_MODEL]
clients = { ... }
```

**What:** Four local models in dropdown.

**Bug to know:** `clients` dict keys **`deepseek-r1:16b`** but `DEEPSEEK_MODEL` is **`deepseek-coder:33b`** — selecting that model may **KeyError** unless you align names with `ollama list`.

**Fix:** Set `clients[DEEPSEEK_MODEL] = ollama` for every entry in `models`.

---

## Lines 25–26: System and Rust info

```python
system_info = retrieve_system_info()
rust_info = rust_toolchain_info()
```

**Why:** Fed into the startup prompt (lines 28–50) so the LLM suggests install steps and fast `rustc` flags.

See **`system_info.md`** for field meanings.

---

## Lines 28–53: Startup LLM query (compile commands)

**What:** Large user message asking for `compile_command` and `run_command` lists for **fastest runtime** on this machine, including `rust_info`.

```python
response = ollama.chat.completions.create(model=models[0], messages=[{"role": "user", "content": message}])
print(response.choices[0].message.content)
```

**Why:** Teaches "ask the model once, copy commands into Python." Output is markdown in terminal — you manually update lines 56–57.

**Alternatives:** Skip this block after you have working commands; cache in a config file.

---

## Lines 56–57: Hard-coded Rust compile/run

```python
compile_command = ["rustc", "main.rs", "-O", "--target", "aarch64-apple-darwin"]
run_command = ["./main"]
```

**What:** **Machine-specific** — absolute path to `rustc`, Apple Silicon target.

**You must change:**

| Your machine | Example |
|--------------|---------|
| Linux x86_64 | `["rustc", "main.rs", "-O"]` — target often optional on native host. |
| Mac Intel | `--target x86_64-apple-darwin` |
| Use PATH | `["rustc", ...]` if `rustc` is on PATH |

**`-O`:** Optimize for speed.

---

## Lines 59–60: Language toggle

```python
language = "Rust" # or "C++"
extension = "rs" if language == "Rust" else "cpp"
```

**What:** Switches prompts, filenames (`main.rs` vs `main.cpp`), and UI labels.

**Why:** One UI template for both native languages — change one variable.

**For C++:** Also swap `compile_command` to `clang++` and fix `port()` fence stripping (already handles `cpp` and `rust`).

---

## Lines 62–88: Prompt builders

**`system_prompt`**, **`user_prompt_for`**, **`messages_for`** — same pattern as week4_4; `language` interpolated into instructions.

**Line 73 typo:** Prompt says `main.{language}` → literally `main.Rust` — model usually still emits `main.rs` because of context; cleaner: `main.{extension}`.

---

## Lines 89–98: `write_output` and `port`

```python
def write_output(code):
    with open(f"main.{extension}", "w") as f:
        f.write(code)

def port(model, python):
    ...
    reply = reply.replace('```cpp','').replace('```rust','').replace('```','')
    return reply
```

**Difference from week4_4:** `port` **does not** write to disk — only returns text. **`compile_and_run`** writes when you click Run Rust.

**Why:** User may edit generated code in UI before compiling.

---

## Lines 99–114: `run_python`

Same stdout-capture pattern as week4_4 — needs `io` and `sys` (both imported here).

---

## Lines 117–124: `compile_and_run(code)`

```python
def compile_and_run(code):
    write_output(code)
    try:
        subprocess.run(compile_command, check=True, text=True, capture_output=True)
        run_result = subprocess.run(run_command, check=True, text=True, capture_output=True)
        return run_result.stdout
    except subprocess.CalledProcessError as e:
        return f"An error occurred:\n{e.stderr}"
```

**What:** Save editor contents → compile → run → return stdout **or** error string to Gradio text area.

**Why:** UI shows compiler errors without crashing the app.

---

## Lines 125–167: `python_hard` benchmark

**What:** O(n²) max subarray on 10,000 random ints, repeated 20 times — intentionally slow in Python.

**Why:** Rust/C++ with optimization should show large speedups — classic "why port to native code" demo.

**Pieces:**

| Function | Role |
|----------|------|
| `lcg` | Generator of pseudo-random numbers |
| `max_subarray_sum` | Brute-force subarray scan |
| `total_max_subarray_sum` | 20 runs with evolving seeds |

---

## Line 168: `from styles import CSS`

**What:** Import custom CSS string from **`styles.py`**.

**Why:** Purple/blue/gold themed layout — see **`styles.md`**.

---

## Lines 170–201: Gradio UI

```python
with gr.Blocks(css=CSS, theme=gr.themes.Monochrome(), title=f"Port from Python to {language}") as ui:
```

**Layout:**

| Row | Content |
|-----|---------|
| Top | `gr.Code` Python (left) + generated Rust/C++ (right) |
| Middle | Run Python \| model dropdown \| Port \| Run Rust |
| Bottom | Python result text \| native result text |

**Callbacks:**

```python
convert.click(fn=port, inputs=[model, python], outputs=[cpp])
python_run.click(fn=run_python, inputs=[python], outputs=[python_out])
cpp_run.click(fn=compile_and_run, inputs=[cpp], outputs=[cpp_out])
```

**What:** Full loop — edit, port, run either side, compare output and timing strings.

**`gr.Code` vs `Textbox`:** Syntax highlighting; `language="cpp"` even for Rust is close enough for highlighting.

---

## Line 203: `ui.launch(inbrowser=True)`

**What:** Blocks until you Ctrl+C the server; opens browser tab.

---

## How to run

```bash
ollama serve   # if needed
cd LLM-UDY/AI-ENG-CORE/code/week4
# Install Rust: https://rustup.rs — then fix compile_command for your PATH
uv run python week4_5-rust-open.py
```

---

## What to change for common goals

| Goal | Action |
|------|--------|
| Fix KeyError on model | Align `clients` keys with `models` list |
| Linux / Windows | Update `compile_command`, `run_command` |
| Skip startup LLM print | Comment lines 52–53 |
| C++ mode | `language = "C++"`, `clang++` compile line |
| Faster demo | Reduce `n = 10000` in `python_hard` |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **rustc** | Rust compiler producing native binary |
| **rust_toolchain_info** | Detects cargo/rustup on your system |
| **gr.Code** | Gradio syntax-highlighted editor |
| **compile_and_run** | Save → compile → execute → return stdout |
