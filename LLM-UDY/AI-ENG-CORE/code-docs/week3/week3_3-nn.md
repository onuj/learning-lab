# week3_3-nn.py — Line-by-Line Guide

**Source file:** `code/week3/week3_3-nn.py`

This script teaches **tokenization** — the step that happens **before** any LLM (Large Language Model) can read your text.

Computers and neural networks do not understand letters directly. They need **numbers**. A **tokenizer** is the tool that:
1. **Splits** your text into small pieces called **tokens** (sometimes a whole word, sometimes part of a word, sometimes punctuation).
2. **Maps** each token to a **token ID** — an integer from the model's vocabulary (like a dictionary: word → number).

ChatGPT, Llama, and every other text AI go through this step. If you understand tokenization, you understand **why APIs charge "per token"**, **why long prompts cost more**, and **why chat models need special formatting**.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **LLM (Large Language Model)** | An AI trained on huge amounts of text to predict what comes next — the technology behind ChatGPT-style chat. |
| **Neural network** | Software that learns patterns from data using layers of math. LLMs are very large neural networks. |
| **Tokenizer** | Converts human text → list of numbers (token IDs) the model can process. |
| **Token** | One chunk of text after splitting — not always one word. `"learning"` might be one token; `"tokenizers"` might be two (`"token"` + `"izers"`). |
| **Token ID** | An integer representing one token, e.g. `923`. The model's vocabulary might have 50,000–128,000+ entries. |
| **Vocabulary** | The full list of tokens a model knows. Each has a unique ID. |
| **Encode** | Text → token IDs. `tokenizer.encode("hello")` → `[15339, ...]`. |
| **Decode** | Token IDs → text. Reverses encode (mostly — spacing can shift slightly). |
| **Base / foundation model** | Trained to predict the next piece of text — **not** tuned for chat yet. Raw text in, continuation out. |
| **Instruct / chat model** | Fine-tuned to follow instructions and hold conversations (like ChatGPT). Uses the **same tokenizer** as its base model, but adds **chat formatting**. |
| **Chat template** | A recipe that turns `{role, content}` messages (system, user, assistant) into one string with special markers the chat model expects. |
| **System message** | Hidden instructions that shape behavior — e.g. "You are a helpful mentor." |
| **User message** | What the human asks. |
| **Assistant message** | What the AI replied (used in multi-turn history). |
| **Context window** | Maximum tokens the model can see at once — your prompt **plus** its answer must fit inside. |
| **Special tokens** | Markers like `<|begin_of_text|>` that tell the model where roles start/end — not normal English words. |
| **Hugging Face `AutoTokenizer`** | Automatically picks the correct tokenizer class for whatever model name you pass. |

**What this script actually does (in order):**

1. Log in via `boilerplate.py`.
2. Tokenize a plain English sentence with **Llama 3.1 base** — count characters vs words vs tokens.
3. **Decode** tokens back to text (round-trip check).
4. Print a short explanation of base vs chat models.
5. Show how an **Instruct (chat) model** formats messages with a chat template.
6. Tokenize **Python code** with a code-specialized model (Qwen Coder) — see how code splits differently from prose.

---

## Line 1: `import boilerplate`

**What:** Imports the shared starter script (`code/week3/boilerplate.py`).

**Why:** Importing it **automatically runs** Hugging Face login and loads your `HF_TOKEN` from `.env`. Models like **Meta Llama** are **gated** — you must be logged in before the first download.

**What happens behind the scenes:** Python executes `boilerplate.py` top to bottom: `load_dotenv()`, check token, `login()`.

**To change things:** Keep this line in every course script for consistency. See `boilerplate.md` if login fails.

---

## Line 2: `from boilerplate import clear`

**What:** Imports the **`clear()`** function — pause 5 seconds, then wipe the terminal.

**Why:** This script has several demo sections. Clearing between them makes each concept easier to read without scrolling through earlier output.

**To change things:** Comment out **`clear()`** calls on lines 17, 22, and 30 if you want all output visible at once.

---

## Line 3: `from transformers import AutoTokenizer`

**What:** Imports **`AutoTokenizer`** from Hugging Face **Transformers** — the main library for text AI.

**Why:** Different models use different tokenizers (different vocabularies, different splitting rules). **`AutoTokenizer.from_pretrained("model-name")`** automatically downloads and loads the **correct** tokenizer for that model. You do not need to memorize class names like `LlamaTokenizer`.

