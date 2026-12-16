# Hand-designed small cryptids

These were designed directly on the tape, without the counter-machine compiler. Each one uses extra
tape symbols, so the domain is BB(states, symbols), the same style as the multi-symbol entries on
the bbchallenge Cryptids page. Symbols are numbered 0 to m−1, and `---` marks an undefined (halting)
transition. Beeping machines use the beep-state convention: the machine quasihalts iff the
named state is entered only finitely often.

| Problem | Behaviour | Domain | Compiled version |
|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(24,9)** | BB(1106) |
| Landau's 4th problem | Beep state entered once per prime n²+1 | **BBB(22,8)**, beep state N | BBB(709) |
| Fibonacci primes | Beep state entered once per prime Fibonacci number | **BBB(21,9)**, beep state N | – (new) |

## How they work

* **Divisibility without arithmetic.** For a candidate divisor d (a block of d cells), the block is
  copied repeatedly onto the number's block, cell by cell in a zig-zag. A copy that runs out
  mid-way means d ∤ x. If the *first* copy uses the number up exactly, then d = x, which ends the
  divisor loop (for the beeping machines, it means x is prime).
* **Quasiperfect.** The n cells plus one extra cell form a "budget". Each proper divisor d
  spends d budget cells. The machine halts iff the budget is used up exactly, i.e. s(n) = n + 1;
  overspending abandons that n early.
* **Landau / Fibonacci.** The first n cells (Landau) or the first F₍ₖ₋₁₎ cells (Fibonacci) carry a flag,
  which acts as a second counter inside the same block. One growth sweep turns n²+1 into (n+1)²+1, or
  Fₖ into Fₖ₊₁.

## Verification (`src/`)

* **Quasiperfect:** the same machine with different budgets (s(n) = n, n+2, n+3, n+4, n+8, n+12)
  halts at exactly the first witness from a brute-force reference (6, 20, 18, 12, 56, 24). The real
  machine rejects n = 1…94 without halting.
* **Landau:** beeps exactly for n = 1, 2, 4, 6, 10, 14 (every n ≤ 15 with n²+1 prime), and the tape
  holds n²+1 and n at the start of each round.
* **Fibonacci:** the tape holds (Fₖ, Fₖ₋₁) at every round for k = 3…16, and it beeps exactly at
  2, 3, 5, 13, 89, 233.

No Lean proofs yet.
