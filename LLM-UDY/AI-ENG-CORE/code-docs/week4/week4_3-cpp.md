# week4_3-cpp.py — Line-by-Line Guide

**Source file:** `code/week4/week4_3-cpp.py`

This script is the **first hands-on C++ porting demo** in Week 4. It shows how an LLM can **translate Python into C++**, write `main.cpp`, **compile** with `clang++`, and **run** the binary — then compare output to running the same Python with `exec()`.

A large block in the middle (lines 32–57) is **commented out** — that was the step where you ask GPT *"what compile commands should I use on my machine?"* using `retrieve_system_info()`. The script now hard-codes commands that worked on the author's Mac.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Port / transpile** | Rewrite code from one language to another with the same behavior. |
| **Frontier model** | Top-tier API LLM (GPT-5, Claude, Gemini). |
| **System prompt** | Instructions the model must follow (here: "only output C++"). |
| **subprocess** | Run shell commands (compiler, executable) from Python. |
| **`clang++`** | LLVM C++ compiler — common on Mac after Xcode Command Line Tools. |
| **Reasoning effort** | OpenAI option for "think longer" on hard tasks (`high` for GPT models). |
| **exec()** | Run a Python string as code in-process — quick way to run generated Python samples. |

**What this script actually does (in order):**

1. Load API keys and create OpenAI, Anthropic, and Gemini clients.
2. Gather system info (for prompts — mostly used in commented section).
3. Define compile/run commands and porting prompts.
4. Run sample Python, print output.
5. Ask OpenAI to port that Python to C++, write `main.cpp`, compile, run, print stdout.

---

## Lines 1–8: Imports

| Line | What | Why |
|------|------|-----|
| **1** `import os` | OS utilities | `getenv`, `system("clear")` in `clear()`. |
| **2** `import subprocess` | Run external programs | Compile and execute `main` binary. |
| **3** `import time` | Sleep | `clear()` waits 5 seconds before wiping terminal. |
| **5** `from pathlib import Path` | Path helper | Find project root for `.env`. |
| **6** `from dotenv import load_dotenv` | Load secrets | API keys from `AI-ENG-CORE/.env`. |
| **7** `from openai import OpenAI` | API client | Chat completions for porting. |
| **8** `from system_info import retrieve_system_info` | **Local** course module | Machine context for LLM prompts — **not** PyPI `system-info`. |

**Alternatives:** Use only one API client if you only test OpenAI; remove unused Anthropic/Gemini imports and clients.

---

## Lines 10–14: Environment variables

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)
openai_api_key = os.getenv("OPENAI_API_KEY")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
google_api_key = os.getenv("GOOGLE_API_KEY")
```

**What:** `parents[2]` goes from `code/week4/file.py` → `AI-ENG-CORE/`. Loads `.env` there.

**Why:** Scripts in subfolders must not depend on your terminal's current directory.

**Alternatives:** `load_dotenv()` with no path only works if you `cd` to the folder containing `.env`.

---

## Lines 16–24: API clients and model names

```python
openai = OpenAI()
anthropic_url = "https://api.anthropic.com/v1"
gemini_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
anthropic = OpenAI(api_key=anthropic_api_key, base_url=anthropic_url)
gemini = OpenAI(api_key=google_api_key, base_url=gemini_url)

OPENAI_MODEL = "gpt-5"
CLAUDE_MODEL = "claude-sonnet-4-6"
GEMINI_MODEL = "gemini-3-pro"
```

**What:** Default OpenAI client plus two **OpenAI-compatible** clients pointed at Anthropic and Google.

**Why:** Same Python calling pattern for comparing vendors later in the week. This script only calls **`port(openai, OPENAI_MODEL, py)`** at the bottom.

**Alternatives:**

| Change | Effect |
|--------|--------|
| `port(anthropic, CLAUDE_MODEL, py)` | Claude writes C++ instead. |
| `port(gemini, GEMINI_MODEL, py)` | Gemini writes C++ instead. |
| Wrong/missing `base_url` | 404 or auth errors from wrong host. |

---

## Line 26: `system_info = retrieve_system_info()`

**What:** Nested dict: OS, CPU, compilers, package managers (see `system_info.md`).

**Why:** Embedded in `user_prompt()` so the model picks realistic flags and idioms for **your** machine.

---

## Lines 28–30: `clear()`

**What:** Sleep 5s, then run `cls` (Windows) or `clear` (Mac/Linux).

**Why:** Notebook-style pacing between demo sections. Not called in the active bottom section (only in commented block).

---

## Lines 32–57: Commented "ask GPT for compile commands" block

**What:** A long f-string prompt with `system_info`, sent to OpenAI, would print install/compile instructions.

**Why:** Teaches the workflow: **machine context → LLM → concrete `clang++` command**. The answers were copied into lines 59–60.

**To use it:** Uncomment lines 32–56, run once, update `compile_command` / `run_command` for your OS.

---

## Lines 59–60: Hard-coded compile and run

```python
compile_command = ["clang++", "main.cpp", "-o", "main"]
run_command = ["./main"]
```

**What:** List form for **`subprocess.run`** — no shell injection, works cross-platform better than one string.

| Piece | Meaning |
|-------|---------|
| `clang++` | Compiler executable (must be on PATH). |
| `main.cpp` | Source file the LLM writes. |
| `-o main` | Output binary named `main`. |
| `./main` | Run compiled program (Mac/Linux). Windows: `main.exe` or `.\main.exe`. |

**Alternatives:**

| Command | Effect |
|---------|--------|
| `g++ main.cpp -o main` | GCC instead of Clang. |
| `clang++ -O3 -march=native ...` | Faster runtime; longer compile. |
| `["cargo", "run"]` | Rust path (week 5 / rust script). |

---

## Lines 62–66: `system_prompt`

**What:** Tells the model: convert Python → fast C++, **no prose**, identical output.

**Why:** Without "respond only with C++", models add markdown explanations that break compilation when written to `main.cpp`.

**Alternatives:** Allow brief comments in C++ for teaching; stricter "no markdown fences" (still stripped in `port()`).

---

## Lines 69–82: `user_prompt(python_code)`

**What:** Builds the user message: task, `system_info`, output filename, `compile_command`, and fenced Python block.

**Why:** Gives the model everything it needs to emit compilable code for your environment.

**Alternatives:** Omit `system_info` on Linux CI where you control the image; add "use C++17" or "no external libraries."

---

## Lines 85–89: `messages(python_code)`

**What:** Returns `[system, user]` list for the Chat Completions API.

**Why:** Standard chat format — system role for rules, user role for the specific porting job.

---

## Lines 92–94: `write_output(cpp)`

```python
def write_output(cpp):
    with open("main.cpp", "w", encoding="utf-8") as f:
        f.write(cpp)
