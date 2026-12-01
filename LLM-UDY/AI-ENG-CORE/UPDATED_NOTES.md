# Model Frontiers

**Closed-source frontiers**
Proprietary LLMs from heavily funded labs. Training and serving at scale costs millions to billions, so vendors charge for API access to recoup ROI.

> **Key players:** OpenAI (GPT-4o), Anthropic (Claude), Google (Gemini), xAI (Grok).

**Open-weight frontiers**
Model weights are published publicly. You can download and run them locally (e.g. Ollama) or on your own infrastructure—no per-token API bill.

> **Key players:** Llama (Meta), Mixtral (Mistral AI), Qwen (Alibaba), Phi (Microsoft), Gemma (Google), DeepSeek.

# SLMs and Distillation

Not every open-weight model is small—Llama 3 ships up to 405B parameters. But many vendors also release **SLMs** (Small Language Models) for edge and low-latency use cases.

**Knowledge distillation** is a common way to build them:

1. A large, capable **teacher** model generates high-quality outputs on many prompts.
2. A smaller **student** model is trained to reproduce those outputs.

The student ends up much cheaper to run while retaining much of the teacher's behavior.

You will see "distilled" in model names too: `facebook/nllb-200-distilled-600M` (translation) and `DeepSeek-R1-Distill-Qwen-8B` (a smaller student trained to mimic a reasoning teacher). Same idea—smaller, faster, "good enough."

# Three Ways to Use Models

1. **Chat interfaces** — Consumer web apps: ChatGPT, Claude.ai, Google AI Studio.
2. **Cloud APIs** — Call a vendor-hosted model over HTTP (OpenAI, Anthropic, etc.). Frameworks like LangChain sit on top of these APIs to orchestrate prompts, tools, and memory.
3. **Local inference** — Run weights on your own hardware via Hugging Face `transformers`, llama.cpp, Ollama, etc.

**Hugging Face Hub** is the public library for the local path. Each model has an ID like `meta-llama/Meta-Llama-3.1-8B-Instruct`. You download tokenizer files (small) and optionally the full weights (gigabytes). Many models are **gated**: accept the license on the website *and* log in with an `HF_TOKEN` before download.

**Ollama** is a local server that runs open-weight models and exposes an **OpenAI-compatible** HTTP API on `http://localhost:11434/v1`. Same Python `chat.completions.create` code; different `base_url`. No cloud bill. Model names must match `ollama list` (e.g. `qwen3-coder:30b`).

# Secrets Stay Outside Source Code

API keys and Hub tokens live in a `.env` file, loaded at runtime with `python-dotenv`. Never paste them into `.py` files or git.

```
HF_TOKEN=hf_...
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=...
GOOGLE_API_KEY=...
```

Hugging Face tokens always start with `hf_`. A sanity check like `token.startswith("hf_")` catches pasting an OpenAI key by mistake. Login happens once at process start (`huggingface_hub.login`); other scripts just `import` that setup.

# Benefits of Python SDKs

**Raw HTTP request (no SDK):**

```python
import os
import requests

headers = {
    "x-api-key": os.environ.get("ANTHROPIC_API_KEY"),
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
}

payload = {
    "model": "claude-3-5-sonnet-20240620",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Tell me a fun fact"}],
}

response = requests.post(
    "https://api.anthropic.com/v1/messages",
    headers=headers,
    json=payload,
)

print(response.json()["content"][0]["text"])  # manually parse nested JSON
```

**Anthropic Python SDK:**

```python
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Tell me a fun fact"}],
)

print(response.content[0].text)  # typed, object-oriented access
```

## Same SDK, Different Hosts

The OpenAI Python client is often pointed at *other* vendors by changing `base_url`. Calling pattern stays identical—useful for comparing GPT vs Claude vs Gemini vs Ollama on the same porting or chat job.

```python
from openai import OpenAI

openai = OpenAI()  # default api.openai.com
anthropic = OpenAI(api_key=anthropic_key, base_url="https://api.anthropic.com/v1")
gemini = OpenAI(api_key=google_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
ollama = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
```

