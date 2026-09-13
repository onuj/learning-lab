# week5_3-retriever.py — Line-by-Line Guide

**Source file:** `code/week5/week5_3-retriever.py`

This script is the **chat app** that uses the vector database built in `week5_2-langchain.py`. Together they are one RAG (Retrieval-Augmented Generation) system:

| Script | Job | Analogy |
|--------|-----|---------|
| **week5_1-simple.py** | Chat + **keyword** lookup | Find a file only if the user types the exact last name (`chen`) |
| **week5_2-langchain.py** | **Build the index** (chunk → embed → save to disk) | Fill a library's card catalog |
| **week5_3-retriever.py** (this file) | **Search the index** + ask GPT | Look up related cards, then answer using those pages |

You do **not** load markdown files here. You reopen the saved **Chroma** folder (`vector_db/`), search it by **meaning** (not exact words), paste the matching chunks into a prompt, and let GPT answer.

**Prerequisite:** Run `week5_2-langchain.py` at least once first, from the same folder. This script only **reads** `vector_db/`; it never creates it.

**Run from:** `code/week5/` (so it finds `vector_db/`):

```bash
cd LLM-UDY/AI-ENG-CORE/code/week5
uv run python week5_2-langchain.py   # once, to build the database
uv run python week5_3-retriever.py   # then this chat app
```

---

## Before you read the code: words you will see

If you have not touched this in years, start here. The same ideas appear in almost every modern company chatbot.

| Term | Plain English |
|------|---------------|
| **LLM** | Large Language Model — the chat model (here: GPT via OpenAI). It does **not** automatically know your private files. |
| **RAG** | Retrieval-Augmented Generation — **search your docs first**, then generate an answer using what you found. |
| **Embedding** | A list of numbers that represent the *meaning* of a piece of text. Similar meanings → similar numbers. |
| **Vector** | That list of numbers. "Vector search" means "find texts whose number-lists are closest." |
| **Vector store / vector DB** | A database built for those number-lists. Here: **Chroma**, stored on disk as the folder `vector_db/`. |
| **Retriever** | A small wrapper around the vector store: you give it a question, it returns the most similar document chunks. |
| **Chunk** | A slice of a knowledge-base file (created in week 5.2). The DB stores chunks, not whole files. |
| **Context** | The retrieved chunk text pasted into the prompt so GPT can cite your company facts. |
| **System message** | Hidden instructions: who the bot is, and the retrieved context. The user does not see this box in the chat UI. |
| **Human / user message** | The actual question the person typed. |
| **Temperature** | How random the model's wording is. `0` = as deterministic as GPT allows. |
| **Gradio** | Tiny Python library that turns a function into a browser chat window. |

**The one idea that makes this different from week 5.1:**

Week 5.1 only finds a doc if a **word in the question matches a filename key** (`"chen"` → `Alex Chen.md`).  
This script finds docs if they are **semantically close**. "Who is the giant employee?" can still retrieve **Ben Gigantor** even if the user never typed `gigantor`.

**What this script actually does (in order):**

1. Load your OpenAI API key from `.env`.
2. Recreate the **same embedding model** used when the database was built.
3. Open the existing Chroma folder on disk.
4. Wrap it as a **retriever** (question in → related chunks out).
5. Create a GPT chat client.
6. On each user question: retrieve chunks → stuff them into a system prompt → call GPT → return the reply.
7. Launch a Gradio chat UI in the browser.

---

## How the pieces connect (mental model)

```
User types: "Who is Ben?"
        │
        ▼
  Retriever (Chroma + embeddings)
        │  finds ~4 similar chunks from vector_db/
        ▼
  System prompt = personality rules + those chunks
        │
        ▼
  GPT (ChatOpenAI)
        │  reads the chunks, writes an answer
        ▼
  Gradio shows the answer
```

GPT is still just a language model. It only "knows" Ben because **this script pasted Ben's bio into the prompt for that one request**. Next request, retrieval happens again from scratch.

