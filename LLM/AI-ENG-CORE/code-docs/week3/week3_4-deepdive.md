# week3_4-deepdive.py — Line-by-Line Guide

**Source file:** `code/week3/week3_4-deepdive.py`

This script takes the next step after **`week3_3-nn.py`**. There you learned how text becomes **token IDs**. Here you load the **full LLM** — the actual neural network with billions of learned parameters — onto your machine.

This file focuses on **memory efficiency**: big models normally need more RAM/VRAM than a laptop has. **Quantization** (storing weights in fewer bits) makes loading possible on consumer hardware.

**Important:** This script **stops after loading** the model and printing memory usage. It does **not** call **`model.generate()`** yet — so you will not see an AI reply printed. That is the natural next step (shown at the end of this guide).

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **LLM (Large Language Model)** | A huge neural network trained on text to predict what comes next — powers ChatGPT-style chat. |
| **Model weights** | The learned numbers inside the neural network — often billions of them. Downloaded as large files from Hugging Face. |
| **Parameters** | Another name for weights — "8B model" = ~8 billion parameters. |
| **Tokenizer** | Converts text ↔ token IDs (covered in `week3_3-nn.md`). |
| **Inference** | Running the loaded model on input to get output — as opposed to **training** (teaching it new things). |
| **Generate / generation** | The model produces text one token at a time — `model.generate(...)`. |
| **Causal / autoregressive** | The model predicts the **next** token using only **past** tokens — cannot "see the future." How GPT and Llama work. |
| **Instruct / chat model** | Fine-tuned to follow user instructions in a conversation format. |
| **VRAM** | GPU memory — often the bottleneck when loading big models locally. |
| **RAM** | Your computer's main memory — CPU fallback when GPU runs out of space. |
| **Quantization** | Compressing model weights to use fewer bits per number — smaller on disk and in memory, tiny quality tradeoff. |
| **4-bit / 8-bit** | How many bits store each weight. Full precision is often 16 or 32 bits. 4-bit = much smaller. |
| **bitsandbytes** | A library that enables 4-bit/8-bit loading in Hugging Face. |
| **PyTorch tensor** | A multi-dimensional array of numbers on CPU or GPU — what the model actually consumes. |
| **CUDA** | NVIDIA's way to use an NVIDIA GPU from Python. |
| **MPS** | Apple's way to use Apple Silicon GPU (M1/M2/M3/M4 Mac). |
| **`device_map="auto"`** | Hugging Face automatically spreads model layers across available GPU/CPU memory. |
| **Pad token / EOS token** | Special tokens — **EOS** = "end of sequence." Some models lack a **pad** token; we reuse EOS as a workaround. |
| **TextStreamer** | Prints tokens as they generate (imported here for future use — not used yet in this file). |

**What this script actually does (in order):**

1. Log in via `boilerplate`, clear the screen.
2. Define several model names you might experiment with.
3. Build a simple chat message (user question about Final Fantasy VII).
4. Configure **4-bit quantization** to shrink memory use.
5. Load the Llama Instruct tokenizer and format the message.
6. Load the full Llama model and print how much memory it uses.

---

## Line 1: `import boilerplate`

**What:** Runs shared setup — load `.env`, log in to Hugging Face.

**Why:** Models like **Meta Llama 3.1** are gated. Login must succeed before downloading multi-gigabyte weight files.

**To change things:** See `boilerplate.md` if you see "HF_TOKEN is not set."

---

## Line 2: `from boilerplate import clear`

**What:** Imports the pause-and-clear-screen helper.

**Why:** Called on line 7 before heavy output begins.

**To change things:** Comment out line 7's `clear()` to keep all output visible.

---

## Line 3: Transformers and PyTorch imports

```python
from transformers import AutoTokenizer, AutoModelForCausalLM, TextStreamer, BitsAndBytesConfig
```

**What:** Imports four tools from Hugging Face Transformers.

**Line by line:**