Wrong or missing `base_url` → 404 / auth errors from the wrong host. Ollama ignores the fake API key string; the URL is what matters.

LangChain wrappers (`ChatOpenAI`, etc.) are the same idea as `client.chat.completions.create(...)`, with typed `SystemMessage` / `HumanMessage` objects.

# Three Flavors of LLMs

| **Flavor** | **How it works** | **Purpose** |
| --- | --- | --- |
| **Base** | Predicts the next token from pretraining data alone. | Raw foundation model—behaves like autocomplete (prompt *"What is the capital of France?"* might continue with *"What is the capital of Germany?"*). |
| **Chat / Instruct** | Base model fine-tuned on instruction-following dialog. | The assistant you actually talk to—follows system prompts and answers questions instead of just continuing text. |
| **Reasoning** | Further trained to produce an internal chain-of-thought before the final answer. | Better at math, logic, and code. Spends extra compute "thinking" at inference time (e.g. OpenAI o-series). Often built on top of a chat model, not a separate architecture. |

Chat/Instruct models reuse the **same tokenizer vocabulary** as their base. They add **chat formatting**, not a new language.

Examples you will see: Llama 3.1 8B (base) vs Llama 3.1 8B Instruct; Google Gemma "IT" (instruction-tuned); DeepSeek R1 Distill (reasoning student).

# Tokenization

Computers do not read letters. A **tokenizer** splits text into **tokens** and maps each to an integer **token ID** from a **vocabulary** (often 50k–128k+ entries).

- **Encode** — text → token IDs. `tokenizer.encode("hello")` → `[15339, ...]`
- **Decode** — token IDs → text. Mostly reversible; spacing/special tokens can shift slightly.

`AutoTokenizer.from_pretrained("model-name")` loads the *correct* tokenizer for that model. Tokenizers are **small files** (megabytes). They are **not** the model weights.

## Characters vs words vs tokens

Beginners assume 1 word = 1 token. That is **wrong**.

| Measure | What it counts |
| --- | --- |
| Characters | Every letter, space, punctuation |
| Words | Rough split on spaces |
| Tokens | What the model actually sees |

`"tokenizers"` might be two tokens (`"token"` + `"izers"`). Emoji, URLs, code, and non-English text often use *more* tokens than you expect.

This is why APIs charge **per token**, why "128k context" means 128,000 tokens (not words), and why longer prompts cost more and run slower.

Rule of thumb (from English): **1 token ≈ ¾ of an English word** (or ~4 characters). `tiktoken` counts tokens the way OpenAI models do—useful for estimating prompt size even when you are not calling that model yet.

## Special tokens and padding

Markers like `<|begin_of_text|>` are **special tokens**—not English words. They tell the model where roles start/end.

**EOS** = end-of-sequence (stop generating). **Pad token** = filler so batched sequences are the same length. Llama often has no dedicated pad token; a common workaround is `tokenizer.pad_token = tokenizer.eos_token`.

## Code tokenizes differently from prose

Python `def`, `(`, `:`, and indentation are often **separate tokens**. Code models (Qwen Coder, etc.) are trained on GitHub-style text, so they handle that distribution better than general prose models. Whitespace in code still costs tokens.

# Chat Templates and Message Roles

You cannot just dump raw user text into a chat model. Instruct models were fine-tuned on a specific prompt shape. Wrong format → worse answers, or the model *continues* text instead of answering.

**Roles:**

| Role | Who it is |
| --- | --- |
| **system** | Hidden instructions / personality ("You are a helpful mentor."). Stage directions for the actor. |
| **user** | The human's question. |
| **assistant** | Prior AI replies (multi-turn history). |

**Chat template** turns `[{role, content}, ...]` into one string with the special markers that model expects.

