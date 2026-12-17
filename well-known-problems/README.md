# Cryptids for well-known open problems

Turing machines whose halting (or beeping) behaviour is equivalent to a famous open
problem. Every machine here has fewer than 100 states. Millennium Prize problems are excluded,
and so is every problem already listed on the
[bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids) as of 2026-12-17.

All machines are hand-designed, and are in [`small/`](small/), with source and tests in `small/src/`.

## Machines

| Problem | Behaviour | 2-symbol | Multi-symbol | Files |
|---|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(91)** | BB(24,9) | `quasiperfect_2symbol.txt`, `quasiperfect.txt` |
| Landau's 4th problem (n²+1 primes) | Beeps once per prime n²+1 | **BBB(85)**, beep state AE | BBB(22,8), beep state N | `landau_n2p1_2symbol.txt`, `landau_n2p1.txt` |
| Fibonacci primes | Beeps once per prime Fibonacci number | **BBB(92)**, beep state AE | BBB(21,9), beep state N | `fibonacci_primes_2symbol.txt`, `fibonacci_primes.txt` |
| Factorial primes (n!+1) | Beeps once per prime n!+1 | – | BBB(25,12), beep state N | `factorial_primes.csv` |
| Is 10 solitary? | Halts iff some n ≠ 10 has σ(n)/n = 9/5 | – | BB(36,13) | `solitary_10.csv` |
| Is 14 solitary? | Halts iff some n ≠ 14 has σ(n)/n = 12/7 | – | BB(42,15) | `solitary_14.csv` |
| Is 15 solitary? | Halts iff some n ≠ 15 has σ(n)/n = 8/5 | – | BB(41,11) | `solitary_15.csv` |
| Is 20 solitary? | Halts iff some n ≠ 20 has σ(n)/n = 21/10 | – | BB(51,27) | `solitary_20.csv` |

* "–" means no 2-symbol machine under 100 states exists yet.
* Beeping machines use the *beep-state* convention: the machine quasihalts iff the named beep state is
  visited only finitely often.
* No Lean proofs are included yet.

## File formats

* `.txt`: the standard text format, with state names A…Z, AA, AB, … and `---` for an undefined
  (halting) transition. It is only used for machines with at most 10 symbols, because symbols are
  written as single digits.
* `.csv`: one transition per row (state, read, write, move, next), with numbered symbols.

## Removed

Earlier versions of this folder also had compiled machines for Catalan–Dickson 276, three cubes
114, the magic square of squares, Frankl's union-closed sets and Erdős–Gyárfás. They were removed
because every one of them had more than 100 states (199 to 10,625). They, and the compiler that
produced them, are still in the git history.
