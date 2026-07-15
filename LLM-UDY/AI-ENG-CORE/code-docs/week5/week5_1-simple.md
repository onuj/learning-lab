# week5_1-simple.py — Line-by-Line Guide

**Source file:** `code/week5/week5_1-simple.py`

This script builds a **simple company chatbot** for a fictional company called **T-REX RIDERS**. It teaches the core pattern behind many real RAG (Retrieval-Augmented Generation) apps:

1. Load **private knowledge** from files on disk (employee bios, product docs).
2. When the user asks a question, **look up** which knowledge might be relevant.
3. Send that extra context to an **LLM** (Large Language Model) so answers stay grounded in your data.
4. Wrap everything in a **Gradio chat UI** so anyone can talk to it in the browser.

This is a deliberately **simple** version — keyword matching instead of vector search — so you can see each piece clearly before adding embeddings and databases later.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **LLM** | A Large Language Model — AI trained on text that can answer questions and chat (e.g. GPT). |
| **RAG** | Retrieval-Augmented Generation — fetch relevant documents first, then let the LLM answer using them. |
| **Knowledge base** | Your company's files (markdown here) that the bot is allowed to cite. |
| **Context** | Extra text pasted into the prompt so the model knows facts it was not trained on. |
| **System message** | Hidden instructions at the start of every API call — sets personality and rules. |
| **Chat history** | Previous user/assistant turns so the bot remembers the conversation. |
| **Gradio** | A Python library that builds web UIs for AI demos with very little code. |
| **OpenAI API** | Cloud service that runs GPT models; you send messages, get a reply. |
| **`.env` / API key** | Secret key stored outside your code so you do not leak it on GitHub. |
| **Keyword lookup** | This script's simple retrieval: if a word in the question matches a knowledge key, include that file. |

**What this script actually does (in order):**

1. Load API key and create an OpenAI client.
2. Read all employee and product markdown files into a Python dictionary.
3. Define how to find relevant context from the user's message.
4. Build a `chat()` function that calls GPT with system prompt + context + history.
5. Launch a Gradio chat interface in your browser.

**Run from:** `code/week5/` (so `knowledge-base/` paths resolve correctly):

```bash
cd LLM-UDY/AI-ENG-CORE/code/week5
uv run python week5_1-simple.py
```

---

## Line 1: `import os`

**What:** Brings in Python's built-in **`os`** module ("operating system").

**Why:** Line 9 uses **`os.getenv('OPENAI_API_KEY')`** to read your secret key from the environment (loaded from `.env` on line 8).

**Alternatives:**

| Option | Effect |
|--------|--------|
| Hard-code the key in the file | Works locally but **dangerous** — anyone with the file can steal your key. |
| Use `os.environ['OPENAI_API_KEY']` | Same source, but **crashes** if the key is missing instead of returning `None`. |
| Skip `os` and pass key only to `OpenAI(api_key=...)` | Still need *some* way to load the key; `os.getenv` is standard. |

---

## Line 2: `import glob`

**What:** Imports **`glob`** — a module that finds file paths matching a pattern (like `knowledge-base/employees/*`).

**Why:** Lines 15 and 22 use **`glob.glob(...)`** to list every file in the employees and products folders without hard-coding each filename.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`pathlib.Path.glob("knowledge-base/employees/*")`** | More modern; returns `Path` objects instead of strings. Same idea. |
| **Manual list** `["employees/Alex Chen.md", ...]` | Fine for 2 files; breaks when you add employees. |
| **`os.listdir("knowledge-base/employees")`** | Lists names only; you must join folder + name yourself. |

---

## Line 3: `from dotenv import load_dotenv`

**What:** Imports **`load_dotenv`** from the **`python-dotenv`** package (installed via pip/uv).

**Why:** Reads a **`.env`** file in your project and puts values like `OPENAI_API_KEY=sk-...` into the environment so **`os.getenv`** can find them.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Export key in terminal: `export OPENAI_API_KEY=sk-...` | Works without `.env`; must redo every new terminal session. |
| Cloud secret manager (AWS, Vault) | Production pattern; overkill for a learning script. |
| No dotenv, key in IDE env settings | Works but less portable for teammates. |

---

## Line 4: `from pathlib import Path`

**What:** Imports **`Path`** — a clean way to work with file and folder paths.