---

## Lines 1–7: Imports

```python
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from langchain_chroma import Chroma
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_huggingface import HuggingFaceEmbeddings
import gradio as gr
```

**What:** Bring in the libraries this chat app needs. Nothing runs yet.

| Line | Import | Job in this file |
|------|--------|------------------|
| **1** | `load_dotenv` | Read `.env` so `OPENAI_API_KEY` exists before GPT is called |
| **2** | `ChatOpenAI` | LangChain's wrapper around OpenAI chat models (GPT) |
| **4** | `Chroma` | Open the on-disk vector database |
| **5** | `SystemMessage`, `HumanMessage` | Typed chat messages (roles: system vs user) |
| **6** | `HuggingFaceEmbeddings` | Turn the question into the same kind of vector used in week 5.2 |
| **7** | `gradio as gr` | Browser chat UI |

**Why LangChain instead of the raw `openai` SDK (week 5.1)?** So retrieval, prompts, and the LLM share one ecosystem. `ChatOpenAI` is the same idea as `OpenAI().chat.completions.create(...)`, just in LangChain's message objects.

**Why Hugging Face embeddings here if GPT is the chatbot?** Two different models, two different jobs:

| Model | Job | Runs where | Costs |
|-------|-----|------------|-------|
| `all-MiniLM-L6-v2` | Turn text into vectors for **search** | Locally on your machine | Free after download |
| `gpt-4.1-nano` | **Write** the answer | OpenAI's cloud | API tokens |

**To change things:**

| Goal | Change |
|------|--------|
| Skip the UI, print in the terminal | Drop `gradio`; call `answer_question(...)` yourself |
| Use Anthropic / another chat model | Swap `ChatOpenAI` for that provider's LangChain chat class |
| Use OpenAI embeddings (paid) | `from langchain_openai import OpenAIEmbeddings` — **must match** however week 5.2 built the DB |

---

## Lines 9–11: Constants and secrets

```python
MODEL = "gpt-4.1-nano"
DB_NAME = "vector_db"
load_dotenv(override=True)
```

**What:**

| Name | Meaning |
|------|---------|
| `MODEL` | Which GPT variant answers questions |
| `DB_NAME` | Folder name of the Chroma database on disk |
| `load_dotenv(override=True)` | Load `.env`; **replace** any already-set env vars with file values |

**Why `override=True`:** If your shell has a stale or empty `OPENAI_API_KEY`, the `.env` file still wins.

**Why this must run before `ChatOpenAI(...)`:** LangChain's OpenAI client reads `OPENAI_API_KEY` from the environment. Load secrets first, create the client second.

**To change things:**

| Change | Effect |
|--------|--------|
| `MODEL = "gpt-4o-mini"` | Usually smarter; slower and more expensive |
| `DB_NAME = "my_chroma"` | Must match the folder week 5.2 wrote |
| `load_dotenv()` without override | Existing shell exports win; `.env` only fills gaps |

---

## Lines 13–14: Reopen the vector database

```python
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma(persist_directory=DB_NAME, embedding_function=embeddings)
```

**What:**

1. Create the **embedding function** — the math that turns a sentence into 384 numbers.
2. Open `vector_db/` **without rebuilding it**. Chunks and their vectors are already on disk from week 5.2.

**Why you need embeddings again at query time:** The database stored *vectors*. To search, the **question** must be turned into a vector **the same way**. Then Chroma finds stored chunks whose vectors are nearest.

**Critical: the embedding model must match week 5.2.**

Week 5.2 used `sentence-transformers/all-MiniLM-L6-v2`. This file uses the short name `all-MiniLM-L6-v2`. Those are the **same model** on Hugging Face (short name vs full Hub id). If you later switch week 5.2 to a different model, change **both** scripts or search quality collapses — like using miles on the catalog and kilometers on the ruler.

**First run:** Hugging Face may download `all-MiniLM-L6-v2` (~80MB) if it is not cached yet. Needs the `sentence-transformers` package (already used in week 5.2).

