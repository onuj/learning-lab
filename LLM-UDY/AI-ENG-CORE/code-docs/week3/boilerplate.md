# boilerplate.py — Line-by-Line Guide

**Source file:** `code/week3/boilerplate.py`

This file is a **shared starter script**. Other Python files in `code/week3/` write `import boilerplate` at the top so they do **not** repeat the same setup code every time.

Think of it as the **front door** every lesson script walks through before doing AI work: load secrets, log in to Hugging Face, and (optionally) clear the screen between demo steps.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Import** | Pull in code from another file or library so you can use it. `import boilerplate` runs that file's code automatically. |
| **Module** | A Python file (like `boilerplate.py`) that other files can import. |
| **Environment variable** | A named setting stored **outside** your source code — read at runtime. Good for secrets you must not paste into GitHub. |
| **`.env` file** | A plain text file in your project folder holding secrets like `HF_TOKEN=hf_abc123`. Never commit it to git. |
| **Hugging Face Hub** | A website ([huggingface.co](https://huggingface.co)) where people upload AI models. Python downloads models from here. |
| **Token (`HF_TOKEN`)** | A password-like string from Hugging Face that proves you are allowed to download certain models. Always starts with `hf_`. |
| **Gated model** | A model that requires you to accept terms on the website **and** log in with a token before downloading. |
| **`login()`** | Hugging Face function that sends your token so downloads work in this Python session. |
| **Boolean / flag** | A True/False variable. Here, `hf_logged_in` tells other scripts whether login succeeded. |
| **Terminal / shell** | The text window where Python prints output. "Clear screen" wipes it so the next demo starts fresh. |

**What this file actually does (in order):**

1. Load your Hugging Face token from `.env`.
2. If the token looks valid, log in to Hugging Face.
3. Define a `clear()` helper other scripts can call to pause and wipe the terminal.

---

## Line 1: `import os`

**What:** Brings in Python's built-in **`os`** module ("operating system").

*(Lines 3–4 import `Path` and set `PROJECT_ROOT` so `.env` is always loaded from the project root — `AI-ENG-CORE/.env` — even when you run scripts from inside `code/week3/`.)*

**Why:** We need two things from it later:
- **`os.getenv(...)`** — read environment variables like `HF_TOKEN`.
- **`os.system(...)`** — run a shell command to clear the terminal (`clear` on Mac, `cls` on Windows).

**To change things:** You rarely remove this. If you stop using `.env` tokens and never clear the screen, you could drop it — but almost every AI script in this course keeps it.

---

## Line 2: `import time`

**What:** Brings in Python's built-in **`time`** module.

**Why:** Used inside `clear()` on line 21 — **`time.sleep(5)`** pauses for 5 seconds so you can read printed output before the screen gets wiped.

**To change things:** Change the `5` on line 21 to `2` (faster) or `10` (more reading time).

---

## Line 4: `from dotenv import load_dotenv`

**What:** Imports **`load_dotenv`** from the third-party **`python-dotenv`** library (installed via pip/uv, not built into Python).

**Why:** AI projects store secret keys in a **`.env` file** instead of hard-coding them in `.py` files. If you put a token in source code and push to GitHub, anyone can steal it. `load_dotenv()` reads `.env` and makes values available to `os.getenv()`.

**Example `.env` file (you create this yourself):**

```
HF_TOKEN=hf_yourActualTokenHere
```

**To change things:** Add more lines to `.env` (e.g. `OPENAI_API_KEY=sk-...`) and read them with `os.getenv("OPENAI_API_KEY")` in other scripts.

---

## Line 5: `from huggingface_hub import login`

**What:** Imports Hugging Face's **`login`** function from the **`huggingface_hub`** library.

**Why:** Many models on the Hub are **gated** — you must:
1. Create a free Hugging Face account.
2. Visit the model page and click "Accept" on the license.
3. Create a token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens).
4. Call **`login(token=...)`** so Python can download that model.

Without login, downloads often fail with confusing permission errors.

**To change things:** If you only ever use tiny public models that never ask for auth, you could skip login — but this course assumes you will use models like Llama that need it.

---

## Lines 8–9: `PROJECT_ROOT` and `load_dotenv(...)`

**What:** Finds the project root folder (`AI-ENG-CORE/`) and loads `.env` from there.

**Why:** Scripts live in `code/week3/`, but your secrets file sits at the project root. Without `PROJECT_ROOT`, running a script from a subfolder would miss `.env`. This line must run **before** reading `HF_TOKEN`. Without it, `os.getenv("HF_TOKEN")` returns `None` even when `.env` contains a valid token.

**To change things:** If your secrets live in a cloud vault (AWS Secrets Manager, etc.), replace this with your own loading logic.

---

## Line 9: `hf_token = os.getenv("HF_TOKEN")`

**What:** Reads the environment variable named **`HF_TOKEN`** and stores it in a Python variable called **`hf_token`**.

**Why:** Hugging Face tokens always start with **`hf_`**. Keeping the token in `.env` means:
- Your `.py` files stay safe to share.
- You can rotate the token without editing code — just update `.env`.

**What you might see:**
- If `.env` exists and has `HF_TOKEN=hf_...` → `hf_token` is that string.
- If `.env` is missing or empty → `hf_token` is `None`.

**To change things:** If you rename the variable in `.env` (e.g. `MY_HF_TOKEN=...`), change `"HF_TOKEN"` here to match.

---

## Line 10: `hf_logged_in = False`

**What:** Creates a **flag** (True/False variable) and sets it to **`False`** — meaning "we have not successfully logged in yet."

**Why:** Other lesson scripts can check **`boilerplate.hf_logged_in`** after importing:

```python
import boilerplate
if not boilerplate.hf_logged_in:
    print("Warning: Hugging Face login failed — model downloads may break.")
```

This avoids trying to download a 16 GB model only to fail at the last second.

**To change things:** Import and use this flag in your own scripts for better error messages.

---

## Lines 12–15: Login when token is valid

```python
if hf_token and hf_token.startswith("hf_"):
    print("HF_TOKEN is set")
    login(token=hf_token, add_to_git_credential=True)
    hf_logged_in = True
```

**What:** If a token exists **and** looks like a real Hugging Face token, log in and flip the flag to **`True`**.

**Line by line:**

| Line | What happens |
|------|--------------|
| **12** | **`if hf_token`** — token is not `None` and not empty. **`and hf_token.startswith("hf_")`** — token looks like Hugging Face format (catches typos like pasting an OpenAI key by mistake). |
| **13** | Print confirmation so you know `.env` was read correctly. |
| **14** | **`login(token=hf_token, ...)`** — authenticate with Hugging Face for this Python session. **`add_to_git_credential=True`** also stores the token for git-based model downloads (some Hub workflows use git). |
| **15** | Set **`hf_logged_in = True`** so other scripts know login worked. |

**Why two checks?** Calling `login()` with garbage (empty string, wrong key type) wastes time and produces vague errors. The `hf_` prefix is a simple sanity check.

**To change things:**
- Set **`add_to_git_credential=False`** if you do not want the token saved in git credentials.
- Add stricter checks (minimum length, etc.) if you want.

---

## Lines 16–17: Message when token is missing

```python
else:
    print("HF_TOKEN is not set — add HF_TOKEN=hf_... to .env")
```

**What:** Runs when line 12's condition failed — no token, or token does not start with `hf_`.

**Why:** Gives a **clear, actionable message** right at the start instead of a cryptic "401 Unauthorized" error ten minutes later when a huge model download fails.

**What you should do if you see this message:**
1. Create a token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens).
2. Create a file named `.env` in the project root (`AI-ENG-CORE/.env`, not inside `code/week3/`).
3. Add one line: `HF_TOKEN=hf_yourTokenHere`
4. Run the script again.