**Why:** Line 18 uses **`Path(filename).stem`** to get the filename without extension (e.g. `Alex Chen.md` → `Alex Chen`), then splits to grab the last name.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`os.path.basename` + `os.path.splitext`** | Older style; same result, more verbose. |
| **String split** `filename.split("/")[-1]` | Fragile on Windows (`\` vs `/`). |

---

## Line 5: `import gradio as gr`

**What:** Imports **Gradio** and aliases it as **`gr`** (shorter to type).

**Why:** Line 68 builds a **`gr.ChatInterface`** — a ready-made chat UI with message box, history, and send button.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **Streamlit** | Another popular UI lib; different API (`st.chat_message`). |
| **Custom Flask/FastAPI + HTML** | Full control; much more code. |
| **Terminal-only `input()` loop** | No browser; fine for debugging, not for demos. |

---

## Line 6: `from openai import OpenAI`

**What:** Imports OpenAI's official Python SDK class **`OpenAI`**.

**Why:** Line 11 creates a client; line 65 calls **`openai.chat.completions.create(...)`** to talk to GPT.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`requests.post` to API URL** | Possible but you handle JSON, errors, retries yourself. |
| **Anthropic / other SDK** | Different models; same chat pattern with different client. |
| **Local Ollama** | Free, offline; change client `base_url` (see week 4 scripts). |

---

## Line 8: `load_dotenv(override=True)`

**What:** Loads variables from a **`.env`** file into the process environment. **`override=True`** means `.env` values **replace** any already-set env vars.

**Why:** Must run **before** `os.getenv` on line 9. Without it, `OPENAI_API_KEY` is often `None` even if `.env` exists.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`load_dotenv()` without override** | Existing shell exports win; `.env` only fills gaps. |
| **`load_dotenv(Path("../../.env"))`** | Explicit path to project root — safer if you run from different folders. |
| **Skip load_dotenv** | Only works if the key is already exported in the shell. |

---

## Line 9: `openai_api_key = os.getenv('OPENAI_API_KEY')`

**What:** Reads the environment variable **`OPENAI_API_KEY`** into a variable.

**Why:** Keeps the secret out of source code. The script could pass this to **`OpenAI(api_key=openai_api_key)`** explicitly; line 11 uses the default constructor which also reads this env var automatically.

**Note:** This line stores the key but line 11 does not pass it — **`OpenAI()`** still picks it up from the environment after `load_dotenv()`.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`OpenAI(api_key=openai_api_key)`** | Fails fast if key is `None` with a clear error. |
| **Different env name** | Must match your `.env` key name exactly. |

---

## Line 10: `MODEL = "gpt-4.1-nano"`

**What:** A **constant** (all caps by convention) holding the GPT model name sent to the API.

**Why:** One place to swap models. **`gpt-4.1-nano`** is a small, fast, cheaper GPT variant — good for learning and simple Q&A.

**Alternatives:**

| Model | Effect |
|-------|--------|
| **`gpt-4o`** | Smarter, slower, costs more per token. |
| **`gpt-4o-mini`** | Balance of cost and quality. |
| **`gpt-5` / newer IDs** | Course may update names; check OpenAI docs for current IDs. |

---

## Line 11: `openai = OpenAI()`

**What:** Creates an **OpenAI API client** object stored in variable **`openai`**.

**Why:** Reused on every chat message (line 65). The client handles HTTP, auth headers, and retries.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`OpenAI(api_key="sk-...")`** | Works but never commit real keys. |
| **New client per request** | Wasteful; same client is fine for the whole app. |

---

## Line 13: `knowledge = {}`

**What:** Creates an empty **dictionary** `{}` that will map **lookup keys → file contents**.

**Why:** Fast lookup later: **`knowledge["chen"]`** returns Alex Chen's bio text. Dictionaries give O(1) average lookup by key.

**Alternatives:**

| Option | Effect |
|--------|--------|
| **List of `(key, text)` tuples** | Must scan every item — slow with many docs. |
| **SQLite / vector DB** | Scales to thousands of docs; this lesson stays simple. |

---

## Lines 15–20: Load employee files

```python
filenames = glob.glob("knowledge-base/employees/*")

for filename in filenames:
    name = Path(filename).stem.split(' ')[-1]
    with open(filename, "r", encoding="utf-8") as f:
        knowledge[name.lower()] = f.read()
```

**What:** Finds every file in `knowledge-base/employees/`, extracts the **last word of the filename** as the key, stores lowercase → full file text.

**Line by line:**

| Line | What happens |
|------|--------------|
| **15** | **`glob.glob("knowledge-base/employees/*")`** — list paths like `knowledge-base/employees/Alex Chen.md`. The `*` means "any filename." |
| **17** | Loop each file path. |
| **18** | **`Path(filename).stem`** → `Alex Chen` (no `.md`). **`.split(' ')[-1]`** → `Chen` (last word). So questions containing "chen" can retrieve this bio. |
| **19** | **`with open(..., encoding="utf-8")`** — open safely; auto-closes when block ends. UTF-8 handles accents and emoji in markdown. |
| **20** | **`knowledge[name.lower()]`** — key is **`chen`**, value is entire markdown string. |

**Why last name only?** So the user can ask "Who is Alex Chen?" — word **`chen`** matches the key. First name **`alex`** is also stored if you used full stem — here only last name is the key.

**Alternatives:**

| Key strategy | Effect |
|--------------|--------|
| Full name lowercase `"alex chen"` | User must say both words as one key — harder with simple word split. |
| Multiple keys per file | Map both `alex` and `chen` to same text — better recall. |
| Embeddings + similarity | Industry standard RAG; not keyword-based. |

---

## Lines 22–27: Load product files

```python
filenames = glob.glob("knowledge-base/products/*")

for filename in filenames:
    name = Path(filename).stem
    with open(filename, "r", encoding="utf-8") as f:
        knowledge[name.lower()] = f.read()
```

**What:** Same pattern for products, but the key is the **full filename stem** (e.g. `dinosaur.md` → key **`dinosaur`**).

**Why:** Product files are named `dinosaur.md`, `seats.md` — one word each, so no need to split on spaces.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Also load `contracts/` and `company/` | Broader knowledge; more keys in `knowledge`. |
| **Recursive glob** `**/*` | All markdown under knowledge-base in one loop. |

---

## Lines 30–37: `SYSTEM_PREFIX`

```python
SYSTEM_PREFIX = """
You represent T-REX RIDERS, the random company.
...
Relevant context:
"""
```

**What:** A multi-line **string constant** — the fixed part of the **system message** telling GPT who it is and how to behave.

**Why:** System messages are not shown to the end user in the UI but strongly steer the model: company name, brevity, honesty ("if you don't know, say so"), and a slot where **relevant context** gets appended (line 63).

**Alternatives:**

| Change | Effect |
|--------|--------|
| Longer, stricter rules | More consistent tone; uses more tokens every request. |
| Shorter prefix | Cheaper; model may wander off-brand. |
| Put context in user message instead | Some apps do this; system role is cleaner for "always follow these rules." |

---

## Lines 40–43: `get_relevant_context(message)`

```python
def get_relevant_context(message):
    text = ''.join(ch for ch in message if ch.isalpha() or ch.isspace())
    words = text.lower().split()
    return [knowledge[word] for word in words if word in knowledge]
```

**What:** Defines a function that returns a **list of knowledge strings** whose keys appear as words in the user's message.

**Line by line:**

| Line | What happens |
|------|--------------|
| **40** | **`def get_relevant_context(message):`** — `message` is the user's question string. |
| **41** | **Generator expression** — keep only letters and spaces; strips punctuation (`?`, `,`, etc.) so `Chen?` → `Chen`. |
| **42** | Lowercase and split on whitespace → list of words. |
| **43** | **List comprehension** — for each word, if that word is a key in `knowledge`, include `knowledge[word]`. Unknown words are skipped (no error). |

**Why this is "dumb" retrieval on purpose:** Easy to read and debug. "Who is Alex Chen and what is dinosaur product?" → words `chen` and `dinosaur` match → two context chunks.

**Alternatives:**

| Approach | Effect |
|----------|--------|
| **Substring search** `"chen" in message.lower()` | Matches inside words; more false positives. |
| **Embedding similarity** | Finds related docs even without exact words; needs extra libraries. |
| **BM25 / keyword scoring** | Ranks multiple docs; returns top-k only. |

---

## Line 46: Demo print

```python
print(get_relevant_context("Who is Alex Chen and what is dinosaur product?"))
```

**What:** Runs the lookup once at startup and prints the list of matching knowledge texts.

**Why:** **Debugging / learning** — you see retrieval work before opening the chat UI. Remove or comment out in production.

**Alternatives:** Use **`logging.debug(...)`** instead of `print` for cleaner output control.

---

## Lines 49–56: `additional_context(message)`

```python
def additional_context(message):
    relevant_context = get_relevant_context(message)
    if not relevant_context:
        result = "There is no additional context relevant to the user's question."
    else:
        result = "The following additional context might be relevant..."
        result += "\n\n".join(relevant_context)
    return result
```

**What:** Turns the list from `get_relevant_context` into one **string** suitable for pasting into the system prompt.

**Why:** The LLM needs prose, not a Python list. **`"\n\n".join(...)`** separates multiple docs with blank lines. If nothing matched, it still tells the model explicitly — avoids hallucinating employee facts.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Return empty string when no hits | Model may guess; worse for factual Q&A. |
| Add source filenames in the string | Helps citations ("from dinosaur.md"). |

---

## Line 59: Second demo print

```python
print(additional_context("Who is Alex Chen?"))
```

**What:** Prints the formatted context string for a sample question.

**Why:** Same as line 46 — teaches what gets injected into the prompt. Safe to remove later.

---

## Lines 62–66: `chat(message, history)`

```python
def chat(message, history):
    system_message = SYSTEM_PREFIX + additional_context(message)
    messages = [{"role": "system", "content": system_message}] + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content
```

**What:** Core function Gradio calls on each user send — builds the API payload and returns the assistant's reply text.

**Line by line:**

| Line | What happens |
|------|--------------|
| **62** | **`history`** — Gradio passes prior turns as list of `{"role": "user"|"assistant", "content": "..."}`. |
| **63** | Concatenate fixed system prefix + dynamic context for **this** question. |
| **64** | **Message list order matters:** system first, then old turns, then current user message. |
| **65** | API call with chosen **`MODEL`**. Network round-trip; costs tokens. |
| **66** | Extract text from first choice. OpenAI can return multiple `choices`; chat apps almost always use `[0]`. |

**Why `history + [new user]`:** Multi-turn chat — "What products does he work on?" after asking about Alex Chen still works if history is included.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Omit history | Cheaper tokens; no follow-up memory. |
| **`stream=True`** | Tokens appear live in UI; needs different Gradio wiring. |
| **`temperature=0`** | More deterministic answers; add to `create(...)`. |

---

## Line 68: Launch Gradio UI

```python
view = gr.ChatInterface(chat).launch(inbrowser=True)
```

**What:** Creates a chat UI wired to **`chat`**, starts a local web server, opens your browser.

**Line by line:**

| Part | What |
|------|------|
| **`gr.ChatInterface(chat)`** | Passes your function; Gradio handles `message` and `history` args automatically. |
| **`.launch()`** | Starts server (default `http://127.0.0.1:7860`). Blocks until you stop the script. |
| **`inbrowser=True`** | Opens a tab automatically. |
| **`view =`** | Stores the Blocks object; rarely needed unless you extend the app. |

**Alternatives:**

| Option | Effect |
|--------|--------|
| **`launch(share=True)`** | Temporary public URL via Gradio tunnel — demo to friends. |
| **`gr.Blocks` custom layout** | More buttons/fields (see week 4 porting UIs). |
| **`inbrowser=False`** | Copy URL from terminal manually. |

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Different company / tone | Edit `SYSTEM_PREFIX` |
| More knowledge folders | Add `glob.glob("knowledge-base/contracts/*")` loops |
| Better retrieval | Replace `get_relevant_context` with embeddings |
| Cheaper / faster model | Change `MODEL` |
| Run from project root | Use `Path(__file__).parent / "knowledge-base/..."` in globs |
| Remove startup prints | Delete or comment lines 46 and 59 |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **RAG** | Retrieve documents, then generate an answer with an LLM |
| **System message** | Hidden instructions sent with every API call |
| **Knowledge dict** | In-memory map from keywords to document text |
| **Gradio ChatInterface** | Pre-built chat UI calling your Python function |
| **Token** | Billing unit for API calls; longer prompts = more tokens |
| **Retrieval** | Finding which docs matter for a question — here, keyword match |
