# week3_5-aud2txt.py — Line-by-Line Guide

**Source file:** `code/week3/week3_5-aud2txt.py`

This script turns **speech → text** using Hugging Face's **Whisper** model running locally on your machine (via MPS on Apple Silicon).

It compares against an optional OpenAI transcription path (commented out) that you can enable if you want a cloud API baseline.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **ASR (Automatic Speech Recognition)** | AI that listens to audio and writes down what was said — like live captions. |
| **Whisper** | OpenAI's open speech-to-text model, runnable locally through Hugging Face. |
| **Transcription** | The text output from ASR. |
| **Pipeline** | Hugging Face shortcut that loads a model and runs a task for you. |
| **MPS** | Apple's GPU backend for PyTorch on M1/M2/M3/M4 Macs. |
| **Sampling rate** | How many audio samples per second (e.g. 16000 Hz) — affects audio quality. |

**What this script actually does (in order):**

1. Log in via `boilerplate.py`.
2. Load Whisper and transcribe `sample.mp3` from the same folder as this script.
3. Print the Hugging Face transcription.
4. (Optional) OpenAI transcription block is commented out for comparison.

---

## Line 1: `import boilerplate`

**What:** Runs shared setup — load `.env` from project root, log in to Hugging Face.

**Why:** Whisper weights download from the Hub; login keeps downloads reliable for gated or rate-limited models.

**To change things:** See `boilerplate.md` if you see "HF_TOKEN is not set."

---

## Line 2: `from pathlib import Path`

**What:** Imports Python's modern path helper.

**Why:** Used on line 11 to build a reliable path to the audio file next to this script — regardless of which folder you run the command from.

**To change things:** Prefer `Path` over string paths for all file I/O in course scripts.

---

## Line 3: `import requests`

**What:** Imports the **`requests`** HTTP library.

**Why:** In this file it is **not used** by the active Whisper path — likely leftover from an earlier version or planned download step. Safe to remove if you lint unused imports.

**Alternatives:** Use `requests.get(url)` to fetch remote audio URLs instead of a local MP3.

---

## Line 4: `import torch`

**What:** Imports **PyTorch** — the tensor/GPU library Hugging Face models run on.

**Why:** Line 18 passes **`dtype=torch.float16`** to the pipeline — half-precision on GPU saves memory and speeds Whisper.

**Alternatives:** Omit `dtype` for default float32 (more memory, sometimes more stable on CPU).

---

## Line 6: `from boilerplate import clear`

**What:** Imports the pause-and-clear-screen helper.

**Why:** Line 25 calls **`clear()`** before printing transcription so the result appears on a fresh screen.

---

## Lines 7–8: OpenAI and Transformers imports

```python
from openai import OpenAI
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig, TextStreamer, AutoModelForSpeechSeq2Seq, pipeline
```

**What:** Imports cloud client + many Transformers classes.

**Why:** Only **`pipeline`** is used for the live Whisper demo. The others (`AutoTokenizer`, `BitsAndBytesConfig`, …) are **unused** in the current file — copied from a template or reserved for extensions.

**To change things:** Trim to `from transformers import pipeline` for a minimal ASR-only script.

---

## Line 10: `LLAMA = "meta-llama/Llama-3.1-8B-Instruct"`

**What:** A model name constant.

**Why:** **Not used** anywhere in this file — safe to delete. May have been left when adapting another lesson script.

---

## Line 11: Audio file path

```python
audio_filename = str(Path(__file__).resolve().parent / "sample.mp3")
```

**What:** Resolves the MP3 path relative to **`code/week3/`**, not your terminal's current directory.

**Why:** After reorganizing into week folders, a bare filename like `"sample.mp3"` would break when you run from the project root. This always points at `code/week3/sample.mp3`.

**To change things:** Put your audio file in `code/week3/` or change the filename in this line.

---

## Line 12: `audio_file = open(audio_filename, "rb")`

**What:** Opens the MP3 in **binary read** mode (`"rb"`).

**Why:** Intended for the **commented OpenAI API** block (line 38: `file=audio_file`) which uploads raw bytes to the cloud. The active Whisper path uses **`audio_filename`** string on line 22 instead — so this open file is **unused** unless you uncomment the OpenAI section.

**Best practice:** Use `with open(audio_filename, "rb") as audio_file:` inside the API call to auto-close the file.

---

## Lines 14–20: Whisper pipeline

```python
pipe = pipeline(
    "automatic-speech-recognition",
    model="openai/whisper-medium.en",
    device="mps",
    dtype=torch.float16,
    return_timestamps=True
)
```

**Line by line:**

| Line | What | Why / alternatives |
|------|------|-------------------|
| **14** `pipeline(` | Hugging Face task runner | Hides model loading, preprocessing, and inference. |
| **15** `"automatic-speech-recognition"` | Task name (ASR) | Same as `pipeline("asr", ...)`. |
| **16** `model="openai/whisper-medium.en"` | Checkpoint on Hub | `.en` = English-only, smaller than `whisper-medium`. Use `large-v3` for quality, `small` for speed. |
| **17** `device="mps"` | Apple Silicon GPU | `"cuda"` on NVIDIA; `"cpu"` everywhere else (slow). |
| **18** `dtype=torch.float16` | 16-bit floats on GPU | Less VRAM; requires GPU path. On CPU, float32 is often safer. |
| **19** `return_timestamps=True` | Segment timing in result | Enables `result["chunks"]` for subtitles; slightly more work. |

**First run:** Downloads Whisper weights (hundreds of MB) from Hugging Face.

---

## Line 22: `result = pipe(audio_filename)`

**What:** Runs Whisper on the MP3 path — loads audio, runs neural network, returns a dict.

**Why:** Passing the **filename string** is enough; the pipeline reads and decodes the file internally.

**Alternatives:** Pass a NumPy array or raw bytes if you already loaded audio with `librosa` or `soundfile`.

---

## Line 23: `transcription = result["text"]`

**What:** Pulls the full transcript string from the result dict.

**Why:** With `return_timestamps=True`, `result` also has **`"chunks"`** with per-segment times — `"text"` is the concatenated full transcript.

---

## Lines 25–30: Run and print

**What:** `clear()` then prints the transcription inside a banner block.

**Why:** Clear visual separation in terminal demos.

**To change things:** Access `result["chunks"]` when timestamps are enabled for segment-level output.

---

## Lines 32–45: Commented OpenAI path

**What:** Optional cloud transcription using OpenAI's audio API.

**Why:** Left in the file as a comparison — the course note says HF Whisper worked better for this sample.

**To change things:** Uncomment and set `OPENAI_API_KEY` in `.env` to try the API version.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Fix "file not found" | Add `sample.mp3` to `code/week3/` |
| Run on NVIDIA | Change `device="mps"` to `device="cuda"` |
| Faster / smaller model | Use `whisper-small.en` or `whisper-base.en` |
| Non-English audio | Use a multilingual Whisper checkpoint (drop `.en`) |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **Whisper** | OpenAI speech recognition model |
| **ASR** | Speech → text |
| **Pipeline** | Hugging Face one-liner for a whole ML task |
| **MPS** | Apple Silicon GPU in PyTorch |