```python
messages = [
    {"role": "system", "content": "You are a helpful mentor."},
    {"role": "user", "content": "What's the best way to keep learning about LLMs?"},
]
prompt = tokenizer.apply_chat_template(
    messages, tokenize=False, add_generation_prompt=True
)
```

- `tokenize=False` — return a readable string (inspect what the model "sees").
- `tokenize=True, return_tensors="pt"` — numeric tensor ready for `model.generate()`.
- `add_generation_prompt=True` — append the marker meaning **"assistant should speak next."** Omit when scoring a completed conversation.

When feeding a local model, move that tensor onto the **same device** as the weights: `.to("mps")` / `.to("cuda")` / `.to("cpu")`.

# Memory and the Context Window

LLMs are **stateless**. A model has no built-in memory of past conversations.

**How chatbots simulate memory**
The application (ChatGPT, your app, etc.) resends the **full conversation history** on every turn. The longer you chat, the larger each request grows.

**The context window**
The maximum number of tokens the model can process in one forward pass. Exceed it and the oldest messages get dropped or summarized. Prompt **plus** the generated answer must both fit.

Putting documents into a prompt at inference time is **in-context learning**, not training. The model reads them for that request only. RAG (later) is the systematic version of this: retrieve a few relevant chunks, paste them in, generate.

A RAG chatbot that **ignores** `history` is also stateless at the app layer. Follow-ups like "What team is *he* on?" fail because neither the retriever nor the LLM sees that *he* = Ben from the previous turn.

# Autoregressive Generation

The model reads the entire input at once but **writes output one token at a time**, each new token conditioned on everything before it.

**Causal / autoregressive** = can only look backward, not peek at future tokens. GPT, Llama, Qwen chat models are **causal LMs** (`AutoModelForCausalLM`). BERT-style models are a different class.

Example: history establishes your name is Alex; you ask *"What is my name?"*

```
1. Receive full context
   [System prompt] + [History: "I'm Alex"] + [User: "What is my name?"]

2. Predict token 1
   → "Your"

3. Append and predict token 2
   [Context + "Your"] → "name"

4. Append and predict token 3
   [Context + "Your name"] → "is"

5. Keep looping
   [Context + "Your name is"] → "Alex" → "." → <EOS>
```

`<EOS>` (end-of-sequence) signals the app to stop generating.

**`model.generate()`** is that loop. Practical knobs:

| Parameter | Effect |
| --- | --- |
| `max_new_tokens` | Stop after this many *new* tokens (not counting the prompt). |
| `do_sample=False` | **Greedy** — always pick the highest-probability next token. Same input → same output. |
| `do_sample=True` | Sample with randomness (needs temperature / top_p). |
| `top_p` | Nucleus sampling — only sample from the smallest set of tokens whose probabilities sum to `p`. |
| `TextStreamer` | Print tokens as they appear (ChatGPT-typing effect). `skip_prompt=True` hides the input. |

# Training vs Inference

| | **Training** | **Inference** |
| --- | --- | --- |
| **What happens** | Model weights are updated using data. | Fixed weights are used to generate outputs. |
| **When** | Offline, once (or periodically). | Every time a user sends a prompt. |
| **Cost profile** | Very expensive (GPUs, days/weeks). | Cheaper per call, but scales with usage. |
| **Your data** | Teaches the model new behavior permanently. | Passed as context in the prompt—does **not** change weights. |

Putting documents into a prompt at inference time is **in-context learning**, not training. The model reads them for that request only.

**Fine-tuning** (e.g. a sentiment-only BERT, a medical NER model) *is* extra training on one job. Often more accurate for that job than a generic default. Distinct from RAG: fine-tuning changes weights; RAG changes the prompt.

## Test-Time Compute (Inference Scaling)

Some models let you spend more compute **at inference time** to improve quality—e.g. OpenAI's `reasoning_effort` (`minimal` vs `low` vs `medium` vs `high`).

Observed behavior with GPT-5 variants on a trick question:

- `gpt-5-nano`, effort `minimal` → wrong
- `gpt-5-nano`, effort `low` → correct
- `gpt-5-mini`, effort `minimal` → correct

Takeaway: a larger model can match a smaller model's quality at lower effort, and increasing inference compute can close gaps that model size alone cannot.

For hard codegen (Python → C++), GPT models often get `reasoning_effort="high"`. Other vendors ignore that argument.

# Hardware: CPU, CUDA, MPS

Running models on a **GPU** is often 10–100× faster than **CPU**.

| Device | What it is |
| --- | --- |
| **`cuda`** | NVIDIA GPU (Windows/Linux). Check with `torch.cuda.is_available()`; `nvidia-smi` prints name/VRAM. |
| **`mps`** | Apple Silicon GPU (M1/M2/M3/M4) via Metal. `torch.backends.mps.is_available()`. |
| **`cpu`** | Always works; slow for big models, image gen, TTS. |

Hardcoding `device="mps"` is correct for Apple Silicon labs and **wrong** on NVIDIA (`"cuda"`) or CPU-only machines. Model weights and input tensors must sit on the **same device**.

**VRAM** (GPU memory) is usually the bottleneck for local LLMs. **RAM** is the CPU fallback. `device_map="auto"` lets Hugging Face / Accelerate spread layers across GPU and spill to CPU if needed.

# Quantization

Quantization **lowers the numeric precision** of model weights (e.g. 32-bit → 16-bit → 8-bit → 4-bit). The parameter **count stays the same**; each weight just occupies fewer bits.

**Trade-off:** less memory and faster inference, with a small accuracy drop that is often acceptable in practice.

Why it works surprisingly well: most weights don't need full precision to preserve model behavior—neural nets are tolerant of rounding noise. This is different from **pruning**, which actually removes parameters.

An 8B model at 16 bits can need **~16+ GB** of GPU memory. **4-bit** loading (via `bitsandbytes` + `BitsAndBytesConfig`) is how it fits on a laptop.

| Setting | Meaning |
| --- | --- |
| `load_in_4bit=True` | Biggest memory savings. |
| `bnb_4bit_use_double_quant=True` | Also compress the helper numbers used during quantization. |
| `bnb_4bit_quant_type="nf4"` | **NormalFloat4** — 4-bit format tuned to how NN weights are distributed. |
| `bnb_4bit_compute_dtype=torch.float16` | Weights stay 4-bit; the actual math uses 16-bit floats. |
| `load_in_8bit=True` | Better quality than 4-bit, more memory. |

Analogy: JPEG vs RAW photo.

**Mac warning:** `bitsandbytes` 4-bit is built mainly for **NVIDIA CUDA**. On Apple **MPS** it may fail. Fallbacks: smaller model (Phi, Qwen 4B), load without quantization, or CPU (very slow).

Image and speech pipelines often use **`torch.float16`** (half precision) on GPU for the same reason—less VRAM. **`.safetensors`** is the preferred weight file format (safer than older `.bin`).

# Temperature

Temperature in an LLM context refers to the control of how diverse the output is. A temperature of 0 means that the output should be predictable. Higher temperature for more variety in answers.

Example:

- `temperature = 0` means that the token with the highest probability will always be selected.
- `temperature = 1` usually means that a token with 10% probability should be picked 10% of the time.

Company FAQ / RAG bots typically use **`temperature=0`**: facts from context, not creative riffs. Summarization demos often set **`do_sample=False`** so the same paragraph always yields the same summary.

# Tool Calling

Tool calling (function calling) lets an LLM **request actions** in the outside world.

A plain LLM is a brain in a jar—it has static training knowledge but cannot check live weather, query your database, or book a flight on its own.

Tool calling gives it a menu of functions. The LLM outputs structured JSON describing which tool to call and with what arguments. **Your application** executes the tool, feeds the result back, and the LLM continues from there.

The model never runs code or hits the network directly.

The same pattern shows up when an LLM *writes* C++/Rust: the model emits source text; **your script** writes the file, runs `clang++` / `rustc`, and captures stdout. The model did not compile anything.

