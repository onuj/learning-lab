# system_info.py — Line-by-Line Guide

**Source file:** `code/week4/system_info.py`

This is the **course's local helper module** (from [Ed Donner's llm_engineering repo](https://github.com/ed-donner/llm_engineering/blob/main/week4/system_info.py)). It is **not** the PyPI package named `system-info` — same name, completely different API.

It inspects your computer and returns **structured facts** an LLM can use to answer: *"Do I need to install a compiler? Which package manager? What optimization flags make sense on this CPU?"*

Week 4 scripts embed this in prompts before asking models to generate **`clang++`** or **`rustc`** commands.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **Toolchain** | Compilers and build tools (`clang`, `cmake`, `make`, …). |
| **Target triple** | String describing OS + CPU for binaries (e.g. `aarch64-apple-darwin`). |
| **Package manager** | Installs software (`brew`, `apt`, `winget`, …). |
| **SIMD** | CPU instructions for parallel math (`NEON`, `AVX2`, …). |
| **WSL** | Windows Subsystem for Linux — Linux environment inside Windows. |
| **Rosetta 2** | macOS layer running Intel binaries on Apple Silicon. |
| **PATH** | List of folders where the OS searches for programs like `clang`. |
| **Private function (`_name`)** | Internal helper — not meant for imports from lesson scripts. |

**Public API (what you import):**

| Function | Returns |
|----------|---------|
| **`retrieve_system_info()`** | `os`, `package_managers`, `cpu`, `toolchain` |
| **`rust_toolchain_info()`** | Rust/cargo/rustup paths, versions, targets |

---

## Lines 1–4: Top-level imports

| Line | What | Why |
|------|------|-----|
| **1** `import os` | OS access | `cpu_count()`, `environ` for Rust env vars. |
| **2** `import platform` | Cross-platform OS info | `system()`, `machine()`, `release()`. |
| **3** `import shutil` | Shell utilities | **`shutil.which`** finds executables on PATH. |
| **4** `import subprocess` | Run commands | Compiler version checks, `sysctl`, etc. |

**Alternatives:** `psutil` third-party lib gives richer CPU/RAM — adds dependency; this file stays stdlib-heavy.

---

## Lines 9–22: `_run(cmd, timeout=3)`

```python
def _run(cmd, timeout=3):
    try:
        if isinstance(cmd, str):
            return subprocess.check_output(
                cmd, shell=True, text=True, stderr=subprocess.DEVNULL, timeout=timeout
            ).strip()
        else:
            return subprocess.check_output(
                cmd, shell=False, text=True, stderr=subprocess.DEVNULL, timeout=timeout
            ).strip()
    except Exception:
        return ""
```

**What:** Safely run a shell command; return stdout text or **`""`** on any failure.

**Line by line:**

| Part | Meaning |
|------|---------|
| **`timeout=3`** | Kill hung commands after 3 seconds — avoids blocking forever. |
| **`isinstance(cmd, str)`** | String → run through shell (`grep ... \| cut ...`). List → direct argv (`["clang", "-dumpmachine"]`) — **safer**, no injection. |
| **`check_output`** | Returns stdout; raises on non-zero exit (caught by `except`). |
| **`stderr=DEVNULL`** | Hide error spam when probing optional tools. |
| **`.strip()`** | Trim trailing newlines. |
| **`except Exception: return ""`** | Missing `clang`, permission denied, timeout → treat as "not available." |

**Why:** Lesson scripts need **best-effort** probing — one failed command must not crash the whole report.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Log exceptions | Easier debugging; noisier for students. |
| Longer timeout | Better for slow `powershell` on Windows. |
| `subprocess.run` + returncode check | More control; more code. |

---

## Lines 25–27: `_first_line(s)`

**What:** Take multiline stdout; return first non-empty line.

**Why:** `--version` output often has a banner; prompts need one clean line like `Apple clang version 16.0.0`.

---

## Lines 30–31: `_which(name)`

**What:** Wrapper around **`shutil.which(name)`** — full path to executable or `""`.

**Why:** Before running `["/usr/bin/clang", "--version"]`, confirm `clang` exists.

**Alternatives:** `command -v clang` via `_run` — less portable in Python.

---

## Lines 34–35: `_bool_from_output(s)`

**What:** True if trimmed string is in `{"1", "true", "True", "YES", ...}`.

**Why:** macOS **`sysctl -in sysctl.proc_translated`** returns `1` under Rosetta — needs parsing to bool.

---

## Lines 41–96: `_os_block()`

**What:** Build dict describing operating system environment.

**Key lines:**

| Lines | What |
|-------|------|
| **42–45** | `platform.system()` → `Darwin`/`Linux`/`Windows`; `machine()` → `arm64`/`x86_64`; release/version strings. |
| **46** | **Kernel:** On Windows use `release`; elsewhere prefer `uname -r` for Linux kernel version. |
| **48–61** | **Linux only:** Parse `/etc/os-release` for distro name (Ubuntu, Fedora, …). |
| **64–71** | **WSL detection:** Read `/proc/version` for "microsoft" or "wsl". |
| **73–75** | **Rosetta:** On Darwin, `sysctl proc_translated` → running Python under translation? |
| **77–84** | **Target triple:** Ask first available `clang` or `gcc` for `-dumpmachine` — e.g. `arm64-apple-darwin`. |
| **86–96** | Return structured dict with all fields. |

**Why target triple matters:** Rust/C++ cross-compile flags (`--target`) must match where the binary runs.

**Alternatives:** Skip WSL/Rosetta if you only target native Mac labs.

---

## Lines 102–119: `_package_managers()`

**What:** List install tools present on this OS.

| OS | Checks |
|----|--------|
| **Windows** | `winget`, `choco`, `scoop` |
| **Darwin** | Xcode CLT (`xcode-select -p`), `brew`, `port` |
| **Linux** | `apt`, `dnf`, `yum`, `pacman`, `zypper`, `apk`, `emerge` |

**Why:** LLM install instructions should say `brew install llvm` on Mac vs `apt install build-essential` on Ubuntu — not generic "install a compiler."

---

## Lines 125–187: `_cpu_block()`

**What:** CPU brand, core counts, optional SIMD flags.

| Section | How |
|---------|-----|
| **Brand** | `/proc/cpuinfo` (Linux), `sysctl machdep.cpu.brand_string` (Mac), PowerShell/WMI (Windows). |
| **Logical cores** | `os.cpu_count()` — threads available to Python. |
| **Physical cores** | OS-specific queries; Linux approximates via `lscpu` unique core/socket pairs. |
| **SIMD** | Parse CPU flags for `AVX2`, `NEON`, etc. — hints for `-march=native` / `/arch:AVX2`. |

**Why:** Suggest parallel `make -j8` using core count; pick SIMD-aware compiler flags.

**Alternatives:** Skip SIMD block on Windows (comment in source) — brand often enough for MSVC.

---

## Lines 193–222: `_toolchain_block()`

**What:** Nested dict of compiler and build tool version strings.

**Inner helper `ver_line(exe, args=("--version",))`:**

1. `_which(exe)` — is it installed?
2. `_run([path, *args])` — get version output.
3. `_first_line(out)` — one-line summary.

**Checks:** `gcc`, `g++`, `clang`, `cl` (MSVC), `cmake`, `ninja`, `make`, `ld.lld`.

**Why:** Prompt can say "you already have Apple clang 16 — use `clang++` not `apt install gcc`."

**MSVC note:** `cl` only works inside Visual Studio dev shell — empty string is normal otherwise.

---

## Lines 228–241: `retrieve_system_info()` — public API

```python
def retrieve_system_info():
    return {
        "os": _os_block(),
        "package_managers": _package_managers(),
        "cpu": _cpu_block(),
        "toolchain": _toolchain_block(),
    }
```

**What:** Single entry point week4 scripts import.

**Why:** One function call → JSON-serializable dict you paste into an LLM user message.

**Usage:**

```python
from system_info import retrieve_system_info
info = retrieve_system_info()
# embed str(info) or json.dumps(info) in prompt
```

**Do not:** `pip install system-info` and import that — wrong package.

---

## Lines 244–359: `rust_toolchain_info()` — public API

**What:** Rust-specific companion report for `week4_5-rust-open.py`.

**Structure built in `info` dict (lines 255–275):**

| Key | Purpose |
|-----|---------|
| `installed` | Any of rustc/cargo/rustup found? |
| `rustc` | path, version, host triple, release, commit |
| `cargo` | path, version |
| `rustup` | active/default toolchain, installed targets |
| `rust_analyzer` | IDE tool path if present |
| `env` | `CARGO_HOME`, `RUSTUP_HOME`, `RUSTFLAGS`, `CARGO_BUILD_TARGET` |
| `execution_examples` | Ready-made command strings |

**Key logic:**

| Lines | What |
|-------|------|
| **278–286** | `_which` for `rustc`, `cargo`, `rustup`, `rust-analyzer`. |
| **289–303** | `rustc --version` and `--verbose` parsed line-by-line for host/release/commit. |
| **308–333** | `rustup show`, `toolchain list`, `target list --installed`. |
| **336–343** | Example `cargo build/run/test` and `rustc hello.rs` strings. |
| **348–357** | Default `~/.cargo` and `~/.rustup` if env vars unset but folders exist. |

**Why:** Startup prompt in week4_5 asks Ollama for optimal `rustc` flags — needs to know if Rust is installed and which targets exist.

**Alternatives:** Return plain text instead of dict — dict is easier for structured prompts.

---

## Import rule for lesson scripts

Scripts in **`code/week4/`** sit beside this file:

```python
from system_info import retrieve_system_info, rust_toolchain_info
```

Run:

```bash
cd LLM-UDY/AI-ENG-CORE
uv run python code/week4/week4_3-cpp.py
```

Python adds the script's directory to `sys.path` so **`system_info`** resolves to **this** file.

---

## What to change for common goals

| Goal | Action |
|------|--------|
| Richer prompts | Add Python version or RAM in `retrieve_system_info()` |
| Faster probes | Lower `_run` timeout (may miss slow Windows WMI) |
| CI Docker image | Expect minimal toolchain strings — LLM should still suggest `apt install` |
| Debug empty clang | Run `which clang` in terminal; install Xcode CLT or LLVM |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **Target triple** | Platform string for native compiled code |
| **Toolchain** | Compilers + build utilities on your machine |
| **`_run`** | Safe command runner returning stdout or empty string |
| **rust_toolchain_info** | Rust install detection for porting demos |