| Import | Plain English |
|--------|---------------|
| **`AutoTokenizer`** | Loads the correct tokenizer for a model name (same as `week3-nn.py`). |
| **`AutoModelForCausalLM`** | Loads a **causal language model** — one that predicts the next token from previous tokens. GPT, Llama, Qwen chat models are all causal LMs. **"Causal"** = can only look backward, not peek at future tokens. |
| **`TextStreamer`** | Helper to print tokens **as they are generated** — like watching ChatGPT type live. **Imported but not used yet** in this file; ready for when you add `model.generate()`. |
| **`BitsAndBytesConfig`** | Configuration object for **4-bit/8-bit** loading via the `bitsandbytes` library. |

**Why `AutoModelForCausalLM` and not something else?** Chat LLMs generate text **one token at a time**, each new token depending on all tokens before it. That is **autoregressive** generation. Other model types (BERT, image classifiers) use different classes.

**To change things:** Remove **`TextStreamer`** from the import until you add generation code — it is unused for now.

---

## Line 4: `import gc`

**What:** Imports Python's **garbage collector** module.

**Why:** When experimenting with multiple large models in one script, **`gc.collect()`** helps free RAM between loads. Not called in this short file yet — imported for when you loop over **`LLAMA`**, **`PHI`**, etc.

**To change things:** Safe to remove until you write multi-model experiments.

---

## Line 5: `import torch`

**What:** Imports **PyTorch** — the deep learning engine.

**Why:** Used on line 24 for **`torch.float16`** (half-precision math during quantized inference) and line 29 to move token tensors to your device (**`.to("mps")`**).

**To change things:** Required for local LLM work in this course.

---

## Line 7: `clear()`

**What:** Pause 5 seconds, wipe terminal.

**Why:** Clean start before model constants and heavy downloads print.

---

## Lines 9–13: Model name constants

```python
LLAMA = "meta-llama/Meta-Llama-3.1-8B-Instruct"
PHI = "microsoft/phi-4-mini-instruct"
GEMMA = "google/gemma-3-8b-it"
QWEN = "Qwen/Qwen3-4B-Instruct-2507"
DEEPSEEK = "deepseek-ai/DeepSeek-R1-Distill-Qwen-8B"
```

**What:** Short Python variables pointing to **Hugging Face model IDs** (strings the Hub uses to find models).

**Why variables instead of repeating strings?** Easier to swap experiments — change **`LLAMA`** to **`PHI`** in one place instead of hunting through the file.

**What each model is (complete beginner view):**

| Constant | Model | Plain English |
|----------|-------|---------------|
| **`LLAMA`** | Meta Llama 3.1 8B Instruct | Very popular open chat model. "8B" = 8 billion parameters. Strong general assistant. |
| **`PHI`** | Microsoft Phi-4 Mini Instruct | **Smaller** chat model — good when your laptop has limited memory. |
| **`GEMMA`** | Google Gemma 3 8B IT | Google's open **instruction-tuned** ("IT") chat model. |
| **`QWEN`** | Qwen3 4B Instruct | Alibaba's Qwen family — **4B** parameters, lighter than 8B models. |
| **`DEEPSEEK`** | DeepSeek R1 Distill Qwen 8B | A **distilled** model — a smaller "student" trained to mimic a larger "teacher" focused on **step-by-step reasoning**. |

**This script uses `LLAMA` on lines 27, 29, and 31.** The others are there for you to swap in.

**To change things:** Replace every **`LLAMA`** with **`PHI`** or **`QWEN`** to try a smaller model on weak hardware.

---

## Lines 15–17: Chat messages

```python
messages = [
    {"role": "user", "content": "Quote me a famouse quote from Final Fantasy VII game"}
]
```

**What:** A minimal **chat conversation** — one user message, no system prompt.

**Why:** Enough structure for **`apply_chat_template`** to build a valid prompt. The typo **"famouse"** is intentional or accidental — models still understand and respond.

**Roles recap (from `week3-nn.md`):**

| Role | Who it represents |
|------|-------------------|
| **`system`** | Hidden instructions (not used here) |
| **`user`** | The human's question |
| **`assistant`** | The AI's reply (add for multi-turn history) |

**To change things:**
- Add **`{"role": "system", "content": "You are a gaming expert."}`** for stricter behavior.
- Fix the typo, change the game, or ask a completely different question.
- Add previous assistant/user turns for back-and-forth chat.

