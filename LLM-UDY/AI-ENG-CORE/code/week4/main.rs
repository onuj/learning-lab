use std::time::Instant;
use std::cmp::max;

const A: u32 = 1664525;
const C: u32 = 1013904223;

/// LCG – returns the next value in the pseudo‑random sequence.
fn lcg_next(state: &mut u32) -> u32 {
    *state = state.wrapping_mul(A).wrapping_add(C);
    *state
}

/// Compute the maximum subarray sum for a generated sequence of length `n`.
/// The random numbers are produced by an LCG seeded with `seed` and then
/// transformed into the requested range `[min_val, max_val]`.
fn max_subarray_sum(n: usize, seed: u32, min_val: i64, max_val: i64) -> i64 {
    let range_len = (max_val - min_val + 1) as u32;
    let mut rng_state = seed;

    let mut first = true;
    let mut current_sum: i64 = 0;
    let mut best_sum: i64 = i64::MIN;

    for _ in 0..n {
        let rnd = lcg_next(&mut rng_state) % range_len;
        let val = rnd as i64 + min_val;

        if first {
            current_sum = val;
            best_sum = val;
            first = false;
        } else {
            current_sum = max(val, current_sum + val);
            best_sum = max(best_sum, current_sum);
        }
    }

    best_sum
}

/// Sum the maximum subarray sums for 20 independently generated sequences.
fn total_max_subarray_sum(n: usize, initial_seed: u32, min_val: i64, max_val: i64) -> i64 {
    let mut lcg_state = initial_seed;
    let mut total = 0i64;

    for _ in 0..20 {
        let seed = lcg_next(&mut lcg_state);
        total += max_subarray_sum(n, seed, min_val, max_val);
    }

    total
}

fn main() {
    // Parameters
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