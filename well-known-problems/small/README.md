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

## Odd almost perfect numbers, BB(97) (`src/qp2.py`, `build(c=0, n0=3, credit=True, step=2)`)

The only known almost perfect numbers (σ(n) = 2n − 1) are the powers of 2. Whether an odd one
greater than 1 exists is open; it would need at least six prime factors. This machine is the
quasiperfect machine with three changes:

* **Free cell:** S starts each round with one free cell, so the final check becomes σ(n) + 1 = 2n.
* **Odd n only:** N grows by 2 per round.
* **Start at n = 3:** the first round has no free cell, which does not matter because 3 fails
  either way.

The design has 99 states, merged to 97.

**Checks (`src/test_ap2.py`):**

* Variants with targets σ(n) + 1 = n + c (c = 2, 5, 7, 10, 12) halt at the reference odd n
  (5, 9, 25, 15, 21), in both the design and the merged version.
* The real machine tests n = 3, 5, 7, …, 127 in order, with S = σ(n) + 1 each time, and never
  halts.

## Solitary numbers 10, 14, 15, 20, BB(111)–BB(138) (`src/qp2.py`, `build(c=0, u, w, n0=N+1)`)

These machines are the quasiperfect engine with two changes. Each divisor step appends u cells to
S, and the final check erases w cells per cell of N, so the machine halts iff u·σ(n) = w·n.
Here σ(N)/N = w/u, for example 5·σ(n) = 9n for N = 10. The search starts at n = N + 1. The size
grows with u, w and N: 111, 120, 115 and 138 states for N = 10, 14, 15 and 20.

**Checks (`src/test_solitary2.py`):**

* Started at n = 1 instead, each machine halts at exactly N.
* Each real machine tests n = N+1, N+2, … in order, with S = u·σ(n) every time, and never halts.
  This was checked through n ≈ 90.
* The merged versions were rechecked.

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

## 5x+1 trajectories, BB(30)–BB(54) (`src/seeded.py`)

These machines are seeded versions of the existing 5n+1 cryptid by Kevin Knight (Math Kook), BB(9),
which decides whether 7 reaches 1. That machine keeps x in unary and applies the accelerated map
(x/2 or (5x+1)/2). After a 20-step start-up it holds 7 as a solid block of ones, with the head on
the second-to-last one, in state A.

The seeded versions keep its 9 states unchanged and prepend s states that write s ones and hand
over to state A in that same configuration. Seed s therefore costs s + 9 states: 30, 34, 46, 50
and 54 for s = 21, 25, 37, 41 and 45.

**Checks (`src/test_seeded.py`):**

* Seed 7 reproduces the original machine's configuration after its 20-step start-up.
* Seeds known to reach 1 (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64) all halt.
* Seeds 5, 13 and 17 never halt: they cycle, and the tape follows the cycle exactly.
* For each real seed, the solid blocks on the tape follow its trajectory in order, for example
  21 → 53 → 133 → 333 → 833 → 2083 and 25 → 63 → 158 → 79 → … → 1183.

## Factorial primes, BBB(99) (`src/fact2.py`)

This machine uses the same primality engine as Landau, with M = n and N = n! + 1. Moving to the
next n uses the identity (n+1)! + 1 = (n! + 1) + n·n!. For each cell of M, a pass walks N's gap
across n! of N's cells, appending one cell per step to a new block T. Then T is merged into N, and M
grows by one.

The design has 103 states, merged to 99 with the beep state (AE) kept separate.

**Checks (`src/test_fact2.py`):** every round holds (n, n! + 1) for n = 2…7, up to
5041. Both versions beep at exactly n! + 1 = 2, 3, 7 and stay silent on the composites
25, 121, 721 and 5041.

## Artin's primitive root conjecture (base 2), BBB(103) (`src/artin2.py`)

The machine beeps once for each odd p ≥ 3 for which the multiplicative order of 2 mod p is p − 1.
Only primes can satisfy this (for a composite odd p the order is smaller than p − 1), so no
primality test is needed. The machine beeps forever iff 2 is a primitive root of infinitely many
primes.

The tape layout is `Y | anchor | KF | X | Z`.

* **X:** p ones and a gap. The gap position is v = 2ᵏ mod p, so wrapping at p is automatic.
* **KF:** p ones and a gap. The gap position is the step counter k.
* **Y and Z:** plain unary blocks.

One step, v → 2v mod p, runs in three passes:

1. Move Y into X's gap, wrapping at p.
2. Move X's gap down to 0, adding one cell to both Y and Z each time.
3. Move Z back into X's gap.

When v returns to 1, the machine beeps iff this happened at step p − 1, which it reads directly from
KF's gap position. Then all footprints grow by 2 for the next odd p.

**Checks (`src/test_artin2.py`):** both the 104-state design and the merged 103-state version beep at
exactly p = 3, 5, 11, 13, 19, 29, 37, 53, 59, 61, 67, 83, which are all primes up to 83 with 2 as a
primitive root. Neither ever beeps for a composite p.

## Reproduce

From `src/`, run `python3 test_qp2.py`, `python3 test_ap2.py`, `python3 test_landau2.py` and `python3 test_fib2.py`, `python3 test_artin2.py`, `python3 test_fact2.py`, `python3 test_solitary2.py`, `python3 test_seeded.py`.
