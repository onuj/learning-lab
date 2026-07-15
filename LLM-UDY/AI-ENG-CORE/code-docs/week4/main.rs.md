# main.rs — Line-by-Line Guide

**Source file:** `code/week4/main.rs`

This is **generated Rust output** from `week4_5-rust-open.py`. An LLM ports a heavier Python benchmark (maximum subarray sum with pseudo-random data) into Rust for **maximum runtime performance**.

The program:

1. Generates pseudo-random integers with a **Linear Congruential Generator (LCG)** — same algorithm as the Python `python_hard` snippet.
2. Finds the **maximum subarray sum** (Kadane's algorithm in Rust).
3. Repeats for **20 different seeds** and sums results.
4. Prints total and execution time.

**Compile and run** (from `code/week4/`):

```bash
cd LLM-UDY/AI-ENG-CORE/code/week4
rustc main.rs -O --target aarch64-apple-darwin   # or your rustc path from week4_5
./main
```

`week4_5-rust-open.py` hard-codes a compile command like:

```python
compile_command = ["rustc", "main.rs", "-O", "--target", "aarch64-apple-darwin"]
```

Adjust `--target` to your machine (run `rustc -vV` and use `host:` triple).

---

## Before you read the code: words you will see

| Term | Plain English |
|------|---------------|
| **rustc** | The Rust compiler — compiles `.rs` to a native binary. |
| **LCG** | Simple fast pseudo-random number formula: `next = a*state + c (mod m)`. |
| **Subarray** | Contiguous slice of an array. |
| **Kadane's algorithm** | O(n) max subarray sum — track running sum and best so far. |
| **wrapping_mul** | Integer multiply that wraps on overflow — matches Python `% 2**32` behavior. |
| **Instant** | Rust monotonic timer for benchmarks. |

---

## Line 1: `use std::time::Instant;`

**What:** Imports **`Instant`** — point-in-time for measuring elapsed duration.

**Why:** Lines 61–63 time the whole `total_max_subarray_sum` call, like Python's `time.time()`.

**Learn more:** [Rust Instant docs](https://doc.rust-lang.org/std/time/struct.Instant.html)

---

## Line 2: `use std::cmp::max;`

**What:** Imports the **`max`** function for two comparable values.

**Why:** Kadane's step uses `max(val, current_sum + val)` and `max(best_sum, current_sum)`.

**To change things:** Use `std::cmp::max` inline or `a.max(b)` method on `i64`.

---

## Lines 4–5: LCG constants

```rust
const A: u32 = 1664525;
const C: u32 = 1013904223;
```

**What:** Standard LCG parameters (Numerical Recipes style). Python uses the same `a` and `c` with `m = 2**32`.

**Why:** Keeps generated random sequences **identical** to Python when porting is correct — you can compare `result` values across languages.

**To change things:** Different constants → different pseudo-random stream; must match Python if validating parity.

---

## Lines 7–11: `lcg_next` function

```rust
fn lcg_next(state: &mut u32) -> u32 {
    *state = state.wrapping_mul(A).wrapping_add(C);
    *state
}
```

**What:**

- Takes mutable reference to RNG state (`&mut u32`).
- Updates state with `state = (A * state + C) mod 2^32` using **wrapping** arithmetic.
- Returns new state value (used as random bits).

**Why `wrapping_*`:** Python's `% m` on 32-bit values wraps; Rust panics on overflow in debug by default — wrapping matches Python.

**Python equivalent:**

```python
value = (a * value + c) % m
```

**To change things:** Return only low bits or split into separate `next_u32()` if you refactor.

---

## Lines 13–39: `max_subarray_sum`

```rust
fn max_subarray_sum(n: usize, seed: u32, min_val: i64, max_val: i64) -> i64 {
```

**What:** For length `n`, generates `n` random integers in `[min_val, max_val]` via LCG, then returns maximum subarray sum.

### Lines 17–18: Range setup

```rust
let range_len = (max_val - min_val + 1) as u32;
let mut rng_state = seed;
```

**What:** `range_len` is count of possible values (e.g. -10..10 → 21 values). `rng_state` seeds this sequence.

### Lines 20–22: Kadane state

```rust
let mut first = true;
let mut current_sum: i64 = 0;
let mut best_sum: i64 = i64::MIN;
```

**What:** `first` handles the first element separately. `best_sum` starts at smallest `i64` so any real sum wins.

### Lines 24–35: Main loop (Kadane + LCG)

```rust
for _ in 0..n {
    let rnd = lcg_next(&mut rng_state) % range_len;
    let val = rnd as i64 + min_val;
    ...
}
```

**What each iteration:**

1. Draw next LCG value, mod range length.
2. Shift to `[min_val, max_val]` — same as Python: `% (max_val - min_val + 1) + min_val`.

**Kadane logic:**

| Case | Action |
|------|--------|
| First value | `current_sum = best_sum = val` |
| Later | `current_sum = max(val, current_sum + val)` — extend subarray or start fresh |
| Track best | `best_sum = max(best_sum, current_sum)` |

**Why not store the full array?** Python builds `random_numbers` list then nested loops O(n²). Rust version streams values and runs **O(n)** Kadane — much faster, same answer for max subarray sum.

**Python vs Rust difference:** Python reference uses brute force O(n²) nested loops. The Rust port uses Kadane — **correct max subarray sum**, but if Python used brute force on the same array, results match; the algorithm is smarter in Rust.

**To change things:**

| Goal | Change |
|------|--------|
| Match Python brute force exactly | Reimplement nested `i,j` loops (slower) |
| Larger `n` | Increase with `usize` — watch memory if you store arrays |

**Learn more:** [Kadane's algorithm](https://en.wikipedia.org/wiki/Maximum_subarray_problem)

---

## Lines 41–52: `total_max_subarray_sum`

```rust
fn total_max_subarray_sum(n: usize, initial_seed: u32, min_val: i64, max_val: i64) -> i64 {
    let mut lcg_state = initial_seed;
    let mut total = 0i64;

    for _ in 0..20 {
        let seed = lcg_next(&mut lcg_state);
        total += max_subarray_sum(n, seed, min_val, max_val);
    }

    total
}
```

**What:**

- Outer LCG produces **20 different seeds** (same pattern as Python).
- For each seed, run `max_subarray_sum` and accumulate.

**Why 20 runs:** Stress test — amplifies timing differences between Python and Rust.

**Python equivalent:** `total_max_subarray_sum` in `python_hard` inside `week4_5-rust-open.py`.

---

## Lines 54–67: `main`

```rust
fn main() {
    let n: usize = 10_000;
    let initial_seed: u32 = 42;
    let min_val: i64 = -10;
    let max_val: i64 = 10;

    let start = Instant::now();
    let result = total_max_subarray_sum(n, initial_seed, min_val, max_val);
    let elapsed = start.elapsed();

    println!("Total Maximum Subarray Sum (20 runs): {}", result);
    println!("Execution Time: {:.6} seconds", elapsed.as_secs_f64());
}
```

**What:**

| Line(s) | Purpose |
|---------|---------|
| **56–59** | Same parameters as Python `python_hard` |
| **61–63** | Time only the computation |
| **65–66** | Match Python print format |

**To change things:**

| Parameter | Effect |
|-----------|--------|
| `n = 10_000` | 10k numbers per inner run — increase for longer benchmark |
| `initial_seed = 42` | Reproducible results |
| `min_val` / `max_val` | Wider range → larger sums, different difficulty |

**Compile flags:**

| Flag | Effect |
|------|--------|
| `-O` | Optimized release-style codegen — **use for fair speed compare** |
| `--target aarch64-apple-darwin` | Apple Silicon native binary on M-series Macs |
| `RUSTFLAGS="-C target-cpu=native"` | Extra CPU-specific optimizations |

---

## Relationship to `week4_5-rust-open.py`

| Component | Role |
|-----------|------|
| `python_hard` string | Source algorithm in Python |
| `port()` | LLM writes this `main.rs` |
| `compile_and_run()` | Saves file, runs `rustc`, executes `./main` |
| Gradio UI | Run Python, convert, run Rust side-by-side |

**Note:** `write_output(code)` overwrites `main.rs` when you click **Run Rust** in the UI.

---

## What to change for common goals

| Goal | What to modify |
|------|----------------|
| Verify correctness vs Python | Compare printed totals before comparing seconds |
| Faster Rust | `rustc -O` + native CPU flags; ensure Kadane stays O(n) |
| Cross-platform compile | Use `rustc -vV` host triple instead of hard-coded path |
| Fix wrong results | Check LCG wrapping matches Python `% 2**32` |

---

## Where to become an expert

| Topic | Resource |
|-------|----------|
| Rust book | [The Rust Programming Language](https://doc.rust-lang.org/book/) |
| rustc flags | [rustc book](https://doc.rust-lang.org/rustc/command-line-arguments.html) |
| Random / PRNG | [Rust rand book](https://rust-random.github.io/book/) (for production, prefer `rand` crate over hand-rolled LCG) |
| Max subarray | [Kadane — Wikipedia](https://en.wikipedia.org/wiki/Maximum_subarray_problem) |

---

## Quick glossary

| Term | One-line meaning |
|------|------------------|
| **LCG** | Fast deterministic pseudo-random number generator |
| **Kadane** | Linear-time maximum subarray sum algorithm |
| **wrapping arithmetic** | Overflow behaves like modulo 2^n — matches Python int mod |
| **usize** | Unsigned size type — used for lengths and indices |
| **Instant::elapsed** | Duration since timer started |
| **Target triple** | OS + CPU architecture string for cross-compilation |