**To change things:** For learning, you could import a specific class — but `AutoTokenizer` is the standard in real projects.

---

## Line 5: Load the base Llama tokenizer

```python
tokenizer = AutoTokenizer.from_pretrained("meta-llama/Meta-Llama-3.1-8B", trust_remote_code=True)
```

**What:** Downloads (or loads from cache) the **tokenizer** that belongs to Meta's **Llama 3.1 8B base** model.

**Why "base"?** This is the **foundation** model — not the chat version. We start here because tokenizers are defined at the base level. Chat models reuse the same tokenizer vocabulary.

**Important:** This line downloads the **tokenizer only** — small files (megabytes), not the full 8-billion-parameter model (gigabytes). Tokenizers are separate from model weights.

| Part | Plain English |
|------|---------------|
| **`"meta-llama/Meta-Llama-3.1-8B"`** | Hugging Face model ID: author `meta-llama`, model name `Meta-Llama-3.1-8B`. |
| **`trust_remote_code=True`** | Some models include custom Python on the Hub. This flag allows running it. **Only use for models you trust** (Meta, Qwen, etc. — not random unknown uploads). |

**First run:** May take a minute to download. Later runs use the local cache.

**To change things:**
- Swap for any other model, e.g. `"Qwen/Qwen2.5-7B"`.
- Use a smaller model if downloads are slow — you only need the tokenizer for this script.

---

## Line 6: `text = "I'm working on learning about tokenizers."`

**What:** A sample **English sentence** stored in a Python string variable.

**Why:** A concrete example to compare three different "size" measurements: characters, words, and tokens.

**To change things:** Replace with your own text and re-run. Try:
- Korean or mixed-language text — token counts often differ from English.
- Emoji — often multiple tokens each.
- A very long paragraph — watch token count grow.
- Code, URLs, or numbers — see unexpected splits.

---

## Line 7: `tokens = tokenizer.encode(text) # produces token IDs`

**What:** Converts the string into a **list of integers** — token IDs.

**Example output (numbers will vary):** `[1, 40, 923, 8421, 389, 6975, 922, 279, 649, 934, 3152, 13]`

**Why:** Neural networks do math on **numbers**, not Unicode characters. **`encode()`** is the **text → numbers** step every LLM performs before inference.

**What the comment means:** `# produces token IDs` — each integer is an index into the model's vocabulary.

**To change things:**
- **`tokenizer.encode(text, add_special_tokens=False)`** — skip model-specific start/end markers if you want "raw" tokens only.
- **`return_tensors="pt"`** — return a PyTorch tensor instead of a Python list (needed when feeding a real model — see `week3_4-deepdive.py`).

---

## Lines 9–11: Count characters, words, and tokens

```python
character_count = len(text)
word_count = len(text.split(' '))
token_count = len(tokens)
```

**What:** Three different ways to measure how "big" the same text is.

**Line by line:**

| Line | What it counts | Example for our sentence |
|------|----------------|--------------------------|
| **9** | **`len(text)`** — every character including spaces and punctuation. | ~45 characters |
| **10** | **`text.split(' ')`** — split on spaces, count pieces. Rough **word** count. | ~8 words |
| **11** | **`len(tokens)`** — how many **tokens** the model sees. | Often ~12–15 tokens |

**Why this matters (beginner-critical):**

Beginners assume **1 word = 1 token**. That is **wrong** and causes surprises:

- **API billing** — OpenAI, Anthropic, etc. charge per **token**, not per word.
- **Context limits** — "128k context" means 128,000 **tokens**, not words.
- **Speed and cost** — more tokens = more computation.

**To change things:** Add **`byte_count = len(text.encode("utf-8"))`** to see raw UTF-8 bytes — useful for non-English text where characters and bytes differ.

---

## Lines 13–15: Print the counts

```python
print(f"Character count: {character_count}")
print(f"Word count: {word_count}")
print(f"Token count: {token_count}\n\n")
```

**What:** Prints all three counts side by side so you can **see the gap** between words and tokens.

**Why:** The visual comparison is the whole lesson of this section. When token count > word count, the model is doing more work than you might expect.

**The `\n\n`:** Two newline characters — extra blank line before the next section for readability.

**To change things:** Log results to a CSV file if you want to experiment with many sample strings and compare.

---

## Line 17: `clear()`

