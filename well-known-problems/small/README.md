# Hand-designed 2-symbol cryptids

All machines are designed directly on a 0/1 tape. The first three share the divisibility engine below.

## Shared engine: divisibility with pointer gaps

Numbers are unary blocks of 1s. A block in use carries a single 0, its "pointer gap". A fixed
anchor cell (a lone 1) sits left of the main block, so every block can be found by counting zeros.

To test whether d divides x, the machine advances x's gap one cell at a time and moves d's gap
along with it. Each time d's gap reaches the end of d, it wraps back to d's start. When x's gap
reaches the end of x, d divides x exactly when d's gap is back at its start. One or two flag cells
record whether d has wrapped yet, or wrapped twice.

## Quasiperfect numbers, BB(91) (`src/qp2.py`)

The tape layout is `S | anchor | N | D | flag`. S is the running sum of the divisors of n found so
far, growing to the left. For d = 1, 2, … the machine tests whether d | n and, if so, adds d cells
to S. Once d exceeds n (D never wraps), it erases 2 cells of S per cell of N, then 1 more, and halts
iff S is then exactly empty, i.e. σ(n) = 2n + 1.

**Checks:** with targets σ(n) = 2n, 2n+2, 2n+3, 2n+4 and 2n+12, the machine halts at the reference
n (6, 20, 18, 12, 24). On the real problem, S equals σ(n) at every n = 1…107. The design has 93
states, merged automatically to 91; the merged version was rechecked.

## Landau's 4th problem, BBB(85) (`src/landau2.py`)

The tape layout is `M | anchor | N | D | F1 F2`, with M = n and N = n²+1. The machine tries
d = 2, 3, …. The first d that divides N is N itself exactly when D wrapped only once; then N is
prime and the machine enters the beep state. Next, N grows by 2n+1: one cell from filling its gap,
then two cells per cell of M. Then M grows by 1.

**Checks:** the tape holds n and n²+1 correctly at every round through n = 20. The machine beeps
exactly at n = 1, 2, 4, 6, 10, 14, 16. The design has 87 states, merged to 85 with the beep state
(AE) kept separate.

## Fibonacci primes, BBB(92) (`src/fib2.py`)

This machine uses the same primality engine, with M = Fₖ₋₁ and N = Fₖ. One loop builds a new block
T = Fₖ₋₁ + Fₖ: it first walks N's gap, then consumes M, adding one cell to T per step. Moving the
anchor cell to the far side of N then turns the old N into the new M and T into the new N.

**Checks:** every round holds (Fₖ₋₁, Fₖ) for k = 4…17. The machine beeps exactly at F = 2, 3, 5, 13,
89, 233. The design has 95 states, merged to 92 with the beep state (AE) kept separate.

## 5x+1 trajectories, BB(50)–BB(74) (`src/fivex.py`)

These machines decide whether the 5x+1 trajectory of the seeds 21, 25, 37, 41 and 45 reaches 1. The
tape holds x in unary.

* **Halving pass:** the machine erases X two cells at a time and builds h = ⌊x/2⌋ one cell per
  pair.
* **x even:** X runs out exactly, and h becomes the new x. If h = 1, the trajectory has reached 1
  and the machine halts.
* **x odd:** one cell is left over, and 5x+1 = 10h + 6. The machine builds that by appending 10
  cells per cell of h, plus 6.

Each machine is 29 states of logic plus one state per cell of the seed (50–74 states after
merging).

**Checks:** seeds known to reach 1 (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64) all halt. Seeds 5, 13 and
17, which fall into the 13- and 17-cycles, never halt; their simulated values match the true
trajectory for 135–365 steps. For each real seed, the values on the tape match the 5x+1 trajectory
as far as the simulation reached (values up to about 2,900). The merged machines were rechecked.

## Reproduce

From `src/`, run `python3 test_qp2.py`, `python3 test_landau2.py` and `python3 test_fib2.py`, `python3 test_fivex.py`.