# Hugging Face Pipelines

You do **not** need to build a neural network from scratch to use AI. `pipeline("task-name")` downloads a pre-trained model, prepares input, and returns a structured result.

```python
from transformers import pipeline

sentiment = pipeline("sentiment-analysis", device="mps")
print(sentiment("I'm super excited to learn about LLMs!"))
# [{'label': 'POSITIVE', 'score': 0.9987}]
```

Pass `model="author/name"` to pick a specific checkpoint instead of the Hub default. Defaults are fine for demos; real apps choose by language, output style (e.g. 1–5 stars vs POSITIVE/NEGATIVE), and speed vs accuracy.

| Task | What it does | Typical output |
| --- | --- | --- |
| `"sentiment-analysis"` | Positive vs negative (classifier, not a chatbot) | `POSITIVE`, score 0.99 |
| `"ner"` | Named Entity Recognition — tag people, orgs, places, dates | `Hugging Face` → ORG |
| `"summarization"` | Shorten long text | 1–2 sentence summary |
| `"translation"` | Language A → language B | Translated string |
| `"automatic-speech-recognition"` | Speech → text (ASR) | Transcript (+ optional timestamps) |
| `"text-to-speech"` | Text → spoken audio | `.wav` waveform |
| Diffusers `AutoPipelineForText2Image` | Text → image (not an LLM) | `.png` pixels |

**NLLB** (No Language Left Behind) is Meta's many-language translation family. Language codes look like `eng_Latn`, `kor_Hang` (`language_Script`).

**Diffusion models** (Stable Diffusion XL Turbo, etc.) start from random noise and denoise into a picture guided by a prompt. `num_inference_steps` = how many denoising steps (Turbo is designed for very few). `guidance_scale` = how strictly to follow the prompt. Not a chat LLM.

**TTS** often needs a **speaker embedding**—a numeric fingerprint of *how* a voice sounds (pitch, tone), not the words. Same sentence, different embedding → different speaker.

These specialized models are usually much smaller than ChatGPT. The **same Hub pattern** applies: find a model, load it, pass input, get output.

# Multi-Modal vs Multi-Model

**Multi-modal** = one system handles **multiple data types** (modalities): text, images, audio, video. Example: send a photo + a question, get a text answer (GPT-4o, Gemini, Claude with vision).

**Multi-model** = using **different models** in one workflow—not the same thing. Example: Whisper transcribes audio → Claude summarizes the text. That's model orchestration, not what "multi-modal" means.

**Audio → text** (e.g. `aud2txt` / Whisper) is a single modality conversion. It becomes multi-modal when one system accepts text, audio, and images together in the same request.

# Speech Recognition (ASR)

**ASR (Automatic Speech Recognition)** listens to audio and writes down what was said—live captions.

**Whisper** is OpenAI's speech-to-text model. Open weights; runnable locally through Hugging Face (`openai/whisper-medium.en`). `.en` = English-only, smaller than the multilingual checkpoint. `small` / `base` = faster; `large-v3` = higher quality.

`return_timestamps=True` adds per-segment times (`result["chunks"]`) for subtitles; `result["text"]` is the full transcript.

Cloud alternative: OpenAI's audio API uploads bytes. Local Whisper vs cloud is a quality/cost/privacy tradeoff, not a different *kind* of task.

# Using LLMs to Port Code

An LLM can **translate** Python into C++ or Rust. It does not compile or run the result. Your app:

