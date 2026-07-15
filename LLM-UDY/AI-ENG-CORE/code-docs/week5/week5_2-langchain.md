# week5_2-langchain.py — Line-by-Line Guide

**Source file:** `code/week5/week5_2-langchain.py`

This script builds a **full RAG data pipeline** for the T-REX RIDERS knowledge base:

1. Measure knowledge base size (characters + **tokens**).
2. Load markdown files as LangChain **`Document`** objects with metadata.
3. **Split** into chunks for embedding.
4. Embed chunks locally with **Hugging Face** (`sentence-transformers/all-MiniLM-L6-v2`).
5. Store vectors in **Chroma** on disk (`vector_db/`).
6. **Visualize** embeddings with **t-SNE** + **Plotly** (2D and 3D scatter plots).

**Run from:** `code/week5/`:

```bash
cd LLM-UDY/AI-ENG-CORE/code/week5
uv run python week5_2-langchain.py
```

**Dependencies added for this script:** `sentence-transformers` (required by `HuggingFaceEmbeddings`).

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Token** | A piece of text the model counts — not always one word. |
| **Chunk** | A smaller slice of a document after splitting. |
| **Embedding** | A list of numbers representing text meaning — similar texts get similar vectors. |
| **Vector store** | Database that stores embeddings and finds nearest matches (Chroma here). |
| **sentence-transformers** | Hugging Face library that runs embedding models locally on CPU/GPU. |
| **384 dimensions** | `all-MiniLM-L6-v2` outputs 384 numbers per chunk. |
| **t-SNE** | Reduces high-dimensional vectors to 2D/3D for plotting. |
| **Metadata** | Extra labels on each chunk (`source`, `doc_type`) for filtering and colors. |
| **RAG** | Retrieval-Augmented Generation — fetch relevant chunks, then ask an LLM. |

**What this script does (in order):**

1. Count characters and tokens across all `.md` files.
2. Load 22 documents, split into ~104 chunks.
3. Embed chunks and save to Chroma.
4. Print vector count and dimensionality.
5. Open interactive 2D then 3D Plotly charts in the browser.

---

## Lines 1–11: Imports

| Line | Import | Purpose |
|------|--------|---------|
| **1** `os` | Paths, `exists()` for Chroma folder |
| **2** `glob` | Find markdown files and folders |
| **3** `tiktoken` | Count tokens like OpenAI models |
| **4** `numpy` | Embedding arrays for t-SNE |
| **5** `load_dotenv` | Load `.env` if you add API keys later |
| **6** `Chroma` | Vector database integration |
| **7** `HuggingFaceEmbeddings` | Local embeddings via sentence-transformers |
| **8** `Document` | LangChain document type |
| **9** `RecursiveCharacterTextSplitter` | Smart text chunking |
| **10** `TSNE` | Dimensionality reduction for plots |
| **11** `plotly.graph_objects` | Interactive scatter plots |

**Removed imports (not used in this file):**

| Removed | Why |
|---------|-----|
| `OpenAIEmbeddings` | Script uses local Hugging Face embeddings only |
| `langchain_community` loaders | Replaced with direct `Document` creation |

**To change things:**

| Goal | Change |
|------|--------|
| OpenAI embeddings instead | `from langchain_openai import OpenAIEmbeddings` + API key in `.env` |
| Skip visualization | Remove lines 89–end and sklearn/plotly imports |

