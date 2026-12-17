# Cryptids for well-known open problems

Turing machines whose halting (or beeping) behaviour is equivalent to a famous open
problem. Millennium Prize problems are excluded, and so is every problem already listed on the
[bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids) as of 2026-12-16
(Goldbach, Andrica, Lehmer, Agoh–Giuga, Carmichael totient, 2nd Hardy–Littlewood,
Firoozbakht, Wall–Sun–Sun, Sophie Germain, twin primes, Gilbreath, Erdős–Straus, Beal, …).

| Problem | Behaviour | Domain | Machine |
|---|---|---|---|
| Catalan–Dickson conjecture for 276 | Halts iff the aliquot sequence of 276 is bounded (reaches 1 or becomes periodic). | BB(2620) | [`aliquot_276.txt`](machines/aliquot_276.txt) |
| Sum of three cubes: 114 | Halts iff 114 = x³ + y³ + z³ for some integers x, y, z. | BB(3135) | [`three_cubes_114.txt`](machines/three_cubes_114.txt) |
| Magic square of squares (Gardner/LaBar) | Halts iff a 3×3 magic square of nine distinct positive perfect squares exists. | BB(3306) | [`magic_square_of_squares.txt`](machines/magic_square_of_squares.txt) |
| Frankl union-closed sets conjecture | Halts iff some finite union-closed family (≠ ∅, {∅}) has no element in at least half its sets. | BB(7113) | [`union_closed_sets.txt`](machines/union_closed_sets.txt) |
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1. | BB(1106) | [`quasiperfect.txt`](machines/quasiperfect.txt) |
| Erdős–Gyárfás conjecture | Halts iff some finite graph with minimum degree ≥ 3 has no cycle of power-of-2 length. | BB(10625) | [`erdos_gyarfas.txt`](machines/erdos_gyarfas.txt) |
| Landau's 4th problem (n² + 1 primes) | Beep state is entered once per n with n² + 1 prime; beeps forever iff infinitely many such primes. | BBB(709) (beep state MA) | [`landau_n2p1_bbb.txt`](machines/landau_n2p1_bbb.txt) |

All machines are 2-symbol, 1-tape TMs started on a blank tape. They are written in the standard text
format, with state names A…Z, AA, AB, … (bijective base 26), and `---` for an undefined (halting)
transition. Each `.csv` gives the same table as rows: state, read, write, move, next.
The Landau machine follows the *beep state* convention: it quasihalts iff the named beep state is
visited only finitely often.

**Multi-symbol versions** of all seven (much fewer states, many more symbols) are in [`multisymbol/`](multisymbol/).

**Hand-designed small versions** of some of these (and a new Fibonacci-primes machine) are in [`small/`](small/): quasiperfect BB(24,9), Landau BBB(22,8), Fibonacci primes BBB(21,9), factorial primes BBB(25,12), and "is N solitary?" for N = 10, 14, 15, 20 (BB(36–51)). All are under 100 states.

The machines in the table above are **compiled** machines, so their sizes are generous upper bounds, not hand-optimised records.
No Lean proofs are included yet.

## How they are built

`problem program (macro IR) → Minsky counter machine → 2-symbol TM → state minimisation`

* `toolchain/problems.py` has the source program for each cryptid, including the exact search
  order and the reduction argument in its docstring (e.g. magic squares use the Lucas
  parametrisation with a > b > 0, a ≠ 2b, a + b < e = m²).
* `toolchain/cm.py`: the macro IR and its expansion into counter-machine instructions.
* `toolchain/tm.py`: the counter-machine → TM compiler. Counters are unary blocks `1^(c+1)`
  separated by single 0s; INC/DEC shift the tail of the tape. Equivalent states are then merged.
* `toolchain/sim.c`: a fast TM simulator.

## Verification (`toolchain/test_log.txt`)

1. **Building blocks:** 1,441 random checks of every counter-machine expansion against its
   semantics, and 150 random programs co-simulated as counter machine and as compiled TM.
2. **Program logic:** each cryptid is also built in mutated forms whose first witness is known, and
   each mutation halts at exactly the witness a separate brute-force reference finds. Examples:
   three cubes for k = 3, 6, 29, …; union-closed with stricter thresholds; σ(n) = 2n + c;
   Erdős–Gyárfás restricted to cycles of length 8, 16, … (halts at K₄); aliquot from 12, 30, 220, ….
   The real versions run without halting over the tested range.
3. **Compilation:** every real TM is run in lockstep with its counter machine for the first 10⁴
   counter-machine steps, and the tape is checked against the registers after every instruction.
   The minimised TM is checked against the unminimised one step for step (2×10⁵ steps).
   Cheap mutated instances are also run to halt as full TMs.

Reproduce with `gcc -O2 -o sim sim.c && python3 test_toolchain.py && python3 test_problems.py`
(run from `toolchain/`), and regenerate the machines with `python3 export.py`.
