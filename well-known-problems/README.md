# Cryptids for well-known open problems

These are 2-symbol Turing machines, mostly under 100 states (Artin and the solitary-number machines are slightly over), whose halting or beeping
behaviour is equivalent to a famous open problem. Millennium Prize problems are excluded, and so is
every problem already listed on the [bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids)
as of 2026-12-17. The 5x+1 machines are seeded versions of an existing cryptid (see below); the others are hand-designed. They live in [`small/`](small/), and their
source and tests are in `small/src/`.

| Problem | Behaviour | Machine | File |
|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(91)** | [`quasiperfect_2symbol.txt`](small/quasiperfect_2symbol.txt) |
| Is 10 solitary? | Halts iff some n ≠ 10 has σ(n)/n = 9/5 | **BB(111)** | [`solitary_10_2symbol.txt`](small/solitary_10_2symbol.txt) |
| Is 14 solitary? | Halts iff some n ≠ 14 has σ(n)/n = 12/7 | **BB(120)** | [`solitary_14_2symbol.txt`](small/solitary_14_2symbol.txt) |
| Is 15 solitary? | Halts iff some n ≠ 15 has σ(n)/n = 8/5 | **BB(115)** | [`solitary_15_2symbol.txt`](small/solitary_15_2symbol.txt) |
| Is 20 solitary? | Halts iff some n ≠ 20 has σ(n)/n = 21/10 | **BB(138)** | [`solitary_20_2symbol.txt`](small/solitary_20_2symbol.txt) |
| Odd almost perfect numbers | Halts iff some odd n > 1 has σ(n) = 2n − 1 | **BB(97)** | [`odd_almost_perfect_2symbol.txt`](small/odd_almost_perfect_2symbol.txt) |
| Landau's 4th problem (n²+1 primes) | Beeps once per n with n²+1 prime; beeps forever iff there are infinitely many | **BBB(85)**, beep state AE | [`landau_n2p1_2symbol.txt`](small/landau_n2p1_2symbol.txt) |
| Fibonacci primes | Beeps once per prime Fibonacci number; beeps forever iff there are infinitely many | **BBB(92)**, beep state AE | [`fibonacci_primes_2symbol.txt`](small/fibonacci_primes_2symbol.txt) |
| Factorial primes (n!+1) | Beeps once per n with n!+1 prime; beeps forever iff there are infinitely many | **BBB(99)**, beep state AE | [`factorial_primes_2symbol.txt`](small/factorial_primes_2symbol.txt) |
| Artin's primitive root conjecture (base 2) | Beeps once per prime with 2 as a primitive root; beeps forever iff there are infinitely many | **BBB(103)**, beep state CE | [`artin_base2_2symbol.txt`](small/artin_base2_2symbol.txt) |
| 5x+1 trajectory of 21 | Halts iff it reaches 1 | **BB(30)** | [`5x1_seed21_2symbol.txt`](small/5x1_seed21_2symbol.txt) |
| 5x+1 trajectory of 25 | Halts iff it reaches 1 | **BB(34)** | [`5x1_seed25_2symbol.txt`](small/5x1_seed25_2symbol.txt) |
| 5x+1 trajectory of 37 | Halts iff it reaches 1 | **BB(46)** | [`5x1_seed37_2symbol.txt`](small/5x1_seed37_2symbol.txt) |
| 5x+1 trajectory of 41 | Halts iff it reaches 1 | **BB(50)** | [`5x1_seed41_2symbol.txt`](small/5x1_seed41_2symbol.txt) |
| 5x+1 trajectory of 45 | Halts iff it reaches 1 | **BB(54)** | [`5x1_seed45_2symbol.txt`](small/5x1_seed45_2symbol.txt) |

* **Format:** the standard text format, started on a blank tape, with state names A…Z, AA, AB, …
  and `---` for an undefined (halting) transition.
* **Solitary numbers:** whether 10, 14, 15 and 20 have any "friend" (another n with the same
  abundancy σ(n)/n) is open. Each machine searches n ≥ N+1 for u·σ(n) = w·n, where σ(N)/N = w/u.
  No n < N has the same abundancy; the test checks this.
* **5x+1 seeds:** each machine is the Cryptids page's 5n+1 machine by Kevin Knight (Math Kook),
  BB(9) `1RB0LC_1LC---_0RH1LD_1LE1LC_1RE1RF_0LG0LF_0LE1LA_0RE0RI_0LA1RI`, which decides seed 7.
  Its 9 states are kept unchanged and only the start-up is replaced: s new states write s ones and
  hand over to the original state A on the second-to-last one. That is exactly the configuration
  the original reaches for seed 7 after 20 steps. A seed s therefore costs s + 9 states.
  The map is x → x/2 (x even), 5x+1 (x odd). The fate of these seeds is open:
  OEIS A267970 lists them and notes there is no known proof that 7, 9, 11, etc. do not eventually
  cycle. The Cryptids page already has seed 7 (BB(9)). The seeds here were chosen because their
  trajectories do not merge with 7's or with each other's within the first 600 steps. Seeds such as
  9, 11, 14 and 23 merge into 7's trajectory, so they are not separate problems. A seed that falls
  into one of the other known cycles (the ones through 13 and 17) never reaches 1, so it never halts.
* **Beeping machines** use the *beep-state* convention: the machine quasihalts iff the named beep
  state is visited only finitely often.
* **Proofs:** no Lean proofs are included yet.
* **Earlier material:** compiled machines, multi-symbol machines, and machines for other problems
  (aliquot 276, three cubes 114, and others) were removed. They
  are still in the git history.
