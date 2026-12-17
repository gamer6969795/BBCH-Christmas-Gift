# Cryptids for well-known open problems

These are 2-symbol Turing machines, each with fewer than 100 states, whose halting or beeping
behaviour is equivalent to a famous open problem. Millennium Prize problems are excluded, and so is
every problem already listed on the [bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids)
as of 2026-12-17. All three machines are hand-designed. They live in [`small/`](small/), and their
source and tests are in `small/src/`.

| Problem | Behaviour | Machine | File |
|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(91)** | [`quasiperfect_2symbol.txt`](small/quasiperfect_2symbol.txt) |
| Landau's 4th problem (n²+1 primes) | Beeps once per n with n²+1 prime; beeps forever iff there are infinitely many | **BBB(85)**, beep state AE | [`landau_n2p1_2symbol.txt`](small/landau_n2p1_2symbol.txt) |
| Fibonacci primes | Beeps once per prime Fibonacci number; beeps forever iff there are infinitely many | **BBB(92)**, beep state AE | [`fibonacci_primes_2symbol.txt`](small/fibonacci_primes_2symbol.txt) |

* **Format:** the standard text format, started on a blank tape, with state names A…Z, AA, AB, …
  and `---` for an undefined (halting) transition.
* **Beeping machines** use the *beep-state* convention: the machine quasihalts iff the named beep
  state is visited only finitely often.
* **Proofs:** no Lean proofs are included yet.
* **Earlier material:** compiled machines, multi-symbol machines, and machines for other problems
  (factorial primes, solitary numbers, aliquot 276, three cubes 114, and others) were removed. They
  are still in the git history.
