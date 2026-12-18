# week3_2-huggingface.py — Line-by-Line Guide

**Source file:** `code/week3/week3_2-huggingface.py`

This script is a **hands-on tour** of [Hugging Face](https://huggingface.co) — a website and Python library where people share ready-made AI models you can download and use.

You do **not** need to build a neural network from scratch here. Instead, you call **`pipeline()`** — a one-line shortcut that loads a pre-trained model, runs it on your input, and returns a result.

---

## Before you read the code: words you will see

If you are brand new to AI, these terms show up constantly. Read this once, then refer back as needed.

| Term | Plain English |
|------|---------------|
| **AI (Artificial Intelligence)** | Software that learns patterns from data instead of following only hard-coded rules. |
| **Model** | A saved "brain" — a large file (or set of files) that was trained on lots of examples. You give it input; it produces output. |
| **Pre-trained model** | A model someone else already trained. You download it and use it immediately. |
| **LLM (Large Language Model)** | A model trained mainly on text. ChatGPT is an LLM. This script uses LLMs and also other kinds of models (image, speech). |
| **NLP (Natural Language Processing)** | AI that works with human language — reading, classifying, translating, or generating text. |
| **Hugging Face Hub** | A public library of models. Each model has a name like `facebook/nllb-200-distilled-600M`. |
| **Pipeline** | A Hugging Face helper: you say the *task* (e.g. "figure out if this sentence is happy or sad"), and it handles loading the model, preparing your text, and formatting the answer. |
| **Token** | A small chunk of text the model reads — often a word or part of a word. Models think in tokens, not whole sentences. |
| **GPU** | A graphics chip that is also very fast at the math AI needs. Without a GPU, large models run slowly on CPU. |
| **CUDA** | NVIDIA's system for using an NVIDIA GPU from Python (common on Windows/Linux). |
| **MPS** | Apple's system for using an Apple Silicon GPU (M1/M2/M3/M4 Mac). |
| **Sentiment analysis** | Reading a sentence and judging whether it sounds **positive** (happy, excited) or **negative** (angry, sad). Like a star rating for feelings in text. |
| **NER (Named Entity Recognition)** | Scanning text and **highlighting important names** — people, companies, places, dates. Example: in "I'm learning with Hugging Face", it might tag "Hugging Face" as an organization. |
| **Summarization** | Taking a long paragraph and **shortening it** while keeping the main idea. |
| **Translation** | Converting text from one human language to another (here: English → Korean). |
| **Text-to-image** | You type a description; the AI **draws a picture** that matches it. |
| **Text-to-speech (TTS)** | You type words; the AI **speaks them out loud** and saves an audio file. |
| **Fine-tuned model** | A general model that was **re-trained on one specific job** (e.g. only sentiment, only medical NER). Often more accurate for that job than a generic default. |

**What this script actually does (in order):**

1. Log in to Hugging Face via `boilerplate.py` (loads `.env` from project root).
2. Check what hardware you have (GPU or CPU).
3. Run **sentiment analysis** — is the sentence positive or negative?
4. Run sentiment again with a **different, multilingual model**.
5. Run **NER** — find named things in a sentence.
6. Run **summarization** — shrink a long paragraph.
7. Run **translation** — English → Korean.
8. Run **text-to-image** — generate a PNG from a text prompt.
9. Run **text-to-speech** — generate a WAV file from text.

---

## Line 1: `import boilerplate`

**What:** Imports the shared starter script (`code/week3/boilerplate.py`).

**Why:** Importing it **automatically runs** Hugging Face login and loads your `HF_TOKEN` from `AI-ENG-CORE/.env`. You do not duplicate login code in every lesson file.

**To change things:** See `boilerplate.md` if login fails.

---

## Line 2: `from boilerplate import clear`

**What:** Imports the pause-and-clear-screen helper.

**Why:** Used between demo sections instead of repeating `time.sleep(5)` and `os.system("clear")` everywhere.

**To change things:** Change the sleep duration inside `boilerplate.clear()` if demos feel too slow.

---

## Line 3: `import platform`

**What:** Brings in Python's `platform` module.

**Why:** On a Mac, we print detailed OS info (macOS version, etc.) when detecting an Apple GPU, so you know exactly what machine is running the script.

**To change things:** Only matters if you care about the diagnostic printout in the GPU block.

---

## Line 4: `import subprocess`

**What:** Lets Python run **shell commands** — the same commands you might type in Terminal.

**Why:** We run `nvidia-smi` (NVIDIA GPU info) and `sysctl` (Mac chip name) to print hardware details. Python cannot see GPU specs by itself; these commands ask the OS.

**To change things:** If you remove GPU detection, you can remove this import.

---

## Line 6: `import torch`

**What:** Imports **PyTorch** — the main Python library for deep learning (the math engine behind most AI models).

**Why:**
- Checks if a GPU is available: `torch.cuda.is_available()` (NVIDIA) or `torch.backends.mps.is_available()` (Apple).
- Converts data to tensors (multi-dimensional number arrays the model expects).
- Moves models to the right device (`"cuda"`, `"mps"`, or `"cpu"`).

**To change things:** You need `torch` for almost everything in this file. Do not remove it.

---

## Line 7: `import soundfile as sf`

**What:** Imports the **SoundFile** library, aliased as `sf`.

**Why:** The text-to-speech pipeline at the end returns raw audio numbers (a waveform). `sf.write()` saves those numbers as a `.wav` file you can play in any music player.

**To change things:** You could use another audio library, but `soundfile` is simple and common for WAV files.

---

## Line 9: `from transformers import pipeline`

**What:** Imports **`pipeline`** from Hugging Face **Transformers** — their main library for text AI tasks.

**Why:** This is the star of the script. One function call like `pipeline("sentiment-analysis")` downloads a model, loads it, and gives you a callable object. You pass text in; you get structured results out. No manual neural-network code.

**To change things:** Browse other task names at [huggingface.co/tasks](https://huggingface.co/tasks) — e.g. `"question-answering"`, `"text-classification"`.

---

## Line 10: `from diffusers import DiffusionPipeline, AutoPipelineForText2Image`

**What:** Imports image-generation tools from Hugging Face **Diffusers** (a separate library from Transformers).

**Why:**
- **`AutoPipelineForText2Image`** — loads a model that turns **text → image** (Stable Diffusion family).
- **`DiffusionPipeline`** — general diffusion pipeline class (imported here but the script uses `AutoPipelineForText2Image` specifically).

**Diffusion model (plain English):** Starts with random static/noise and slowly "sculpts" it into a picture, guided by your text description. Not a chat LLM — a different kind of AI.

**To change things:** Only needed for the image section. Comment out this import if you skip image generation.

---

## Line 11: `from datasets import load_dataset`

**What:** Imports **`load_dataset`** from Hugging Face **Datasets**.

**Why:** Used once at the end for text-to-speech. We download a small dataset of **speaker embeddings** — numerical fingerprints that describe *how a voice sounds* (pitch, tone, etc.), not what words are said.

**To change things:** Only needed for the TTS section. Safe to remove if you skip speech generation.

---

## Lines 13–29: GPU detection

```python
# Check GPU availability and type (CUDA or MPS)
if torch.cuda.is_available():
    result = subprocess.run(["nvidia-smi"], capture_output=True, text=True)
    gpu_info = result.stdout + result.stderr
    if gpu_info.find("failed") >= 0 or result.returncode != 0:
        print("Not connected to a GPU")
    else:
        print(gpu_info)
elif torch.backends.mps.is_available():
    chip = subprocess.run(
        ["sysctl", "-n", "machdep.cpu.brand_string"],
        capture_output=True,
        text=True,
    ).stdout.strip()
    gpu_info = f"Connected to Apple GPU (Metal / MPS)\nChip: {chip}\nPlatform: {platform.platform()}"
    print(gpu_info)
else:
    print("Not connected to a GPU")
```

**What:** Prints what kind of **accelerator** (fast math hardware) you have.

**Why AI cares:** Running models on a **GPU** is often 10–100× faster than on **CPU** (your main processor). This block helps you confirm what you have before the demos start.

**Line by line:**

| Lines | What happens |
|-------|--------------|
| **17** | `torch.cuda.is_available()` — asks PyTorch: "Is an NVIDIA GPU usable?" True on many Windows/Linux machines with an NVIDIA card. |
| **18** | Runs `nvidia-smi` — NVIDIA's command that prints GPU name, memory, driver version. |
| **19** | Combines normal output (`stdout`) and error output (`stderr`) into one string. |
| **20–21** | If the command failed or output contains `"failed"`, print that no GPU was found. |
| **22–23** | Otherwise print the full `nvidia-smi` report. |
| **24** | `elif torch.backends.mps.is_available()` — if no NVIDIA GPU, ask: "Is Apple Metal (MPS) available?" True on Apple Silicon Macs. |
| **25–29** | Run `sysctl` to read the Mac chip name (e.g. "Apple M2 Pro"). |
| **30** | Build a friendly message: connected to Apple GPU, chip name, macOS version. |
| **31** | Print that message. |
| **32–33** | If neither CUDA nor MPS works, you only have CPU — still works, but slower for big models. |

**Important:** The script hardcodes `device="mps"` in every pipeline below. That is correct for Apple Silicon Macs. If you have NVIDIA, change every `device="mps"` to `device="cuda"`. If CPU-only, use `device="cpu"`.

**To change things:** See the table at the end of this doc for a hardware cheat sheet.

---

## Line 30: `clear()`

**What:** Wait 5 seconds, then wipe the terminal so the next section starts on a clean screen.

**Why:** Demo pacing — you had time to read GPU info; now the script moves on to the first AI task. Same helper used between every section.

**To change things:** Delete `clear()` calls (and the duplicate calls later) if you want all output to stay visible in one scroll. Or shorten the pause in `boilerplate.clear()`.

---

## Lines 32–35: Sentiment analysis (default model)

```python
# Check sentiment analysis
sentiment_analyzer = pipeline("sentiment-analysis", device="mps")
results = sentiment_analyzer("I'm super excited to learn about LLMs!")
print(results)
```

**What is sentiment analysis?**  
Imagine reading a product review: *"This broke on day one, waste of money."* vs *"Best purchase ever!"* Sentiment analysis is AI that **classifies how the text feels** — usually **POSITIVE** or **NEGATIVE**, plus a **confidence score** (how sure the model is).

This is **not** ChatGPT having a conversation. It is a **classifier**: one sentence in, one label out.

| Line | What happens |
|------|--------------|
| **47** | `pipeline("sentiment-analysis", ...)` — Hugging Face picks a **default pre-trained model** for this job, loads it onto your device (`"mps"` = Apple GPU), and returns a callable object stored in `sentiment_analyzer`. First run may **download** model files (can take a minute). |
| **48** | Pass one English sentence. The model tokenizes it, runs it through the neural network, and returns a Python list of dictionaries. |
| **49** | Print the result. Typical output: `[{'label': 'POSITIVE', 'score': 0.9987}]` — label = prediction, score = confidence from 0 to 1. |

**To change things:**
- Pass a **list** of strings to analyze many sentences at once: `sentiment_analyzer(["I hate this.", "I love this."])`.
- Try negative sentences and watch the label flip to `NEGATIVE`.
- Change `device="mps"` to match your hardware (see GPU section above).

---

## Lines 51–52: Pause and clear (again)

Same as lines 43–44 — 5 second pause, clear screen before the next demo.

---

## Lines 54–57: Sentiment with a specific model

```python
# Check sentiment analysis with optimized model
sentiment_analyzer_optimized = pipeline("sentiment-analysis", device="mps", model="nlptown/bert-base-multilingual-uncased-sentiment")
result = sentiment_analyzer_optimized("I'm super excited to learn about LLMs!")
print(result)
```

**What:** Same **task** (sentiment), but you **choose the model** instead of accepting Hugging Face's default.

**Why pick a model?** Defaults are fine for demos. Real apps choose models by:
- **Language** — this one understands many languages (`multilingual`).
- **Output style** — this model was trained on **1–5 star reviews**, so labels may look like `5 stars` instead of just `POSITIVE`.
- **Speed vs accuracy** — smaller models run faster; larger ones may be more accurate.

| Line | What happens |
|------|--------------|
| **55** | `model="nlptown/bert-base-multilingual-uncased-sentiment"` — download and use this specific model from the Hub. `BERT` is a famous architecture for understanding text; you do not need to know its internals to use it. |
| **56** | Same test sentence as before — compare output to line 48. |
| **57** | Print — you may see a star rating label instead of POSITIVE/NEGATIVE. |

**To change things:** Search [huggingface.co/models](https://huggingface.co/models) with filter **task: text-classification** or search "sentiment". Copy any model ID into the `model=` argument.

---

## Lines 59–60: Pause and clear

Same pattern — pause, clear, next section.

---

## Lines 62–65: Named Entity Recognition (NER)

```python
ner = pipeline("ner", device="mps")
result = ner("I'm learning about pipelines with Hugging Face!")
for entity in result:
    print(entity)
```

**What is NER?**  
**Named Entity Recognition** means: read a sentence and **spot "proper nouns" and important bits** — names of **people**, **companies/organizations**, **locations**, **dates**, etc.

Human analogy: highlight every name in a news article with a colored marker and write what *kind* of thing it is.

Example input: `"I'm learning about pipelines with Hugging Face!"`  
The model might find **"Hugging Face"** and tag it as an **organization** (`ORG`).

| Line | What happens |
|------|--------------|
| **62** | `pipeline("ner", ...)` — load a default NER model. `"ner"` is shorthand for the task name on Hugging Face. |
| **63** | Run the sentence through the model. |
| **64–65** | Loop over each detected entity and print it. Each item is a dict, often like: `{'entity': 'Hugging', 'score': 0.99, 'index': 6, 'word': 'Hugging', 'start': 35, 'end': 42, 'type': 'ORG'}` — word found, type of entity, confidence, character positions in the string. |

**This is not an LLM chatbot.** It does not reply to you. It **labels parts of your text**.

**To change things:**
- Try: `"Barack Obama visited Paris in 2019."` — expect person, location, and maybe date tags.
- Swap to a domain-specific NER model (medical, legal) on the Hub if you work in a specialized field.

---

## Lines 67–68: Pause and clear

Same pattern.

---

## Lines 70–78: Summarization

```python
summarizer = pipeline("summarization", device="mps")
text = """
The Hugging Face transformers library is an incredibly versatile and powerful tool for NLP.
It allows users to perform a wide range of tasks such as text classification, named entity recognition, and question answering, etc.
It's an extremely popular library that's widely used by the open-source data science community.
It lowers the barrier to entry into the field by providing Data Scientists with a productive way to work with transformer models.
"""
summary = summarizer(text, max_length=50, min_length=20, do_sample=False)
print(summary[0]['summary_text'])
```

**What is summarization?**  
You give the AI a **long piece of text**; it writes a **shorter version** that keeps the main points. Like asking someone: "Explain this article in two sentences."

| Line | What happens |
|------|--------------|
| **70** | Load a summarization model via `pipeline("summarization", ...)`. |
| **71–76** | A multi-line string (`"""..."""`) holding a paragraph about Hugging Face — long enough that summarization is meaningful. |
| **77** | Call the summarizer with extra knobs: |
| | **`max_length=50`** — output should be at most ~50 **tokens** (not characters — roughly word-pieces). |
| | **`min_length=20`** — output should be at least ~20 tokens (avoids one-word "summaries"). |
| | **`do_sample=False`** — **deterministic**: same input always gives the same summary. If `True`, the model adds randomness (creative but less repeatable). |
| **78** | Print `summary[0]['summary_text']` — the shortened text lives inside the first dict in the returned list. |

**To change things:**
- Paste a news article or your own long text into `text`.
- Increase `max_length` for a longer summary; decrease for a tweet-sized one.
- Load text from a file: `text = open("article.txt").read()`.

---

## Lines 80–81: Pause and clear

Same pattern.

---

## Lines 83–94: Translation (English → Korean)

```python
translator = pipeline(
    "translation",
    model="facebook/nllb-200-distilled-600M",
    src_lang="eng_Latn",
    tgt_lang="kor_Hang",
    device="mps",
)

result = translator("I'm learning about pipelines with Hugging Face!")
print(result)
print("-" * 100)
print(result[0]['translation_text'])
```

**What is translation?**  
Converting text from one human language to another. Here: **English → Korean**.

| Line | What happens |
|------|--------------|
| **83–89** | Build a translation pipeline with a specific model: |
| | **`"translation"`** — the task type. |
| | **`model="facebook/nllb-200-distilled-600M"`** — Meta's **NLLB** (No Language Left Behind) model, trained on 200+ languages. "Distilled" means a smaller, faster version of a larger model. |
| | **`src_lang="eng_Latn"`** — source = English written in Latin script. |
| | **`tgt_lang="kor_Hang"`** — target = Korean written in Hangul script. |
| | **`device="mps"`** — run on Apple GPU. |
| **91** | Translate one English sentence. |
| **92** | Print the full result object (useful for debugging). |
| **93** | Print a line of 100 dashes as a visual separator. |
| **94** | Print just the translated string: `result[0]['translation_text']`. |

**Language codes:** NLLB uses codes like `eng_Latn`, `kor_Hang`, `jpn_Jpan` (Japanese), `fra_Latn` (French). The pattern is `language_Script`.

**To change things:**
- Change `tgt_lang="jpn_Jpan"` for Japanese, `"fra_Latn"` for French, etc.
- Use a larger NLLB checkpoint on the Hub for better quality (slower, more memory).

---

## Lines 96–103: Text-to-image (Stable Diffusion XL Turbo)

```python
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", torch_dtype=torch.float16, use_safetensors=True, variant="fp16")
pipe.to(device="mps")
prompt = "A solo Korean male student learning AI Engineering in a vibrant pop-art style"
image = pipe(prompt=prompt, num_inference_steps=5, guidance_scale=0.5).images[0]

output_path = "generated_image.png"
image.save(output_path)
print(f"Image saved to {output_path}")
```

**What is text-to-image?**  
You write a **description** (a "prompt"); the AI **generates a new picture** that tries to match it. This is **not** text generation — it outputs pixels, not words.

| Line | What happens |
|------|--------------|
| **96** | **`from_pretrained("stabilityai/sdxl-turbo")`** — download/load **Stable Diffusion XL Turbo**, a fast image model from Stability AI. |
| | **`torch_dtype=torch.float16`** — use **half-precision** numbers (16-bit floats). Uses less GPU memory; standard for image models. |
| | **`use_safetensors=True`** — load weights from the safer `.safetensors` format (preferred over older `.bin`). |
| | **`variant="fp16"`** — explicitly request the half-precision weight files. |
| **97** | **`pipe.to(device="mps")`** — move the entire model to your Apple GPU. |
| **98** | **`prompt = "..."`** — the text description of the image you want. Edit this to change what gets drawn. |
| **99** | **Generate the image:** |
| | **`num_inference_steps=5`** — how many denoising steps (Turbo is designed for very few — classic SD often uses 20–50). More steps = often sharper, but slower. |
| | **`guidance_scale=0.5`** — how strictly the image must follow the prompt. Turbo uses lower values than older models. |
| | **`.images[0]`** — the pipeline returns a list of images; take the first one. |
| **101–102** | Save as `generated_image.png` in your current folder. |
| **103** | Confirm the file path in the terminal. |

**First run warning:** This model is **large** (multiple GB download). Needs a decent GPU and several GB of free memory.

**To change things:**
- Change `prompt` for different subjects, styles, or colors.
- On NVIDIA: `device="cuda"` and keep `float16`.
- On CPU only: expect very slow generation; consider skipping this block.

---

## Lines 105–112: Text-to-speech

```python
synthesizer = pipeline("text-to-speech", "microsoft/speecht5_tts", device="mps")
embedding_dataset = load_dataset("Matthijs/cmu-arctic-xvectors", split="validation", trust_remote_code=True)
speaker_embeddings = torch.tensor(embedding_dataset[7306]["xvector"]).unsqueeze(0)
speech = synthesizer("Hello, are you still studying to be LLM Engineer?", forward_params={"speaker_embeddings": speaker_embeddings})

output_path = "generated_speech.wav"
sf.write(output_path, speech["audio"], speech["sampling_rate"])
print(f"Speech saved to {output_path}")
```

**What is text-to-speech?**  
You type words; the AI **speaks them** and saves an audio file (`.wav`). Like a robot voice reading your sentence aloud.

**Why speaker embeddings?**  
The same words can sound different depending on **who** is "talking" — male vs female, deep vs high voice, accent, etc. A **speaker embedding** is a list of numbers that captures "what this voice sounds like." SpeechT5 needs one so it knows *which voice* to mimic.

| Line | What happens |
|------|--------------|
| **105** | Load Microsoft's **SpeechT5** TTS model via pipeline. Second argument is the model name. |
| **106** | Download a small dataset of pre-computed speaker voice fingerprints (`xvectors`). `split="validation"` = use the validation split. `trust_remote_code=True` allows dataset-specific loading code from the Hub (only use with datasets you trust). |
| **107** | Pick row **7306** from the dataset — one specific person's voice. Convert their `xvector` to a PyTorch tensor. **`unsqueeze(0)`** adds a batch dimension (shape the model expects: one speaker, not a flat list). |
| **108** | Synthesize speech for the given English sentence. **`forward_params={"speaker_embeddings": ...}`** passes the chosen voice into the model. |
| **110–111** | **`sf.write(...)`** — save raw audio array and **sampling rate** (how many audio samples per second, e.g. 16000 Hz) to `generated_speech.wav`. |
| **112** | Print confirmation. |

**To change things:**
- Change the spoken text on line 108.
- Change `7306` to another index for a different voice (dataset has thousands).
- Try other TTS models on the Hub (Bark, Parler-TTS, etc.) — APIs differ slightly.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Run on NVIDIA GPU | Replace every `device="mps"` with `device="cuda"` |
| Run on CPU only | Use `device="cpu"` everywhere; expect slow image/TTS |
| Skip heavy sections | Comment out lines 96–103 (image) and/or 105–112 (speech) — large downloads |
| Try a different AI task | Change the first argument to `pipeline(...)`, e.g. `"question-answering"` |
| Pick a better model | Add `model="author/model-name"` to any pipeline call |
| Keep all terminal output | Remove all `clear()` calls between sections |
| Faster first demo | Only run one pipeline section until you understand the pattern |

---

## Quick reference: pipeline tasks in this file

| Task name in code | What it does in plain English | Example input | Example output |
|-------------------|------------------------------|---------------|----------------|
| `"sentiment-analysis"` | Is the text happy/positive or sad/negative? | `"I'm excited!"` | `POSITIVE`, score 0.99 |
| `"ner"` | Find names of people, orgs, places in text | `"Hugging Face is cool"` | `Hugging Face` → ORG |
| `"summarization"` | Shorten long text | 4-sentence paragraph | 1–2 sentence summary |
| `"translation"` | Convert language A → language B | English sentence | Korean sentence |
| `AutoPipelineForText2Image` | Draw a picture from a description | pop-art student prompt | `generated_image.png` |
| `"text-to-speech"` | Speak text aloud | `"Hello..."` | `generated_speech.wav` |

---

## How this connects to LLMs

Not every section here is an **LLM** (chat-style model). That is intentional — real AI engineering uses many model types:

- **Sentiment, NER, summarization, translation** — specialized text models (often smaller than ChatGPT).
- **SDXL Turbo** — a **diffusion** image model, not a language model.
- **SpeechT5** — a **speech** model.

The **same Hugging Face pattern** applies everywhere: find a model on the Hub, load it, pass input, get output. **`pipeline()`** is the beginner-friendly front door. Later weeks go deeper into tokens, training, and chat LLMs — this script shows the breadth of what "AI models" can do before you focus on one type.