**To change things:** Replace the `print` with **`raise SystemExit("...")`** if you want the script to **stop immediately** when the token is missing.

---

## Lines 20–22: The `clear()` function

```python
def clear():
    time.sleep(5)
    os.system("cls" if os.name == "nt" else "clear")
```

**What:** Defines a reusable function other scripts call to **pause, then wipe the terminal**.

**Line by line:**

| Line | What happens |
|------|--------------|
| **20** | **`def clear():`** — define a function named `clear`. Other files import it with `from boilerplate import clear`. |
| **21** | **`time.sleep(5)`** — wait 5 seconds so you can read whatever was just printed. |
| **22** | **`os.system(...)`** — run a shell command. **`"cls"`** on Windows (`os.name == "nt"`), **`"clear"`** on Mac/Linux. Wipes visible terminal output. |

**Why:** Lesson scripts print a lot. Pausing then clearing makes step-by-step demos easier to follow — each new section starts on a clean screen.

**To change things:**
- Change **`5`** to **`2`** or **`10`** for faster/slower pacing.
- Remove **`time.sleep(5)`** for instant clears.
- Delete the whole function if you prefer scrolling through all output in one long history.

---

## How other files use this

```python
import boilerplate          # runs lines 7–17 automatically (load .env + login)
from boilerplate import clear

clear()                     # pause 5 sec, then wipe the screen
```

**What happens when you `import boilerplate`:**

Python **runs the entire file top to bottom** — not just the functions. That means `load_dotenv()`, token check, and `login()` all happen **once**, the first time any script imports it.

**Why this pattern:** You get authentication and secret loading **for free** without copy-pasting 15 lines into every lesson file.

**To change things:** Add more shared helpers here — e.g. a `get_device()` function that returns `"cuda"`, `"mps"`, or `"cpu"` — and import them the same way other scripts import `clear`.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Fix "HF_TOKEN is not set" | Create `.env` with `HF_TOKEN=hf_...` in the project folder |
| Faster demos | Reduce `time.sleep(5)` in `clear()` to `2` |
| Keep all terminal output | Do not call `clear()` in lesson scripts |
| Stop if token missing | Replace line 17's `print` with `raise SystemExit(...)` |
| Add OpenAI or other keys | Add to `.env`, read with `os.getenv("OPENAI_API_KEY")` |
| Shared GPU detection | Add a `get_device()` function here and import it elsewhere |

---

## How this connects to the rest of the course

Every other script in `code/week3/` starts with **`import boilerplate`**. That one line ensures:

- Your Hugging Face token is loaded.
- You are logged in before any model download.
- You can call **`clear()`** between demo sections.

Once this "front door" works, the lesson files focus on AI concepts — tokenizers, pipelines, loading LLMs — instead of repeating setup code.
