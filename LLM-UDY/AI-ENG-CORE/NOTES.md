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

# Three Ways to Use Models

1. **Chat interfaces** — Consumer web apps: ChatGPT, Claude.ai, Google AI Studio.
2. **Cloud APIs** — Call a vendor-hosted model over HTTP (OpenAI, Anthropic, etc.). Frameworks like LangChain sit on top of these APIs to orchestrate prompts, tools, and memory.
3. **Local inference** — Run weights on your own hardware via HuggingFace `transformers`, llama.cpp, Ollama, etc.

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

# Three Flavors of LLMs

| **Flavor** | **How it works** | **Purpose** |
| --- | --- | --- |
| **Base** | Predicts the next token from pretraining data alone. | Raw foundation model—behaves like autocomplete (prompt *"What is the capital of France?"* might continue with *"What is the capital of Germany?"*). |
| **Chat / Instruct** | Base model fine-tuned on instruction-following dialog. | The assistant you actually talk to—follows system prompts and answers questions instead of just continuing text. |
| **Reasoning** | Further trained to produce an internal chain-of-thought before the final answer. | Better at math, logic, and code. Spends extra compute "thinking" at inference time (e.g. OpenAI o-series). Often built on top of a chat model, not a separate architecture. |

# Memory and the Context Window

LLMs are **stateless**. A model has no built-in memory of past conversations.

**How chatbots simulate memory**
The application (ChatGPT, your app, etc.) resends the **full conversation history** on every turn. The longer you chat, the larger each request grows.

**The context window**
The maximum number of tokens the model can process in one forward pass. Exceed it and the oldest messages get dropped or summarized.

Rule of thumb: **1 token ≈ ¾ of an English word** (or ~4 characters).

## Autoregressive Generation

The model reads the entire input at once but **writes output one token at a time**, each new token conditioned on everything before it.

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

# Training vs Inference

| | **Training** | **Inference** |
| --- | --- | --- |
| **What happens** | Model weights are updated using data. | Fixed weights are used to generate outputs. |
| **When** | Offline, once (or periodically). | Every time a user sends a prompt. |
| **Cost profile** | Very expensive (GPUs, days/weeks). | Cheaper per call, but scales with usage. |
| **Your data** | Teaches the model new behavior permanently. | Passed as context in the prompt—does **not** change weights. |

Putting documents into a prompt at inference time is **in-context learning**, not training. The model reads them for that request only.

## Test-Time Compute (Inference Scaling)

Some models let you spend more compute **at inference time** to improve quality—e.g. OpenAI's `reasoning_effort` (`minimal` vs `low` vs `medium`).

Observed behavior with GPT-5 variants on a trick question:

- `gpt-5-nano`, effort `minimal` → wrong
- `gpt-5-nano`, effort `low` → correct
- `gpt-5-mini`, effort `minimal` → correct

Takeaway: a larger model can match a smaller model's quality at lower effort, and increasing inference compute can close gaps that model size alone cannot.

# Tool Calling

Tool calling (function calling) lets an LLM **request actions** in the outside world.

A plain LLM is a brain in a jar—it has static training knowledge but cannot check live weather, query your database, or book a flight on its own.

Tool calling gives it a menu of functions. The LLM outputs structured JSON describing which tool to call and with what arguments. **Your application** executes the tool, feeds the result back, and the LLM continues from there.

The model never runs code or hits the network directly.

# Quantization

Quantization **lowers the numeric precision** of model weights (e.g. 32-bit → 16-bit → 8-bit → 4-bit). The parameter **count stays the same**; each weight just occupies fewer bits.

**Trade-off:** less memory and faster inference, with a small accuracy drop that is often acceptable in practice.

Why it works surprisingly well: most weights don't need full precision to preserve model behavior—neural nets are tolerant of rounding noise. This is different from **pruning**, which actually removes parameters.

# Multi-Modal vs Multi-Model

**Multi-modal** = one system handles **multiple data types** (modalities): text, images, audio, video. Example: send a photo + a question, get a text answer (GPT-4o, Gemini, Claude with vision).

**Multi-model** = using **different models** in one workflow—not the same thing. Example: Whisper transcribes audio → Claude summarizes the text. That's model orchestration, not what "multi-modal" means.

**Audio → text** (e.g. `aud2txt`) is a single modality conversion. It becomes multi-modal when one system accepts text, audio, and images together in the same request.

# Temperature

Temperature in a LLM context refers to the control of how diverse the output is. A temperature of 0 means that the output should be predictable. Higher temperature for more variety in answers.

Example:

- `temperature = 0` means that the token with the highest probabiolity will always be selected.
- `temperature = 1` usually means that a token with 10% probability should be picked 10% of the time.

