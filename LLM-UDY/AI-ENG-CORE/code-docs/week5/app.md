# app.py — Line-by-Line Guide

**Source file:** [`code/week5/app.py`](../../code/week5/app.py)

This is the **Gradio chat UI** for the week 5 RAG assistant. It does not build the vector database; it calls `implementation.answer.answer_question`, which searches Chroma and asks the LLM, then shows both the reply and the retrieved context side by side.

| Piece | Job |
|-------|-----|
| `implementation/ingest.py` | Build / refresh `vector_db/` from `knowledge-base/` |
| `implementation/answer.py` | Retrieve chunks + call the chat model |
| **`app.py` (this file)** | Browser UI: chat on the left, context on the right |

**Prerequisite:** Run ingest at least once so `vector_db/` exists.

**Run from:** `code/week5/`:

```bash
cd LLM-UDY/AI-ENG-CORE/code/week5
uv run python implementation/ingest.py   # once (or when docs change)
uv run python app.py
```

---

## Imports

```python
import gradio as gr
from dotenv import load_dotenv
from gradio.themes import Soft

from implementation.answer import answer_question
```

| Line | What | Why | To change things |
|------|------|-----|------------------|
| `gradio as gr` | UI toolkit for Blocks, Chatbot, Markdown, etc. | Builds the browser app without writing HTML/JS. | Swap UI later (Streamlit, custom web) if you outgrow Gradio. |
| `load_dotenv` | Loads `.env` into environment variables. | OpenAI (and other) keys live in `.env`, not in code. | Keep secrets out of git; use `.env.example` for placeholders. |
| `from gradio.themes import Soft` | Soft theme class (Gradio 6-friendly import). | `gr.themes` works at runtime but type checkers often flag it as “not exported.” | Try `Default`, `Monochrome`, or other themes from `gradio.themes`. |
| `answer_question` | Backend: question → (answer text, retrieved docs). | Keeps UI thin; RAG logic stays in `implementation/`. | Change retrieval/prompting in `answer.py`, not here. |

```python
def message_text(content) -> str: ...
def normalize_history(history: list[dict]) -> list[dict]: ...
```

| Piece | What | Why | To change things |
|-------|------|-----|------------------|
| `message_text` | Turns Gradio 6 content (`str` or `[{"type":"text","text":...}]`) into a plain string | Gradio normalizes chatbot messages to typed parts; RAG/LLM code expects strings | Extend if you allow image/file parts |
| `normalize_history` | Maps every history message through `message_text` | Prevents `TypeError` when concatenating prior turns | Keep this before any call into `answer.py` |

```python
load_dotenv(override=True)
```

**What:** Read `.env` and override any existing env vars.  
**Why:** Ensures the keys this process uses match the project file.  
**To change:** Drop `override=True` if you prefer shell exports to win.

---

## Formatting retrieved context

```python
def format_context(context):
    result = "<h2 style='color: #ff7800;'>Relevant Context</h2>\n\n"
    for doc in context:
        result += f"<span style='color: #ff7800;'>Source: {doc.metadata['source']}</span>\n\n"
        result += doc.page_content + "\n\n"
    return result
```

| Piece | What | Why | To change things |
|-------|------|-----|------------------|
| Orange heading | HTML for the right-hand Markdown panel | Makes “what the model saw” obvious | Change color/copy to match brand |
| Loop over `context` | Each item is a LangChain `Document` | Shows source path + chunk text | Filter/limit docs, or show scores if you add them in `answer.py` |

---

## Chat turn handler

```python
def chat(history):
    normalized = normalize_history(history)
    last_message = normalized[-1]["content"]
    prior = normalized[:-1]
    answer, context = answer_question(last_message, prior)
    history = list(history) + [{"role": "assistant", "content": answer}]
    return history, format_context(context)
```

| Piece | What | Why | To change things |
|-------|------|-----|------------------|
| `normalize_history` | Stringify Gradio 6 typed content parts | `answer_question` / LangChain expect plain strings | Keep this adapter at the UI boundary |
| `last_message` / `prior` | Latest user text + earlier turns | Feeds RAG retrieval and chat context | Pass full history if your backend needs it differently |
| Return `(history, markdown)` | Updates chatbot + context panel | One submit drives both columns | Add a third output (e.g. debug) if you extend the UI |

---

## Building the UI

```python
theme = Soft(font=["Inter", "system-ui", "sans-serif"])

with gr.Blocks(title="T-REX RIDERS", theme=theme) as ui:
    ...
    chatbot = gr.Chatbot(
        label="💬 Conversation", height=600, buttons=["copy"]
    )
```

| Piece | What | Why | To change things |
|-------|------|-----|------------------|
| `Soft(...)` | Theme object passed to `launch(theme=...)` | Gradio 6 moved app-level `theme` off `Blocks(...)` | Pass other `font=` lists or another theme class |
| `gr.Blocks` | Layout container | Two-column custom UI (chat + context) | Use `ChatInterface` only if you drop the context panel |
| `buttons=["copy"]` | Gradio 6 copy control | Replaces removed `show_copy_button=True` | Add `"copy_all"` / `"share"` as needed |
| No `type="messages"` | Messages format is the only format in Gradio 6 | Old `type=` argument was removed and breaks type checkers / runtime | Keep dict messages in `history` |

```python
message.submit(...).then(chat, ...)
ui.launch(inbrowser=True)
```

**What:** On Enter, append the user message, then run `chat` and refresh both panels; open the app in a browser.  
**Why:** Separating “put user message in history” from “call RAG” keeps the UI responsive and easy to read.  
**To change:** Set `share=True` for a temporary public link, or remove `inbrowser=True` if you open the URL yourself.

---

## Quick glossary

| Term | Plain English |
|------|---------------|
| **Gradio Blocks** | DIY layout mode: you place rows/columns and wire events yourself. |
| **Messages format** | Chat history as a list of `{"role": "user"|"assistant", "content": "..."}` dicts. |
| **RAG** | Retrieve relevant docs first, then generate an answer using them. |
| **Retrieved context** | The chunks shown on the right — what the model was given beyond the chat. |
| **Theme** | Gradio’s built-in look-and-feel (colors, fonts, spacing). |
