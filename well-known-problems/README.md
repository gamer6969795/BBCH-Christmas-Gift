# Cryptids for well-known open problems

These are 2-symbol Turing machines, each with fewer than 100 states, whose halting or beeping
behaviour is equivalent to a famous open problem. Millennium Prize problems are excluded, and so is
every problem already listed on the [bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids)
as of 2026-12-17. All machines are hand-designed. They live in [`small/`](small/), and their
source and tests are in `small/src/`.

| Problem | Behaviour | Machine | File |
|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(91)** | [`quasiperfect_2symbol.txt`](small/quasiperfect_2symbol.txt) |
| Landau's 4th problem (n²+1 primes) | Beeps once per n with n²+1 prime; beeps forever iff there are infinitely many | **BBB(85)**, beep state AE | [`landau_n2p1_2symbol.txt`](small/landau_n2p1_2symbol.txt) |
| Fibonacci primes | Beeps once per prime Fibonacci number; beeps forever iff there are infinitely many | **BBB(92)**, beep state AE | [`fibonacci_primes_2symbol.txt`](small/fibonacci_primes_2symbol.txt) |
| 5x+1 trajectory of 21 | Halts iff it reaches 1 | **BB(50)** | [`5x1_seed21_2symbol.txt`](small/5x1_seed21_2symbol.txt) |
| 5x+1 trajectory of 25 | Halts iff it reaches 1 | **BB(54)** | [`5x1_seed25_2symbol.txt`](small/5x1_seed25_2symbol.txt) |
| 5x+1 trajectory of 37 | Halts iff it reaches 1 | **BB(66)** | [`5x1_seed37_2symbol.txt`](small/5x1_seed37_2symbol.txt) |
| 5x+1 trajectory of 41 | Halts iff it reaches 1 | **BB(70)** | [`5x1_seed41_2symbol.txt`](small/5x1_seed41_2symbol.txt) |
| 5x+1 trajectory of 45 | Halts iff it reaches 1 | **BB(74)** | [`5x1_seed45_2symbol.txt`](small/5x1_seed45_2symbol.txt) |

* **Format:** the standard text format, started on a blank tape, with state names A…Z, AA, AB, …
  and `---` for an undefined (halting) transition.
* **5x+1 seeds:** the map is x → x/2 (x even), 5x+1 (x odd). The fate of these seeds is open:
  OEIS A267970 lists them and notes there is no known proof that 7, 9, 11, etc. do not eventually
  cycle. The Cryptids page already has seed 7 (BB(9)). The seeds here were chosen because their
  trajectories do not merge with 7's or with each other's within the first 600 steps. Seeds such as
  9, 11, 14 and 23 merge into 7's trajectory, so they are not separate problems. A seed that falls
  into one of the other known cycles (the ones through 13 and 17) never reaches 1, so it never halts.
* **Beeping machines** use the *beep-state* convention: the machine quasihalts iff the named beep
  state is visited only finitely often.
* **Proofs:** no Lean proofs are included yet.
* **Earlier material:** compiled machines, multi-symbol machines, and machines for other problems
  (factorial primes, solitary numbers, aliquot 276, three cubes 114, and others) were removed. They
  are still in the git history.