**What:** Pause 5 seconds, wipe terminal.

**Why:** Separates the **encoding** demo (text → numbers) from the **decoding** demo (numbers → text) so each is easy to focus on.

**To change things:** Comment out if you want continuous output.

---

## Lines 19–20: Decode tokens back to text

```python
decoded_text = tokenizer.decode(tokens)
print(f"Decoded text: {decoded_text}") # watch what the tokens are converted to
```

**What:** Converts the token ID list **back** into a human-readable string.

**Why:** Proves **`encode`** and **`decode`** are mostly reversible — a sanity check that you understand the round trip:

```
"I'm working on..."  →  encode  →  [1, 40, 923, ...]  →  decode  →  "I'm working on..."
```

**When decoded text differs slightly from original:** Normal. Special tokens, spacing normalization, or leading/trailing markers may change. Inspect the diff — it teaches you what the tokenizer adds or strips.

**The comment:** `# watch what the tokens are converted to` — pay attention if spacing or apostrophes shift.

**To change things:** Decode **one token at a time** in a loop (like the Qwen section on lines 47–48) to see each piece individually.

---

## Line 22: `clear()`

**What:** Pause and clear before the printed explanation block.

**Why:** Same demo pacing pattern.

---

## Lines 24–28: Printed explanation (not code — educational text)

```python
print("""
These are examples of how the tokenizer works. 
Tokenizers are part of the base models, not the LLMs themselves.
The next tier up, (chat/instruct models) are the ones that use the tokenizers.
""")
```

**What:** A multi-line string printed to the terminal — **notes for you**, not instructions to the AI.

**Plain English translation:**

| Sentence | Meaning |
|----------|---------|
| "Tokenizers are part of the base models" | The vocabulary and splitting rules are created when the **foundation** model is built. |
| "not the LLMs themselves" | The chat layer does not invent a new language — it reuses the same token IDs. |
| "chat/instruct models... use the tokenizers" | ChatGPT-style models add **formatting** (roles, special markers) on top of the same tokenizer. |

**Common beginner mistake:** Thinking ChatGPT uses a completely different "language" from the base model. It does not — same token IDs, plus a **chat template**.

**To change things:** Replace with your own notes as you learn.

---

## Line 30: `clear()`

**What:** Pause and clear before the chat-template demo.

**Why:** Next section is a different concept — how **Instruct models** format conversations.

---

## Line 32: Load the Instruct (chat) Llama tokenizer

```python
tokenizer = AutoTokenizer.from_pretrained("meta-llama/Meta-Llama-3.1-8B-Instruct", trust_remote_code=True)
```

**What:** Loads the tokenizer for **Llama 3.1 8B Instruct** — the **chat-tuned** version of the same model family.

**Base vs Instruct (plain English):**

| | Base (`Meta-Llama-3.1-8B`) | Instruct (`Meta-Llama-3.1-8B-Instruct`) |
|---|---------------------------|----------------------------------------|
| **Trained for** | Predict next text in a document | Follow instructions, answer questions, chat |
| **How you talk to it** | Raw text continuation | Structured messages with roles |
| **Tokenizer vocabulary** | Same token IDs | **Same token IDs** |
| **Extra feature** | No chat template | Has **`apply_chat_template`** |

**Why reload the tokenizer?** The Instruct variant exposes chat-template support. The vocabulary is identical to base; the **behavior** of helper methods differs.

**To change things:** You could keep the base tokenizer for vocab experiments — but chat formatting requires the Instruct tokenizer (or any model that ships a chat template).

---

## Lines 33–36: Build a chat `messages` list

```python
messages = [
    {"role": "system", "content": "You are a helpful mentor."},
    {"role": "user", "content": "What's the best way to keep learning about LLMs?"},
]
```

**What:** A **structured conversation** — the same shape ChatGPT uses internally before tokenization.

**Line by line:**

| Line | What it is |
|------|------------|
| **34** | **System message** — invisible "personality/instructions" for the AI. Here: act as a helpful mentor. Not the user's question. |
| **35** | **User message** — the actual question a human asks. |

**Why two roles?** LLMs do not magically know they should be a mentor. The **system** message sets behavior. Without it, the model uses its default tone.

**Analogy:** System = stage directions for an actor. User = the audience's question.

