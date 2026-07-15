# styles.py — Line-by-Line Guide

**Source file:** `code/week4/styles.py`

This file is **not** a runnable script. It defines one big **CSS string** used by **`week4_5-rust-open.py`** (and similar Gradio apps) to customize colors, layout, and buttons in the browser UI.

**CSS** (Cascading Style Sheets) tells the browser how things look — background colors, borders, hover effects. Gradio renders HTML; passing **`css=CSS`** injects your rules on top of the default theme.

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **CSS** | Styling language for web pages — colors, spacing, fonts. |
| **Gradio `Blocks(css=...)`** | Attaches custom CSS to a Gradio app. |
| **CSS variable (`--name`)** | Reusable color/value defined once in `:root`, used everywhere. |
| **`!important`** | Overrides Gradio's default styles that would otherwise win. |
| **elem_classes** | Gradio lets you tag components with class names to target in CSS. |

**What this file does:** Export **`CSS`** — a triple-quoted string imported as `from styles import CSS`.

---

## Line 1: `CSS = """`

**What:** Starts a **multi-line string** assigned to variable **`CSS`**.

**Why:** Gradio expects one string of CSS rules. Triple quotes allow quotes and newlines inside without escaping.

**Alternatives:**

| Option | Effect |
|--------|--------|
| Separate `.css` file + `Path.read_text()` | Easier for web designers; extra file to ship. |
| Inline `css="..."` in `week4_5` only | No reuse; duplicates if multiple apps share look. |
| Gradio Theme API only (`gr.themes.Monochrome()`) | Less pixel control than custom CSS. |

---

## Lines 2–8: `:root` CSS variables

```css
:root {
  --py-color: #209dd7;
  --cpp-color: #ecad0a;
  --accent: #753991;
  --card: #161a22;
  --text: #e9eef5;
}
```

**What:** Defines **global custom properties** (variables) on the document root.

| Variable | Role |
|----------|------|
| `--py-color` | Blue tint for Python side (buttons, output). |
| `--cpp-color` | Gold/amber for C++/Rust generated side. |
| `--accent` | Purple for main "Port" action button. |
| `--card` | Dark panel background. |
| `--text` | Light gray body text on dark UI. |

**Why:** Change one hex code → whole UI updates consistently.

**Alternatives:** Hard-code hex in every rule — works but painful to retheme.

---

## Lines 10–14: `.gradio-container`

```css
.gradio-container {
  max-width: 100% !important;
  padding: 0 40px !important;
}
```

**What:** Targets Gradio's outer wrapper — full width with horizontal padding.

**Why:** Default Gradio caps width (~768px); this course UI wants side-by-side code panes using the full screen.

**`!important`:** Gradio ships strong defaults; this forces your layout.

**Alternatives:** `max-width: 1400px` for centered wide layout instead of 100%.

---

## Lines 16–22: `.card`

**What:** Dark rounded rectangle style for grouped content (available if you add `elem_classes=["card"]` to components).

**Why:** Visual separation between code areas and controls.

**Note:** In current `week4_5-rust-open.py`, columns use `gr.Code` without `card` class — rule is ready for layout tweaks.

---

## Lines 24–38: Button styles

```css
.convert-btn button { ... background: var(--accent) ... }
.run-btn button { ... background: #202631 ... }
.run-btn.py button:hover { box-shadow: 0 0 0 2px var(--py-color) inset; }
.run-btn.cpp button:hover { ... var(--cpp-color) ... }
```

**What:** Styles buttons by **elem_classes** from the Python UI:

- **`convert-btn`** — purple "Port to Rust/C++" button.
- **`run-btn py` / `run-btn cpp`** — Run Python vs Run compiled code; hover ring in language color.

**Why:** Users instantly see which side of the screen an action affects.

**Alternatives:** Gradio `Button(variant="primary")` — less custom than hover rings.

---

## Lines 40–52: Output text areas

```css
.py-out textarea { ... blue gradient background ... }
.cpp-out textarea { ... gold gradient background ... }
```

**What:** Tinted backgrounds for **`python_out`** and **`cpp_out`** `TextArea` components (`elem_classes=["py-out"]` / `cpp-out`).

**Why:** Execution results visually match Python (blue) vs native code (gold) columns above.

**Alternatives:** Monospace font rules (`font-family: ui-monospace, ...`) for terminal-like output.

---

## Lines 54–59: `.controls .wrap`

**What:** Flexbox alignment for the middle row (Run Python | model dropdown | Port | Run C++).

**Why:** `gap`, `justify-content: center`, `align-items: center` keep controls on one balanced row.

---

## Line 60: Closing `"""`

**What:** Ends the CSS string.

---

## How Python uses this

In `week4_5-rust-open.py`:

```python
from styles import CSS

with gr.Blocks(css=CSS, theme=gr.themes.Monochrome(), ...) as ui:
    ...
    python_run = gr.Button("Run Python", elem_classes=["run-btn", "py"])
```

**What happens:** Gradio injects `CSS` into the page `<style>` block. Classes on components match selectors like `.run-btn.py button`.

**To change things:**

| Goal | Edit |
|------|------|
| Rebrand colors | `:root` variables |
| Wider padding | `.gradio-container` padding |
| New button type | Add class in Python + matching CSS rule |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **CSS variable** | Named color/value reused across rules |
| **elem_classes** | Custom HTML classes on Gradio widgets |
| **`:root`** | Top-level scope for global theme variables |
| **Gradio theme** | Built-in light/dark presets; CSS overrides details |
