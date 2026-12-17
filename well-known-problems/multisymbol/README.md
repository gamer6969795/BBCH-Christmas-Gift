# Multi-symbol compiled cryptids

These are the same seven programs as in `../machines/`, compiled straight from the macro IR to a
multi-symbol TM (`toolchain/mtm.py`), with no counter-machine stage in between.

| Problem | Multi-symbol | 2-symbol compiled |
|---|---|---|
| Catalan–Dickson conjecture for 276 | **BB(199,30)** | BB(2620) |
| Sum of three cubes: 114 | **BB(238,32)** | BB(3135) |
| Magic square of squares (Gardner/LaBar) | **BB(289,26)** | BB(3306) |
| Frankl union-closed sets conjecture | **BB(422,60)** | BB(7113) |
| Quasiperfect numbers | **BB(87,22)** | BB(1106) |
| Erdős–Gyárfás conjecture | **BB(608,76)** | BB(10625) |
| Landau's 4th problem (n² + 1 primes) | **BBB(67,18), beep state AM** | BBB(709) (beep state MA) |

**Trade-off:** these have far fewer states but many more symbols. Table size (states × symbols)
shrinks only about 2–4× for most of them, and union-closed and Erdős–Gyárfás actually get bigger by
that measure. The hand-designed machines in `../small/` are much smaller still (quasiperfect: BB(24,9)).

## Encoding

* Each counter r is the number of cells holding symbol r, in any order.
* Cell 0 holds a permanent tombstone `~`, and data cells sit contiguously to its right.
* INC appends a cell at the right end. DEC turns one r-cell into a tombstone.
* Each macro (copy, add, sub, compare, multiply, divmod) is a zig-zag using a marked copy `r'` of
  the symbol, and costs only 3–12 states.
* Every instruction starts at cell 0.

Each `.csv` lists state, read, write, move, next with numbered symbols; `summary.json` maps each
symbol number to its register.

## Verification (`toolchain/test_mtm.py`, `toolchain/lockstep_mtm.py`, `toolchain/mtm_lockstep.log`)

* **Altered instances run to halt** and match the IR interpreter and the expected witness:
  aliquot from 12, 6 and 25; three cubes for k = 3, 6 and 9; magic squares with only two square
  conditions; union-closed with a strict threshold; σ(n) = 2n and σ(n) = 2n+4; Erdős–Gyárfás with
  cycles of length 8 or more (halts at K₄); Landau up to n = 12 (5 beeps).
* **Every real machine is run in lockstep against the IR interpreter** for 2×10⁶ TM steps, with the
  symbol counts checked against the registers at every instruction boundary.
* **The minimised machine matches the unminimised one** step for step for 2×10⁵ steps.