**To change things:**
- Add **`{"role": "assistant", "content": "..."}`** for multi-turn history (previous AI replies).
- Change the system prompt: "Be extremely concise", "Explain like I'm 10", etc.
- Add more user turns for back-and-forth conversations.

---

## Line 37: Apply the chat template

```python
tokens = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
print(tokens)
```

**What:** Converts the `messages` list into the **exact string format** Llama Instruct was trained on — with special markers, role headers, etc.

**Why you cannot just pass raw user text to a chat model:** The model was fine-tuned on a specific prompt shape. Wrong format = worse answers, confused behavior, or the model continuing text instead of answering.

**Parameter breakdown:**

| Parameter | Value | Plain English |
|-----------|-------|---------------|
| **`messages`** | our list | The conversation to format. |
| **`tokenize=False`** | | Return a **readable string**, not token IDs yet. Easier to inspect what the model actually "sees." |
| **`add_generation_prompt=True`** | | Append the marker that means **"assistant should speak next."** Without this, the model might not know it should generate a reply. |

**Example output shape (simplified):** A long string with tokens like `<|begin_of_text|>`, role tags, your system and user text, and an assistant header waiting for a response.

**To change things:**
- Set **`tokenize=True, return_tensors="pt"`** when feeding a real model (see `week3_4-deepdive.py`).
- Set **`add_generation_prompt=False`** when evaluating a completed conversation (assistant already replied).

---

## Lines 40–48: Tokenize Python code with Qwen Coder

```python
# This is what is looks like when a model tokenizes code
qwen_tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-32B", trust_remote_code=True)
code = """
def hello_world(person):
    print("Hello", person)
"""
tokens = qwen_tokenizer.encode(code)
for token in tokens:
    print(f"{token}: {qwen_tokenizer.decode([token])}")
```

**What:** Uses a **code-focused** model's tokenizer on a small Python snippet, printing **each token ID and its text piece** one line at a time.

**Why code is different from prose:**

| Text type | How it often tokenizes |
|-----------|------------------------|
| Normal English | Words and common phrases |
| Python code | **`def`**, **`(`**, **`:`**, indentation spaces — often **separate tokens** |
| Symbols | **`print`**, **`"Hello"`**, commas — unpredictable splits unless you've seen code tokenizers |

**Code models** (like Qwen Coder) are trained on GitHub-style text, so they handle code token distributions better than general prose models.

**Line by line:**

| Line | What happens |
|------|--------------|
| **41** | Load Qwen 2.5 **Coder** tokenizer — specialized for programming languages. |
| **42–45** | A tiny Python function as a multi-line string. |
| **46** | **`encode(code)`** — convert code to token IDs. |
| **47–48** | Loop: for each ID, print **`12345: def`** style — see exactly how each character group became a token. |

**Example line you might see:** `7923: def` or `320: (` — proves symbols split independently.

**To change things:**
- Paste your own `.py` file contents into **`code`**.
- Run the **same code** through the Llama tokenizer (line 5) and compare — splits and counts will differ.
- Try minified code vs formatted code — whitespace affects token count.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Try a different LLM family | Change the `"meta-llama/..."` string in `from_pretrained(...)` |
| Measure cost of a long document | Replace `text` with `open("file.txt").read()`, print `token_count` |
| Prepare input for generation | Use `apply_chat_template(..., tokenize=True, return_tensors="pt")` |
| Compare languages | Tokenize Korean, English, and mixed text side by side |
| Debug weird model output | Print the templated string (line 37) before sending to the model |
| Skip screen clears | Comment out all `clear()` calls |

---

## Quick reference: encode vs decode vs chat template

| Function | Direction | When to use |
|----------|-----------|-------------|
| **`tokenizer.encode(text)`** | Text → token IDs | Plain text, code, any raw string |
| **`tokenizer.decode(ids)`** | Token IDs → text | Inspect what the model "saw" |
| **`tokenizer.apply_chat_template(messages, ...)`** | Messages → formatted prompt | Before sending to a **chat/instruct** model |

---

## How this connects to LLMs

This script never runs the full Llama brain — only the **tokenizer** (the "mouth and ears" that convert text ↔ numbers).

The next step in your learning path:
- **`week3-huggingface.py`** — use pre-built pipelines for many AI tasks.
- **`week3_4-deepdive.py`** — load the **full model weights** and run a real LLM locally.

If tokenization is clear, those files will make much more sense — every pipeline and every `model.generate()` call starts with token IDs.