```

**What:** Overwrites `main.cpp` in the **current working directory** (usually `code/week4/` when you run the script).

**Why:** Bridge between LLM text and compiler.

**Alternatives:** Write to `Path(__file__).parent / "main.cpp"` for stable location.

---

## Lines 97–102: `port(client, model, python)`

```python
def port(client, model, python):
    effort = "high" if 'gpt' in model else None
    response = client.chat.completions.create(model=model, messages=messages(python), reasoning_effort=effort)
    reply = response.choices[0].message.content
    reply = reply.replace("```cpp", "").replace("```", "")
    write_output(reply)
```

**Line by line:**

| Line | What |
|------|------|
| **98** | GPT models get **`reasoning_effort="high"`**; others pass `None` (ignored). |
| **99** | API call with assembled messages. |
| **100** | Extract assistant text. |
| **101** | Strip markdown code fences models often add despite instructions. |
| **102** | Save to disk for compiler. |

**Alternatives:** Regex to extract only ` ```cpp ... ``` ` block; validate with `clang++ -fsyntax-only` before run.

---

## Lines 105–107: Sample Python `py`

**What:** Triple-quoted string with a trivial `print` — the code to port.

**Why:** Minimal demo; easy to verify C++ output matches.

**Alternatives:** Swap in the heavy `pi` benchmark from `week4_4-cpp-open.py`.

---

## Lines 110–112: `run_python(code)`

```python
def run_python(code):
    globals = {"__builtins__": __builtins__}
    exec(code, globals)
```

**What:** Executes string as Python in a dict namespace with normal builtins.

**Why:** Quick baseline output without writing a temp `.py` file.

**Caution:** **`exec` on untrusted code is dangerous** — fine for your own demo strings only.

**Alternatives:** `subprocess.run(["python", "-c", code])` — separate process, captures stdout separately.

---

## Lines 114–118: Run Python, then port with OpenAI

```python
print("Python output:")
run_python(py)

print("\n\nC++ output (Using OpenAI):")
port(openai, OPENAI_MODEL, py)
```

**What:** Print Python result, then generate C++ via API (does not print C++ source here — only writes file).

---

## Lines 121–128: `compile_and_run()`

```python
def compile_and_run():
    subprocess.run(compile_command, check=True, capture_output=True, text=True)
    print(subprocess.run(run_command, check=True, capture_output=True, text=True).stdout)

    return
```

**What:** Compile with `check=True` (raise on failure), run binary, print stdout.

**Why:** `capture_output=True` keeps compiler noise out of terminal unless you print it; `text=True` decodes bytes to str.

**Alternatives:**

| Option | Effect |
|--------|--------|
| `capture_output=False` | See compiler errors inline in terminal. |
| Return stdout instead of print | Needed for Gradio UI wiring in later scripts. |
| Single `subprocess` chain | `clang++ ... && ./main` via `shell=True` — less portable. |

---

## Line 128: `compile_and_run()`

**What:** Runs compile + execute immediately after porting.

**Why:** Completes the loop: Python → LLM → C++ → binary → output.

---

## How to run

```bash
cd LLM-UDY/AI-ENG-CORE
# Ensure OPENAI_API_KEY in .env and clang++ installed (Xcode CLT on Mac)
uv run python code/week4/week4_3-cpp.py
```

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **Port** | Rewrite code in another language |
| **subprocess.run** | Launch compiler or binary from Python |
| **reasoning_effort** | OpenAI knob for deeper reasoning on hard codegen |
| **retrieve_system_info** | Local helper describing your OS and toolchains |
| **base_url** | Point OpenAI SDK at Anthropic/Gemini endpoints |