---

## Lines 19–25: Quantization config

```python
# Quantization config allows us to load the model into memory and use less memory
quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)
```

**What is quantization? (plain English)**

A full **8 billion parameter** model stored at 16 bits per weight can need **~16+ GB** of GPU memory — more than many laptops have. **Quantization** stores each weight using **fewer bits** (here: **4 bits** instead of 16), shrinking memory use dramatically. Quality drops slightly; for learning and many apps, the tradeoff is worth it.

**The comment on line 19:** Says exactly that — this config exists so the model **fits in memory**.

**Each parameter:**

| Parameter | Plain English |
|-----------|---------------|
| **`load_in_4bit=True`** | Store weights in 4-bit form — biggest memory savings. |
| **`bnb_4bit_use_double_quant=True`** | Also compress the small helper numbers used during quantization — extra savings. |
| **`bnb_4bit_quant_type="nf4"`** | **NormalFloat4** — a 4-bit format tuned for how neural network weights are usually distributed. |
| **`bnb_4bit_compute_dtype=torch.float16`** | During actual math (forward pass), use **16-bit floats** for speed — weights stay 4-bit, computation uses float16. |

**Analogy:** Like saving a photo as JPEG instead of RAW — smaller file, slightly less perfect, usually fine.

**Mac warning:** **`bitsandbytes` 4-bit** is designed primarily for **NVIDIA CUDA**. On **Apple MPS**, it may fail or behave differently. If loading errors occur, try:
- A smaller model (**`PHI`**, **`QWEN`**).
- Loading without quantization (needs more memory).
- Using CPU (very slow).

**To change things:**
- **`load_in_8bit=True`** instead of 4-bit — better quality, more memory.
- Remove **`quantization_config`** entirely if you have a large NVIDIA GPU and want full precision.

---

## Lines 27–28: Tokenizer setup

```python
tokenizer = AutoTokenizer.from_pretrained(LLAMA)
tokenizer.pad_token = tokenizer.eos_token
```

**What:** Loads the tokenizer for Llama Instruct, then fixes a missing **pad token**.

**Line by line:**

| Line | What happens |
|------|--------------|
| **27** | Download/load tokenizer for **`LLAMA`** — same vocabulary as in `week3-nn.py`'s Instruct section. |
| **28** | **`pad_token = eos_token`** — Llama often has no dedicated **padding** token. Some batching and generation settings need a pad ID. **EOS** = "end of sequence" token. Using EOS as pad is a common workaround. |

**Why padding exists:** When processing multiple sequences batched together, shorter ones get padded to equal length. Single prompts like ours barely need it — but `generate()` often expects it to be defined.

**To change things:** When switching to **Qwen** or other models, check if **`pad_token`** is already set — you may skip line 28.

---

## Line 29: Tokenize for the model

```python
inputs = tokenizer.apply_chat_template(messages, return_tensors="pt").to("mps")
```

**What:** Formats the chat message into token IDs, wraps them in a PyTorch tensor, and moves them to your **Apple GPU (MPS)**.

**Breaking it down:**

| Piece | Plain English |
|-------|---------------|
| **`apply_chat_template(messages, ...)`** | Turn `{role, content}` list into the exact prompt string Llama expects (see `week3-nn.md`). |
| **`return_tensors="pt"`** | Return a **PyTorch tensor** (`"pt"`), not a Python string or list — required for **`model.generate()`**. |
| **`.to("mps")`** | Move tensor to **Apple Silicon GPU**. Model weights must sit on the **same device** as input tokens. |

**Difference from week3-nn line 37:** There we used **`tokenize=False`** to print a readable string. Here we need actual numeric tensors for the model.

**To change things:**
- **NVIDIA GPU:** **`.to("cuda")`** or **`.to("cuda:0")`**
- **CPU only:** **`.to("cpu")`** — slow but works everywhere
- Add **`add_generation_prompt=True`** explicitly if the template does not append the assistant header by default

---

## Lines 31–33: Load model and measure memory