1. Sends Python + **machine context** (OS, CPU, compilers, package managers) in the prompt.
2. Instructs: **only emit source**, identical behavior, no prose.
3. **Strips markdown fences** (` ```cpp `) models add despite instructions.
4. Writes `main.cpp` / `main.rs`.
5. Runs `clang++` / `rustc`, then the binary, and compares stdout to Python.

**Why port:** tight numeric loops are slow in the Python interpreter. Compiled C++/Rust with `-O` / `-O3` is often dramatically faster. Fair compare = same algorithm, same iteration count, optimized compile flags.

**Ground the codegen in *your* machine.** A helper that reports OS, target triple (`aarch64-apple-darwin`), `brew` vs `apt`, whether `clang` exists, SIMD (NEON/AVX2), and Rust/cargo versions lets the model say `brew install llvm` instead of generic "install a compiler." Ask once, copy the working `compile_command` into the script.

**System prompt discipline:** without "respond only with C++," models wrap code in explanations that break the compiler.

OpenAI-compatible clients make it easy to swap GPT / Claude / Gemini / local Ollama coder models (`qwen3-coder`, `deepseek-coder`) on the same job.

Gradio is just a thin browser UI around that loop: edit Python, pick a model, Convert, Run Python vs Run native, compare timings.

`exec()` on a Python string is fine for *your* demo snippets. Never `exec` untrusted model output as Python.

# Vector Embeddings and Encoder LLMs

## Auto-Encoding vs Auto-Regressive LLMs

Auto-regressive LLMs predict a future token from the past, one token at a time. Auto-encoding LLMs produce output based on the full input. 

## Auto-Encoding LLMs

More technically, applications for auto-encoding LLMs can include Sentiment Analysis and classification. It is also used to calculate "Vector Embeddings", representing an input as a list of numbers (hence, a vector).

These vectors mathematically represent the 'meaning' of an input. Represent an 'understanding' of the inputs, where similar inputs are closer to each other. When you add or subtract vectors, it represents movement between the vectors. And so let's say the word 'king' was represented as a number at some point in the vector. And from that starting point 'king', by moving vectors to a number that represented man, subtract it, then move again where vector adds woman, it maps to an another point in the vector. And if you looked at the closest point at that vector space, the closest point would be the word 'queen'.

## The Big Idea Behind RAG

When a user prompts chat with a question, it gets sent to the encoding LLM to vectorize the string. We also have a vector in the database that has the information we have/know. For example, the database has the ticket information (how much a ticket costs to go to NH, etc.) but also the vectors associated with that information. This is called a vector datastore.

Then the vectors from the vector database is retrieved and compared with the vectorized data from the user prompted question. After finding the nearest/most relevant vectors, it gets translated back to string and given to the auto-regression LLM, which provides it the understanding of the question, not the actual answers or anything, then predicts the token to give back to the user.

# RAG (Retrieval-Augmented Generation)

A plain LLM does **not** know your private files. **RAG** = fetch relevant documents first, then generate an answer using them. Classic in-context learning, done on every question.

```
User question
    → retriever finds a few related chunks
    → system prompt = personality + those chunks
    → LLM writes an answer
```

The model only "knows" an employee bio because **this request pasted that bio into the prompt**. Next request, retrieval happens again from scratch. Weights never change.

**System message** (hidden from the UI) sets persona and rules: represent the company, use the given context, **if you don't know, say so**. That last line fights **hallucination**—inventing employees or policies.

## Keyword lookup vs semantic search

| | **Keyword (simple)** | **Vector / semantic** |
| --- | --- | --- |
| How | Exact word in the question matches a dict key (`chen` → `Alex Chen.md`) | Question and chunks become vectors; nearest neighbors win |
| Misses | "Who is the giant employee?" never says `gigantor` | Finds Ben Gigantor by meaning |
| Needs | A dict of files in memory | Embeddings + a vector store (Chroma, etc.) |

Keyword retrieval is easy to debug. Production RAG almost always uses embeddings.

## The RAG stack (index vs query)

| Piece | Job |
| --- | --- |
| **Knowledge base** | Your markdown / docs on disk |
| **Chunking** | Split long files so each vector is a usable slice |
| **Embedding model** | Text → list of numbers (similar meaning → similar numbers) |
| **Vector store** | Saves those vectors; finds nearest matches (Chroma on disk = `vector_db/`) |
| **Retriever** | Question in → top-k chunks out (default often **k=4**) |
| **LLM** | Reads chunks + question, writes the answer |

You **build the index once** (chunk → embed → save). The chat app only **opens** that folder and searches. Edit a markdown file → rebuild the index, then restart chat. Query-time code will not pick up new files by itself.

**The embedding model at query time must match the one used to build the DB.** Same ruler. `sentence-transformers/all-MiniLM-L6-v2` and short name `all-MiniLM-L6-v2` are the same Hub model. Mix MiniLM at index time with OpenAI embeddings at query time and search quality collapses.

Two different models, two jobs:

| Model | Job | Where | Cost |
| --- | --- | --- | --- |
| `all-MiniLM-L6-v2` | Search (384-D vectors) | Local | Free after download |
| `gpt-4.1-nano` (or similar) | Write the answer | Cloud API | Tokens |

# Embeddings, Chunking, and Vector Stores

You cannot paste an entire company wiki into one prompt. A knowledge base of tens of thousands of characters / ~17k tokens is already too big and too noisy. **Chunk**, then retrieve only what matters.

**RecursiveCharacterTextSplitter** (LangChain) splits on sensible boundaries.

| Param | Meaning |
| --- | --- |
| `chunk_size=1000` | ~1000 **characters** per chunk (not tokens) |
| `chunk_overlap=200` | Repeated characters between neighbors—reduces facts cut in half at a boundary |

Smaller chunks → more precise retrieval, more vectors. Larger overlap → better recall, more redundancy.

Each LangChain **`Document`** is `page_content` (text) + **metadata** (`source` path, `doc_type` from folder name). Metadata is for citations, filters (`employees` only), and coloring plots. The beginner retriever often uses **text only** and ignores metadata.

**Embedding:** `all-MiniLM-L6-v2` is a fast local default (384 dimensions, ~80MB download). `all-mpnet-base-v2` is higher quality and slower. `OpenAIEmbeddings` is a paid cloud alternative—must be used on **both** index and query.

**Chroma** persists vectors in a folder. Re-running an indexer usually **deletes and rebuilds** the collection so you do not duplicate chunks. `vectorstore.as_retriever()` is LangChain's wrapper; later you can swap the store without rewriting the chat function.

| Retriever knob | Effect |
| --- | --- |
| Larger `k` | More context, more tokens, more noise |
| Smaller `k` | Cheaper, might miss a relevant chunk |
| `search_type="mmr"` | Diversify so you do not get four near-duplicate chunks |

**t-SNE** squashes 384-D vectors to 2D/3D for a scatter plot. Exploratory only—distances are not exact. Useful to see whether `employees` vs `products` vs `contracts` separate in embedding space.

## Encoder/Embedding Models

The encoder model turns text into a vector embedding and then stores it in a vector database like Chroma. Popular encoders include OpenAI text embedding, Gemini embedding, Hugging Face all-MiniLM-L6-v2. Popular vector stores include Chroma, Qdrant, FAISS (in-memory), Pinecone, or even mainstream databases like Postgres.

# LangChain

LangChain provides a common framework for interfacing with many LLMs.

## Pros

- Simplifies the creation of apps using LLMs (AI assistants, RAG, summarization, etc.)
- Significant adoption in enterprise

## Cons

- As APIs for LLMs have matured, converged and simplified, the need for a unifying framework like LangChain has decreased. Like OpenAI endpoints standard used by many LLMs.

# Local LLM Loop (Putting It Together)

Replicating ChatGPT on your machine is four steps:

1. **Secrets & login** — `.env`, Hub token for gated models.
2. **Text → tokens** — tokenizer + chat template.
3. **Load weights efficiently** — quantization, `device_map="auto"`, confirm memory footprint.
4. **Tokens → new text** — `model.generate()` (or a cloud/Ollama `chat.completions.create`).

Company bots add a fifth step **before** the LLM: **retrieve** private chunks and paste them into the system prompt. That is RAG, not training.
