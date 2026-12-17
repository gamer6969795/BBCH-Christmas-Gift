# Hand-designed small cryptids

These were designed directly on the tape, without the counter-machine compiler. Each one uses extra
tape symbols, so the domain is BB(states, symbols), the same style as the multi-symbol entries on
the bbchallenge Cryptids page. Symbols are numbered 0 to m−1, and `---` marks an undefined (halting)
transition. Beeping machines use the beep-state convention: the machine quasihalts iff the
named state is entered only finitely often.

| Problem | Behaviour | Domain | Compiled version |
|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(24,9)**; 2-symbol: **BB(91)** (`quasiperfect_2symbol.txt`) | BB(1106) |
| Landau's 4th problem | Beep state entered once per prime n²+1 | **BBB(22,8)**, beep state N | BBB(709) |
| Fibonacci primes | Beep state entered once per prime Fibonacci number | **BBB(21,9)**, beep state N | – (new) |
| Factorial primes n!+1 | Beep state entered once per prime n!+1 | **BBB(25,12)**, beep state N | – (new) |
| Is 10 solitary? | Halts iff some n ≠ 10 has σ(n)/n = 9/5 | **BB(36,13)** | – (new) |
| Is 14 solitary? | Halts iff some n ≠ 14 has σ(n)/n = 12/7 | **BB(42,15)** | – (new) |
| Is 15 solitary? | Halts iff some n ≠ 15 has σ(n)/n = 8/5 | **BB(41,11)** | – (new) |
| Is 20 solitary? | Halts iff some n ≠ 20 has σ(n)/n = 21/10 | **BB(51,27)** | – (new) |

Machines with 10 or more symbols are given only as `.csv` (state, read, write, move, next, with
symbols numbered), because single-digit symbols in the compact text format would be ambiguous.

## How they work

* **Divisibility without arithmetic.** For a candidate divisor d (a block of d cells), the block is
  copied repeatedly onto the number's block, cell by cell in a zig-zag. A copy that runs out
  mid-way means d ∤ x. If the *first* copy uses the number up exactly, then d = x, which ends the
  divisor loop (for the beeping machines, it means x is prime).
* **Quasiperfect.** The n cells plus one extra cell form a "budget". Each proper divisor d
  spends d budget cells. The machine halts iff the budget is used up exactly, i.e. s(n) = n + 1;
  overspending abandons that n early.
* **Solitary numbers.** n has the same abundancy as N iff u·s(n) = v·n, where s(n)/n = v/u in lowest
  terms (s = sum of proper divisors). Each N cell holds a spend level from 0 to v, so the budget is v·n
  units, and each proper divisor d spends u·d units. The search starts at n = N+1; no n < N
  has the same abundancy, which the test checks.
* **Factorial primes.** n flagged cells; for each flag, one pass appends a copy of every old cell except
  the first. That turns n!+1 into (n+1)!+1.
* **Landau / Fibonacci.** The first n cells (Landau) or the first F₍ₖ₋₁₎ cells (Fibonacci) carry a flag,
  which acts as a second counter inside the same block. One growth sweep turns n²+1 into (n+1)²+1, or
  Fₖ into Fₖ₊₁.

## 2-symbol quasiperfect, BB(91) (`src/qp2.py`)

The tape layout is `S | anchor | N | D | flag`:

* N (= n) and D (= d) are unary blocks, each holding a single 0 as a "pointer gap".
* S is the running divisor sum, growing to the left.
* The fixed anchor cell lets every block be found by counting zeros.

To test divisibility, N's gap advances one cell at a time while D's gap cycles through D. When N is
exhausted with D's gap back at its start, d | n, and S grows by d. The flag records whether D's gap
ever wrapped, which tells the machine when d > n. After that, it erases 2 cells of S per cell of N,
then one more, and halts iff S is then exactly empty.

The machine was designed with 93 states and merged automatically to 91. It is checked as follows
(`src/test_qp2.py`):

* With targets σ(n) = 2n, 2n+2, 2n+3, 2n+4 and 2n+12, the 93-state design halts at the reference n
  (6, 20, 18, 12, 24). The merged 91-state version was rechecked on 2n, 2n+2 and 2n+4.
* On the real problem, the S block equals σ(n) at every n = 1…107.

## 2-symbol Landau, BBB(85) (`src/landau2.py`)

The tape layout is `M | anchor | N | D | F1 F2`:

* M = n, N = n²+1 and D = the trial divisor (starting at 2). N and D each carry a pointer gap.
* F1/F2 record whether D's gap has wrapped at least once / at least twice.

When N's gap reaches the end with D's gap back at D's start, d divides n²+1. If D wrapped only once
at that point, then d = n²+1 and no smaller divisor was found, so the number is prime and the
machine enters the beep state. For the next n, the machine fills N's gap (+1) and appends two cells
per cell of M (+2n), then increments M.

The design has 87 states, merged to 85 with the beep state kept separate (state AE). Through n = 20,
the tape holds n and n²+1 correctly at every round. Up to n = 19 the machine beeps exactly at
n = 1, 2, 4, 6, 10, 14, 16; the merged machine was rechecked separately.

## 2-symbol Fibonacci primes, BBB(92) (`src/fib2.py`)

This machine uses the same primality engine as the 2-symbol Landau machine, with M = Fₖ₋₁ and
N = Fₖ. For the next round, a single loop builds a new block T = Fₖ₋₁ + Fₖ to the right of N. It
first walks N's gap leftward, then consumes M from its left end, appending one cell to T per step.
Moving the anchor cell to the far side of N then makes the old N the new M and T the new N, with no
copying back.

The design has 95 states, merged to 92 with the beep state kept separate (state AE). Every round
holds (Fₖ₋₁, Fₖ) for k = 4…17. Both the 95- and 92-state versions beep exactly at
F = 2, 3, 5, 13, 89, 233.

## Verification (`src/`)

* **Quasiperfect:** the same machine with different budgets (s(n) = n, n+2, n+3, n+4, n+8, n+12)
  halts at exactly the first witness from a brute-force reference (6, 20, 18, 12, 56, 24). The real
  machine rejects n = 1…94 without halting.
* **Landau:** beeps exactly for n = 1, 2, 4, 6, 10, 14 (every n ≤ 15 with n²+1 prime), and the tape
  holds n²+1 and n at the start of each round.
* **Fibonacci:** the tape holds (Fₖ, Fₖ₋₁) at every round for k = 3…16, and it beeps exactly at
  2, 3, 5, 13, 89, 233.

* **Factorial primes:** the tape holds n!+1 with n flags for n = 1…7 (up to 5041), and it beeps exactly at
  2, 3 and 7.
* **Solitary 10/14/15/20:** the same machine started at n = 1 halts at exactly N (N's own abundancy).
  Variants with other targets halt at the reference answer (perfect: 6 and 28; σ = 3n/2: 2; σ = 3n: 120;
  3s = 4n: 12; 2s = 3n: 24). The real machines reject every n from N+1 up to about 85–97.
  OEIS A074902 notes that any friend of these numbers would have to exceed 10³⁰.

No Lean proofs yet.