**If `vector_db/` is missing:** This line will open an **empty** store (or error, depending on Chroma version). You will get no useful context. Fix: run week 5.2 from `code/week5/` first.

**To change things:**

| Goal | How |
|------|-----|
| Point at another folder | Change `DB_NAME` and rebuild with week 5.2 |
| Rebuild from this script | Don't — that is week 5.2's job (`Chroma.from_documents(...)`) |
| Filter by metadata (`doc_type="employees"`) | Add a Chroma search filter later; not in this beginner version |

**Learn more:** [LangChain Chroma](https://python.langchain.com/docs/integrations/vectorstores/chroma/)

---

## Line 16: `retriever = vectorstore.as_retriever()`

**What:** Turns the vector store into a **retriever** — an object whose job is: *given a string, return related documents*.

**Why a retriever instead of calling Chroma directly?** LangChain's standard interface. Later you can swap Chroma for another store, or wrap this retriever in a chain, without rewriting `answer_question`.

**What it does by default (you did not pass extra options):**

| Setting | Default | Meaning |
|---------|---------|---------|
| Search type | similarity | Closest vectors by cosine/L2 distance |
| `k` | typically **4** | Return the 4 nearest chunks |

So every question retrieves about **four** short pieces of markdown, not the whole knowledge base.

**To change things:**

```python
retriever = vectorstore.as_retriever(search_kwargs={"k": 8})
```

| Change | Effect |
|--------|--------|
| Larger `k` | More context in the prompt — better coverage, more tokens, more noise |
| Smaller `k` (e.g. 2) | Cheaper, tighter answers; might miss a relevant chunk |
| `search_type="mmr"` | Diversify results so you don't get 4 near-duplicate chunks |
| `vectorstore.similarity_search(question, k=4)` | Same idea without the retriever wrapper |

**Learn more:** [LangChain retrievers](https://python.langchain.com/docs/concepts/retrievers/)

---

## Line 17: `llm = ChatOpenAI(temperature=0, model_name=MODEL)`

**What:** Creates a reusable GPT client. `temperature=0` asks for the least-random answers. `model_name` is `gpt-4.1-nano`.

**Why create it once at startup, not inside `answer_question`:** Same client for every chat turn. Creating a new HTTP client per message is wasted work.

**Why temperature 0 for a company FAQ bot:** You want facts from context, not creative riffs. The model can still vary slightly; 0 is "as stable as this API allows."

**To change things:**

| Change | Effect |
|--------|--------|
| `temperature=0.7` | More varied wording; worse for strict policy Q&A |
| `ChatOpenAI(model=MODEL)` | Newer LangChain prefers `model=` over `model_name=` — same idea |
| Local Ollama | Different class / `base_url`; embeddings can stay Hugging Face |

---

## Lines 19–20: Practice calls (results are thrown away)

```python
retriever.invoke("Who is Ben?")
llm.invoke("Who is Ben?")
```

**What:** Two **standalone experiments** that run once at startup:

| Call | What it actually does |
|------|------------------------|
| `retriever.invoke("Who is Ben?")` | Searches `vector_db/` for chunks about Ben. Returns a list of `Document` objects. |
| `llm.invoke("Who is Ben?")` | Asks GPT **with no company context**. GPT may guess or say it doesn't know. |

**Why they exist:** Learning leftovers — so you can `print(...)` them while studying. As written, the return values are **not saved**, so you see nothing in the terminal unless you wrap them in `print`.

**Why this contrast matters:** Line 19 is retrieval. Line 20 is a naked LLM. The whole point of RAG (lines 32–37) is to **combine** them: retrieve first, then ask GPT with those docs.

**To change things:**

```python
print(retriever.invoke("Who is Ben?"))  # see chunk text + metadata
print(llm.invoke("Who is Ben?").content)  # see the ungrounded GPT answer
```

Delete both lines once you are comfortable — they cost a retrieval + an extra API call every time you launch the UI.

---

## Lines 22–29: System prompt template

```python
SYSTEM_PROMPT_TEMPLATE = """
You are a knowledgeable, friendly assistant representing the company T-REX RIDERS'.
You are chatting with a user about T-REX RIDERS'.
If relevant, use the given context to answer any question.
If you don't know the answer, say so.
Context:
{context}
"""
```

**What:** A multi-line string with a hole named `{context}`. Later, `.format(context=...)` fills that hole with retrieved chunk text.

**Why a template instead of concatenating strings by hand?** One readable prompt. The personality stays fixed; only the retrieved docs change per question.

**What each instruction is doing:**

| Sentence | Why it is there |
|----------|-----------------|
| Represent T-REX RIDERS' | Brand / persona — answers sound like a company assistant |
| Use the given context if relevant | Permission to rely on retrieved text (not only GPT's training data) |
| If you don't know, say so | Reduces **hallucination** — inventing employees or policies |
| `Context:` + `{context}` | The actual facts for this turn |

**Apostrophe in `RIDERS'`:** Copied from this source file. Week 5.1's docs used a slightly different company spelling. The model does not care; humans reading the UI copy might.

**To change things:**

| Goal | Edit |
|------|------|
| Stricter "only use context" | Add: `Answer only from Context. If Context is empty, say you don't have that information.` |
| Citations | Ask it to mention `metadata["source"]` (you'd need to include filenames in the context string) |
| Different company | Change the two T-REX RIDERS' lines |

---

## Lines 32–37: `answer_question` — the RAG loop

```python
def answer_question(question: str, history):
    docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(context=context)
    response = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=question)])
    return response.content
```

This is the entire product. Gradio calls it every time the user hits send.

### Line 32: Function signature

**What:** `question` is the latest user text. `history` is prior turns (list of messages) that Gradio always passes into `ChatInterface`.

**Why `history` is unused:** This beginner version is **stateless**. Follow-ups like "What team is he on?" after "Who is Ben?" may fail because:

1. The retriever only sees `"What team is he on?"` — the word *he* is not in the vector DB.
2. GPT does not receive previous turns, so it also doesn't know *he* = Ben.

Week 5.1 **did** pass `history` into the OpenAI messages list. You can add that here later (see "What to change").

### Line 33: `docs = retriever.invoke(question)`

**What:** Embed the question, search Chroma, get a list of LangChain `Document` objects (default ~4).

Each `Document` has:

| Field | Meaning |
|-------|---------|
| `doc.page_content` | The chunk text (used below) |
| `doc.metadata` | Extra labels from week 5.2, e.g. `source`, `doc_type` (not used in this script) |

**Why invoke on the question, not the whole chat:** Simple and cheap. The search query **is** the user's latest sentence.

### Line 34: Join chunks into one string

**What:** Take each chunk's text and glue them with a blank line between (`"\n\n"`).

**Why:** The LLM needs one prose blob, not a Python list. Blank lines help it see "this is a new excerpt."

**If retrieval finds nothing:** `docs` is empty → `context` is `""` → the prompt still says `Context:` with nothing under it. The "if you don't know, say so" line is what should kick in.

### Line 35: Fill the template

**What:** `{context}` is replaced with the joined chunk text. Result is the full system prompt for **this** turn.

**Why per-question:** Different questions retrieve different chunks. You do not reuse yesterday's context.

### Line 36: Call GPT with two messages

**What:** Send a list of two LangChain messages:

1. **`SystemMessage`** — rules + retrieved context  
2. **`HumanMessage`** — the user's question  

**Why this order:** System first (how to behave + facts), user second (what to answer). Same pattern as week 5.1's `{"role": "system"}` then `{"role": "user"}`.

**Why not dump context into the user message?** You can; putting facts in the system role is a common way to say "these are your source materials."

This **costs API tokens** every send: system prompt (including chunks) + question + generated answer.

### Line 37: Return only the text

**What:** `response` is a LangChain message object. `.content` is the assistant's string. Gradio needs a string (or streaming chunks), not the whole object.

**To change things:**

| Goal | How |
|------|-----|
| Use chat history | Build a message list: system + converted `history` + current human message |
| Show sources in the UI | Append `doc.metadata["source"]` to the returned string |
| Debug retrieval | `print(context)` or return context above the answer while learning |
| Stream tokens | Use `llm.stream(...)` and a Gradio streaming ChatInterface |
| Guard empty retrieval | If `not docs: return "I don't have that in the knowledge base."` without calling GPT |

---

## Line 40: Commented manual test

```python
# answer_question("Who is Averi Lancaster?", [])
```

**What:** A disabled one-liner. Uncomment to call the RAG function from the terminal with empty history.

**Why Averi Lancaster?** That name may **not** be in the knowledge base — a useful test of "if you don't know, say so." Compare with `"Who is Ben?"` (Ben Gigantor **is** in `knowledge-base/employees/`).

**To change things:** Uncomment, add `print(...)`, run without Gradio when debugging prompts.

---

## Line 41: Launch the chat UI

```python
gr.ChatInterface(answer_question).launch()
```

**What:** Builds a chat page, wires it to `answer_question`, starts a local web server (usually `http://127.0.0.1:7860`). The process **blocks** until you stop it (Ctrl+C).

**Why `ChatInterface`:** Zero layout code. It already knows to call `fn(message, history)`.

**Compared with week 5.1:** That script used `.launch(inbrowser=True)` to open a tab automatically. This one does not — copy the URL from the terminal, or add `inbrowser=True`.

**To change things:**

| Option | Effect |
|--------|--------|
| `.launch(inbrowser=True)` | Open a browser tab for you |
| `.launch(share=True)` | Temporary public Gradio URL (don't use with real secrets in prompts) |
| Custom title / examples | `gr.ChatInterface(answer_question, title="T-REX RIDERS", examples=["Who is Ben?"])` |

---

## Week 5.1 vs 5.2 vs 5.3 — when to reopen which file

| You want to… | File |
|--------------|------|
| Understand RAG with **no** embeddings | `week5_1-simple.py` |
| Rebuild or inspect `vector_db/`, plots | `week5_2-langchain.py` |
| Talk to the company bot in a browser | `week5_3-retriever.py` (this) |

Typical loop after you edit a markdown file under `knowledge-base/`:

1. Re-run **week 5.2** so Chroma is rebuilt.  
2. Re-run **week 5.3** so the chat app reopens the new DB.

This script will **not** pick up new files until the database is rebuilt.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Bot uses new/changed docs | Re-run week 5.2, then restart this script |
| Follow-up questions work | Pass `history` into `llm.invoke([...])` (and maybe rewrite the retriever query with the last few turns) |
| More / fewer chunks | `as_retriever(search_kwargs={"k": N})` |
| Different GPT | Change `MODEL` |
| Stricter grounding | Tighten `SYSTEM_PROMPT_TEMPLATE` |
| See what was retrieved | `print` `docs` or `context` inside `answer_question` |
| Remove startup API call | Delete lines 19–20 |
| Run from another directory | Use `Path(__file__).parent / "vector_db"` for `persist_directory` |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **RAG** | Retrieve relevant chunks, then generate an answer with an LLM |
| **Retriever** | Component that maps a question → list of similar documents |
| **Chroma** | Local vector database in the `vector_db/` folder |
| **Embedding model** | Turns text into numbers so similar meanings can be found |
| **`as_retriever()`** | LangChain helper: vector store → retriever interface |
| **`invoke`** | LangChain's "run this" method (retriever or LLM) |
| **System message** | Hidden instructions + context for this request |
| **Hallucination** | Model invents facts that were not in context or training |
| **Temperature** | Randomness of generated wording (`0` = most stable) |
| **Gradio ChatInterface** | Pre-built chat UI that calls your Python function |
| **Stateless chat** | Each turn ignores previous messages — this script's default |