**Learn more:** [LangChain integrations](https://python.langchain.com/docs/integrations/providers/)

---

## Lines 13–20: Constants

```python
MODEL = "gpt-4.1-nano"
db_name = "vector_db"
DOC_TYPE_COLORS = {
    "products": "blue",
    "employees": "green",
    "contracts": "red",
    "company": "orange",
}
```

| Name | Role |
|------|------|
| `MODEL` | Used only for **tiktoken** token counting (line 39) — not for embeddings |
| `db_name` | Folder where Chroma persists vectors between runs |
| `DOC_TYPE_COLORS` | Maps folder category → plot marker color |

**To change things:**

| Change | Effect |
|--------|--------|
| `db_name = "my_chroma"` | New on-disk database folder |
| Add `"legal": "purple"` | Color for a new knowledge folder |
| Different tokenizer model | Change `MODEL` to match a GPT variant you plan to use in chat |

---

## Line 22: `load_dotenv(override=True)`

**What:** Loads `.env` into environment variables.

**Why:** Not required for local embeddings, but keeps the project consistent with other week 5 scripts if you add OpenAI chat later.

---

## Lines 24–36: Character count

**What:** Globs all `knowledge-base/**/*.md`, concatenates text, prints character total (~75,470).

**Why:** Shows raw text scale before chunking — motivates why you cannot paste everything into one LLM prompt.

**To change things:** Skip this block if you only care about chunks and vectors.

---

## Lines 38–42: Token count

```python
encoding = tiktoken.encoding_for_model(MODEL)
tokens = encoding.encode(entire_knowledge_base)
token_count = len(tokens)
print(f"Total tokens for {MODEL}: {token_count:,}")
```

**What:** Counts tokens (~16,879) using OpenAI's tokenizer for `MODEL`.

**Why:** Relates knowledge base size to LLM context limits and API billing.

**Learn more:** [OpenAI tokenizer](https://platform.openai.com/tokenizer)

---

## Lines 44–59: Load Documents

**What:** For each top-level folder (`employees`, `products`, etc.), read every `.md` file into a `Document` with:

- `page_content` — file text
- `metadata["source"]` — file path (for citations)
- `metadata["doc_type"]` — folder name (for filters and plot colors)

**Why:** LangChain splitters and Chroma expect `Document` objects, not raw strings.

**To change things:**

| Goal | How |
|------|-----|
| Only employees | Glob `knowledge-base/employees/**/*.md` only |
| Extra metadata | Add `"filename": os.path.basename(file_path)` |

---

## Lines 61–68: Chunking

```python
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks = text_splitter.split_documents(documents)
```

**What:** Splits 22 documents into ~104 chunks. Each chunk keeps the same metadata.

**Parameters:**

| Param | Meaning |
|-------|---------|
| `chunk_size=1000` | ~1000 characters per chunk |
| `chunk_overlap=200` | 200 characters repeated between neighbors — reduces boundary cuts |

**To change things:**

| Change | Effect |
|--------|--------|
| Smaller chunks | More precise retrieval, more vectors to store |
| Larger overlap | Better recall across splits, more redundancy |
| `chunks[100]` guard | Script only prints index 100 if `len(chunks) > 100` |

**Learn more:** [LangChain text splitters](https://python.langchain.com/docs/how_to/recursive_text_splitter/)

---

## Lines 70–71: Embedding model

```python
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
```

**What:** Creates a local embedding function. First run downloads the model from Hugging Face (~80MB).

**Why `sentence-transformers/...` prefix:** Full Hub id — avoids ambiguity. Short name `all-MiniLM-L6-v2` also works once `sentence-transformers` is installed.

**Requires:** `sentence-transformers` package (`uv add sentence-transformers`).

**Output:** 384-dimensional vectors per chunk.

**To change things:**

| Model | Tradeoff |
|-------|----------|
| `all-MiniLM-L6-v2` | Fast, small, good default |
| `all-mpnet-base-v2` | Higher quality, slower |
| `OpenAIEmbeddings()` | Cloud API, costs money, no local GPU needed |

**Learn more:** [Sentence Transformers docs](https://www.sbert.net/) · [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard)

---

## Lines 73–78: Build Chroma vector store

```python
if os.path.exists(db_name):
    Chroma(persist_directory=db_name, embedding_function=embeddings).delete_collection()

vectorstore = Chroma.from_documents(
    documents=chunks, embedding=embeddings, persist_directory=db_name
)
```

**What:**

1. If `vector_db/` already exists, **delete** the old collection (fresh rebuild).
2. Embed every chunk and write to disk.

**Why delete first:** Avoids duplicate chunks if you re-run after changing the knowledge base.

**To change things:**

| Goal | Change |
|------|--------|
| Keep old DB | Remove the `delete_collection()` block |
| Incremental updates | Use `vectorstore.add_documents()` instead of full rebuild |

**Learn more:** [LangChain Chroma](https://python.langchain.com/docs/integrations/vectorstores/chroma/)

---

## Lines 80–87: Inspect vectors

**What:** Reads one sample embedding, prints total vector count and dimension count (e.g. 104 vectors × 384 dims).

**Why:** Sanity check that embedding + storage worked.

**Note:** `vectorstore._collection` is Chroma's internal API — fine for learning; in production prefer public methods like `similarity_search()`.

---

## Lines 89–95: Pull data for visualization

```python
result = collection.get(include=["embeddings", "documents", "metadatas"])
vectors = np.array(result["embeddings"])
chunk_texts = result["documents"]
doc_types = [metadata["doc_type"] for metadata in metadatas]
colors = [DOC_TYPE_COLORS.get(doc_type, "gray") for doc_type in doc_types]
```

**What:** Fetches all vectors and labels from Chroma. Colors points by `doc_type` (unknown types → gray).

**Why `.get(..., "gray")`:** Safer than `.index()` — won't crash if you add a new folder without updating colors.

---

## Lines 97–126: 2D t-SNE plot

**What:**

1. `TSNE(n_components=2)` squashes 384-D → 2-D.
2. `go.Scatter` plots each chunk as a dot; hover shows type + first 100 chars.
3. `fig.show()` opens interactive chart in browser.

**Fix vs earlier draft:** 2D layout uses `xaxis_title` / `yaxis_title` (not `scene=`, which is for 3D).

**To change things:**

| Param | Effect |
|-------|--------|
| `random_state=42` | Reproducible layout |
| `perplexity=30` (default) | Lower for small datasets, higher for large |
| `fig.write_html("vectors_2d.html")` | Save instead of interactive show |

**Learn more:** [scikit-learn TSNE](https://scikit-learn.org/stable/modules/generated/sklearn.manifold.TSNE.html)

---

## Lines 128–157: 3D t-SNE plot

**What:** Same as 2D but `n_components=3` and `go.Scatter3d`.

**Why:** See whether document types separate in another projection — exploratory only; t-SNE distances are not exact.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Fix `sentence_transformers` error | `uv add sentence-transformers` (already in `pyproject.toml`) |
| Use OpenAI embeddings | Swap `HuggingFaceEmbeddings` for `OpenAIEmbeddings` + `OPENAI_API_KEY` |
| Cheaper/faster local model | Keep `all-MiniLM-L6-v2` |
| Smaller chunks | `chunk_size=500` |
| Skip plots | Delete visualization section |
| Query the store | Add `vectorstore.similarity_search("Who is Alex Chen?")` |
| Run from project root | Prefix paths with `Path(__file__).parent` |

---

## Where to become an expert

| Topic | Resource |
|-------|----------|
| RAG pipeline | [LangChain RAG tutorial](https://python.langchain.com/docs/tutorials/rag/) |
| Embeddings | [Sentence Transformers](https://www.sbert.net/) |
| Chroma | [Chroma docs](https://docs.trychroma.com/) |
| Chunking | [Pinecone chunking strategies](https://www.pinecone.io/learn/chunking-strategies/) |
| Course repo | [ed-donner/llm_engineering](https://github.com/ed-donner/llm_engineering) |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **Document** | LangChain object: text + metadata |
| **Chunk** | Split piece of a document stored as its own vector |
| **Embedding** | Numeric vector capturing semantic meaning |
| **Chroma** | Local vector database persisted in `vector_db/` |
| **HuggingFaceEmbeddings** | LangChain wrapper around sentence-transformers |
| **t-SNE** | Nonlinear reduction for visualization only |
| **doc_type** | Category from folder name — used for color and future filters |
| **RAG** | Retrieve chunks by similarity, then generate an answer |
