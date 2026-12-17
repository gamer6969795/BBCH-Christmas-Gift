# Cryptids for well-known open problems

Turing machines whose halting (or beeping) behaviour is equivalent to a famous open
problem. Millennium Prize problems are excluded, and so is every problem already listed on the
[bbchallenge Cryptids page](https://wiki.bbchallenge.org/wiki/Cryptids) as of 2026-12-16
(Goldbach, Andrica, Lehmer, Agoh–Giuga, Carmichael totient, 2nd Hardy–Littlewood,
Firoozbakht, Wall–Sun–Sun, Sophie Germain, twin primes, Gilbreath, Erdős–Straus, Beal, …).

## Best machine for each problem

| Problem | Behaviour | Smallest 2-symbol | Smallest overall | Files |
|---|---|---|---|---|
| Quasiperfect numbers | Halts iff some n has σ(n) = 2n + 1 | **BB(91)**, hand-designed | **BB(24,9)**, hand-designed | `small/quasiperfect_2symbol.txt`, `small/quasiperfect.txt` |
| Is 10 solitary? | Halts iff some n ≠ 10 has σ(n)/n = 9/5 | – | **BB(36,13)** | `small/solitary_10.csv` |
| Is 14 solitary? | Halts iff some n ≠ 14 has σ(n)/n = 12/7 | – | **BB(42,15)** | `small/solitary_14.csv` |
| Is 15 solitary? | Halts iff some n ≠ 15 has σ(n)/n = 8/5 | – | **BB(41,11)** | `small/solitary_15.csv` |
| Is 20 solitary? | Halts iff some n ≠ 20 has σ(n)/n = 21/10 | – | **BB(51,27)** | `small/solitary_20.csv` |
| Landau's 4th problem (n²+1 primes) | Beeps once per prime n²+1 | **BBB(85)**, hand-designed (beep state AE) | **BBB(22,8)**, hand-designed | `small/landau_n2p1_2symbol.txt`, `small/landau_n2p1.txt` |
| Fibonacci primes | Beeps once per prime Fibonacci number | – | **BBB(21,9)**, hand-designed | `small/fibonacci_primes.txt` |
| Factorial primes (n!+1) | Beeps once per prime n!+1 | – | **BBB(25,12)**, hand-designed | `small/factorial_primes.csv` |
| Catalan–Dickson for 276 | Halts iff the aliquot sequence of 276 is bounded | BB(2620), compiled | BB(199,30), compiled | `machines/aliquot_276.txt`, `multisymbol/aliquot_276.csv` |
| Sum of three cubes: 114 | Halts iff 114 = x³+y³+z³ for some integers | BB(3135), compiled | BB(238,32), compiled | `machines/three_cubes_114.txt`, `multisymbol/` |
| Magic square of squares | Halts iff a 3×3 magic square of 9 distinct positive squares exists | BB(3306), compiled | BB(289,26), compiled | `machines/`, `multisymbol/` |
| Frankl union-closed sets | Halts iff a counterexample family exists | BB(7113), compiled | – | `machines/union_closed_sets.txt` |
| Erdős–Gyárfás | Halts iff some graph with min degree ≥ 3 has no cycle of power-of-2 length | BB(10625), compiled | – | `machines/erdos_gyarfas.txt` |

* **Hand-designed** machines were built directly on the tape and are genuinely small.
* **Compiled** machines are generous upper bounds produced automatically. Multi-symbol compiled
  versions of union-closed (BB(422,60)) and Erdős–Gyárfás (BB(608,76)) also exist in `multisymbol/`,
  but they are larger than the 2-symbol ones by table size, so they are not listed as smallest.
* Beeping machines use the *beep-state* convention: the machine quasihalts iff the named beep state is
  visited only finitely often. The beep state is named in each folder's README or `summary.json`.
* Not included: the 86 conjecture (zero-free powers of 2). The Cryptids page already has it as
  "Zero-free powers of two (Guy's F24)", BB(44).
* No Lean proofs are included yet.

## Folders

| Folder | Contents |
|---|---|
| [`small/`](small/) | Hand-designed machines, with source and tests in `small/src/` |
| [`machines/`](machines/) | 2-symbol compiled machines (`.txt` standard format and `.csv`) |
| [`multisymbol/`](multisymbol/) | Multi-symbol compiled machines (`.csv`) |
| [`toolchain/`](toolchain/) | Compilers, simulator, problem programs, tests and logs |

## File formats

* `.txt` files use the standard text format, with state names A…Z, AA, AB, … and `---` for an
  undefined (halting) transition. Symbols are written as single digits, so `.txt` is only provided for
  machines with at most 10 symbols.
* `.csv` files list one transition per row: state, read, write, move, next, with numbered symbols.

## How the compiled machines are built

`problem program (macro IR) → Minsky counter machine → 2-symbol TM → state minimisation`

* `toolchain/problems.py` has the source program for each cryptid, including the exact search
  order and the reduction argument in its docstring (e.g. magic squares use the Lucas
  parametrisation with a > b > 0, a ≠ 2b, a + b < e = m²).
* `toolchain/cm.py`: the macro IR and its expansion into counter-machine instructions.
* `toolchain/tm.py`: the counter-machine → TM compiler. Counters are unary blocks `1^(c+1)`
  separated by single 0s; INC/DEC shift the tail of the tape. Equivalent states are then merged.
* `toolchain/sim.c`: a fast TM simulator.

## Verification of the compiled machines (`toolchain/test_log.txt`)

The hand-designed machines have their own verification notes in [`small/README.md`](small/README.md).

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