```python
model = AutoModelForCausalLM.from_pretrained(LLAMA, quantization_config=quant_config, device_map="auto")
memory = model.get_memory_footprint() / 1e6
print(f"Memory footprint: {memory:,.1f} MB")
```

**What:** Downloads and loads the **full neural network**, then prints approximately how much memory it occupies.

**Line by line:**

| Line | What happens |
|------|--------------|
| **31** | **`AutoModelForCausalLM.from_pretrained(LLAMA, ...)`** — download/load billions of weights. This is the **slow, large** step (many GB on first run). |
| | **`quantization_config=quant_config`** — apply 4-bit compression from lines 20–25. |
| | **`device_map="auto"`** — let Hugging Face / Accelerate **automatically place** layers on GPU and spill to CPU RAM if needed. |
| **32** | **`get_memory_footprint()`** — ask the model how much memory it uses. **`/ 1e6`** converts bytes to megabytes (divide by 1,000,000). |
| **33** | Print formatted memory, e.g. **`Memory footprint: 5,432.1 MB`**. |

**Why stop here?** Before generating text, confirm the model **actually loaded** and fits your hardware. Memory footprint is the practical constraint for local LLMs.

**First run expectations:**
- Download can take a long time (depends on internet speed).
- Requires accepting Llama license on Hugging Face website.
- Needs several GB free disk space for cached weights.

**To change things:** See "What to add next" below for **`model.generate()`**.

---

## What to add next: actually generate text

This file stops after loading. To see the AI **answer** your Final Fantasy question, add something like:

```python
from transformers import TextStreamer

streamer = TextStreamer(tokenizer, skip_prompt=True)
outputs = model.generate(
    inputs,
    max_new_tokens=256,
    streamer=streamer,
)
```

**Plain English for each part:**

| Part | Meaning |
|------|---------|
| **`TextStreamer`** | Prints each token as it is produced — like watching ChatGPT type. |
| **`skip_prompt=True`** | Do not re-print your input question — only the new answer. |
| **`model.generate(inputs, ...)`** | Run **inference** — the model predicts tokens one at a time. |
| **`max_new_tokens=256`** | Stop after at most 256 **new** tokens in the answer (not counting your prompt). |

**Knobs you will tune later:**

| Parameter | Effect |
|-----------|--------|
| **`temperature`** | Higher = more random/creative; lower = more predictable. |
| **`do_sample=True/False`** | **`False`** = always pick the most likely next token (greedy). **`True`** = sample with randomness. |
| **`top_p`** | Nucleus sampling — limits randomness to likely tokens. |

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Try a smaller/faster model | Replace **`LLAMA`** with **`PHI`** or **`QWEN`** on lines 27, 29, 31 |
| Fix Mac loading errors | Try without **`quantization_config`**, use CPU, or pick **`PHI`** |
| Run on NVIDIA | **`.to("cuda")`**, ensure CUDA **`bitsandbytes`** installed |
| Reasoning-style answers | Switch to **`DEEPSEEK`** |
| Compare memory across models | Loop over constants, print **`memory`** each time; call **`gc.collect()`** and **`torch.mps.empty_cache()`** between runs |
| Multi-turn chat | Add assistant/user messages to **`messages`** list |
| See AI output | Add **`model.generate(...)`** block above |

---

## Quick reference: this file vs week3-nn

| | `week3-nn.py` | `week3_4-deepdive.py` |
|---|---------------|----------------------|
| **Loads tokenizer?** | Yes | Yes |
| **Loads full model weights?** | No | Yes |
| **Quantization?** | No | Yes (4-bit) |
| **Generates text?** | No | Not yet (you add it) |
| **Main lesson** | Text → token IDs | Fitting a big model in memory |

---

## How this connects to LLMs

You now have the full local LLM stack except the final **`generate()`** call:

1. **Secrets & login** — `boilerplate.py`
2. **Text → tokens** — `week3-nn.py`
3. **Load model efficiently** — this file
4. **Tokens → new text** — add `model.generate()` (next step)

Once generation works, you have replicated the core loop of ChatGPT running on your own machine: **format chat → tokenize → model predicts next tokens repeatedly → decode to text**.
