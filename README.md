# Millennium Prize machines

Machine encodings of four Millennium Prize problems (Hodge in two forms), in the spirit of the
Riemann-hypothesis and Goldbach machines used in Busy Beaver work. Each machine
runs forever in a prescribed way **iff** the corresponding conjecture is true.

| Problem | Statement class | Machine level | Encoded statement is true iff the machine ... |
|---|---|---|---|
| Poincaré | Π₁ | halting | never halts |
| Birch–Swinnerton-Dyer (full, over ℚ) | Π₂ | BBB (beeping) | beeps infinitely often |
| Hodge (varieties over ℚ̄) | Π₂ | BBB (beeping) | beeps infinitely often |
| **Hodge (full, all complex varieties)** | Π¹₁ | all-inputs halting | halts on **every** infinite input tape |
| Navier–Stokes (periodic, Clay B) | Π₃ | BBBB (cell-indexed beeping) | beeps at every tape cell only finitely often |

Yang–Mills existence and mass gap is not included (see [below](#yang-mills)).

These are **reference implementations**, not compiled state tables. Each
machine is a Python generator whose steps, beeps and halts follow the semantics
in [`millennium/runtime.py`](millennium/runtime.py). The control flow (the
quantifier structure and dovetailing) is complete for all four. Some
mathematical primitives are implemented exactly, some numerically, and some
not at all; the [status table](#primitive-status) lists which. A missing
primitive raises `PrimitiveUnavailable`, and the runner reports the machine as
`BLOCKED`. It never pretends the machine halted or beeped.

## Machine levels

A machine yields one event per step: an ordinary step, a beep (optionally with
a head position), or it returns (halts).

- **Halting (Π₁).** `pi1(instances, holds)` checks a decidable property of
  every instance and halts on the first failure.
- **BBB (Π₂).** Aaronson's beeping machines. `pi2(instances, witness)` searches
  for a witness for each instance in turn and beeps when it finds one. It beeps
  forever iff ∀x ∃y R(x, y). If some x has no witness, it *quasihalts* (beeps
  finitely often).
- **BBBB (Π₃).** A machine *2-quasihalts* if every tape cell is the head
  position at a beep only finitely often. That is a ∀c ∃N ∀t property of the
  run, so it sits at Π₃. `bbbb(inner)` turns beeping machines M₀, M₁, … into one
  machine that 2-quasihalts iff every Mₓ quasihalts. At stage s it runs each Mₓ
  a little and beeps at cell f(s), the least x that beeped. If every Mₓ beeps
  finitely often then f(s) → ∞. If some Mₓ beeps forever, cells 0…x are hit
  infinitely often. This acceptance condition is my own definition, one level
  above BBB. It is not a standard one.
- **All-inputs halting (Π¹₁).** The machine reads an infinite input tape. The
  statement is true iff it halts on *every* input, which means its computation
  tree is well founded. This is beyond every finite level of the arithmetic
  hierarchy. A single run can refute the statement (an input on which the
  machine does not halt) but can never confirm it. The natural Busy-Beaver-style
  score is the ordinal height of the computation tree, which is below ω₁^CK.

## The four machines

### Poincaré: [`millennium/poincare.py`](millennium/poincare.py) (Π₁)

The machine enumerates every gluing of n = 1, 2, … tetrahedra, paired with a
coset limit k. It halts iff some gluing is a closed 3-manifold whose π₁ is
certified trivial within k cosets but which is not S³. The pieces:

- Closed 3-manifolds are triangulable and triangulated homeomorphism equals PL
  homeomorphism (Moise), so finite gluings cover every case.
- Validity and closedness are decidable (Regina).
- Triviality of π₁ is Σ₁. The certificate is Todd–Coxeter coset enumeration of
  the trivial subgroup closing with one coset. That is sound, and it succeeds
  for some finite limit whenever π₁ is trivial. The implementation is
  [`todd_coxeter.py`](millennium/todd_coxeter.py), tested on A₅ and on the
  binary polyhedral groups.
- S³ recognition is decidable (Rubinstein–Thompson; Regina's `isSphere`).

Perelman's theorem implies the machine never halts. It is **fully runnable**,
with no missing primitives.

### Birch–Swinnerton-Dyer: [`millennium/bsd.py`](millennium/bsd.py) (Π₂)

This encodes the full conjecture over ℚ: rank = analytic rank, Sha is finite,
and the leading-coefficient formula holds. The argument that this is Π₂:

- rank ≥ n is Σ₁ (exhibit n independent points), and ord_{s=1} L ≥ n is Π₁
  (the first n derivatives at s = 1 are computable reals that vanish). Hence
  rank = analytic rank is Π₂.
- Given r, |Sha[m]| = |Sel_m| / (m^r · |E(ℚ)_tors[m]|), and m-Selmer groups are
  effectively computable.
- Sha is torsion, so finiteness plus the formula is equivalent to
  sup_m |Sha[m!]| = S_an, where
  S_an = L⁽ʳ⁾(1)/r! ÷ (Ω · Reg · ∏c_p / |tors|²).
  The "≤" part is Π₁ and the "≥ S_an − ε for all ε" part is Π₂. A bounded
  supremum of integers that equals S_an forces S_an to be an integer and Sha to
  have that order.
- A wrong guess of r is escaped by finding r + 1 independent points (Σ₁).

Four instance types are interleaved:

- **W1:** rank ≥ n ⇒ ord ≥ n. A failure **halts** the machine.
- **W2:** ord ≥ n ⇒ rank ≥ n.
- **S1** and **S2:** the two halves of the Sha formula.

A failure in W2, S1 or S2 makes the search run forever. Either way the machine
quasihalts iff BSD fails for some curve.

### Hodge: [`millennium/hodge.py`](millennium/hodge.py) (Π₂, over ℚ̄ only)

For a smooth projective X over ℚ̄ and α ∈ H^{2p}(X, ℚ):

- "α is not of type (p, p)" is Σ₁: some period integral against F^{n−p+1} is
  certified nonzero.
- "α is algebraic" is Σ₁: Hilbert schemes are defined over ℚ̄ and cycle classes
  are locally constant, so a witness can always be found over ℚ̄.

So the conjecture over ℚ̄ is ∀(X, p, α) ∃s[...], which is Π₂.

The full conjecture ranges over all complex varieties, which is uncountable. I
know of no unconditional reduction to ℚ̄; Voisin obtains one assuming Hodge
classes are absolute. A counterexample found by this machine is still a
counterexample to the full conjecture.

### Full Hodge: [`millennium/hodge_full.py`](millennium/hodge_full.py) (Π¹₁)

Here the complex variety is part of the input, so no reduction to ℚ̄ is
needed. The input tape holds:

- a header with ℙⁿ, the equation degrees, p, a margin δ, a rational base
  point c′ and the rational coordinates of α in H^{2p}(X_{c′}, ℚ);
- a Cauchy name of the complex coefficient vector c;
- a challenge function h.

For a fixed input:

- "the name is invalid, or [c′, c] comes within δ of the discriminant" is Σ₁.
  Every smooth c has some valid input describing it.
- α is transported from X_{c′} to X_c along the segment (Ehresmann).
- "α is not Hodge" is Σ₁ (a certified nonzero period).
- "α is algebraic" is Σ₂: ∃w ∀k Q(w, k). Witnesses are cycles with
  coefficients algebraic over ℚ(c). That suffices because the Hilbert-scheme
  fibre over c is a variety over ℚ(c).

Skolemising, ∃w ∀k Q(w, k) ⇔ ∀h ∃w Q(w, h(w)). So the full conjecture is
∀(input) ∃n R, a Π¹₁ sentence. The machine halts on an input iff that input
is not a counterexample.

Whether the full conjecture is actually *arithmetical* is open as far as I
know. It would follow from a reduction to ℚ̄. By Voisin's Proposition 0.5,
such a reduction holds for every Hodge class whose Hodge locus is defined over
ℚ̄, and the Hodge conjecture itself implies that all Hodge loci are. If that is
established independently, the full conjecture collapses to the Π₂ machine
above.

### Navier–Stokes: [`millennium/navier_stokes.py`](millennium/navier_stokes.py) (Π₃)

This is periodic global regularity with zero forcing, which is Clay
formulation (B).

- Tao ([arXiv:0710.1604](https://arxiv.org/abs/0710.1604)) proved it equivalent
  to: there is an F with ‖u(T)‖_{H¹} ≤ F(‖u₀‖_{H¹}) for every 0 < T ≤ 1 and every
  smooth solution.
- The data can be restricted to divergence-free trigonometric polynomials with
  rational coefficients. Their norm is computed exactly with an equivalent
  rational norm.
- For fixed data, a violation is Σ₁ via validated numerics.

That gives ∀A ∃F ∀(u₀, t)[...], which is Π₃. M_A starts at F = 1, scans for a
certified violation, and on finding one beeps, doubles F and rescans. It
quasihalts iff some F works for size A. `bbbb` combines the M_A.

## Primitive status

| Primitive | Status |
|---|---|
| Tetrahedral gluings, validity, homology, S³ recognition | exact (Regina) |
| Todd–Coxeter certificate | exact (this repo) |
| Elliptic curves, rational points, torsion, dependence relations | exact (PARI) |
| L-derivatives at s = 1, canonical heights, independence threshold, Ω∏c_p/\|tors\|² | **numeric**: high precision and recomputed at two precisions, but not interval-certified |
| Rigorous saturation index bound (needed when rank ≥ 1) | **unavailable**: needs a canonical-height lower bound (Cremona–Prickett–Siksek) |
| \|Sel_m\| for m ≥ 2 | **unavailable**: PARI has no general m-Selmer groups |
| Variety enumeration over ℚ̄, Betti numbers, certified periods, cycle classes | **unavailable** |
| Full Hodge: Cauchy-name check | exact (this repo) |
| Full Hodge: distance to the discriminant, transported periods, cycle witnesses over ℚ(c)‾ | **unavailable** |
| Rational divergence-free data and its exact norm | exact (this repo) |
| Rigorous (interval) Navier–Stokes integrator | **unavailable** |

Current behaviour when run:

- **Poincaré:** runs indefinitely.
- **BSD:** beeps through every instance that needs only the available
  primitives, and blocks at the first rank ≥ 1 Sha instance. With
  `--skip-unavailable` it skips such instances *without* beeping. That is a
  partial exploration, not the encoding.
- **Hodge and Navier–Stokes:** block at the first missing primitive.

Contributions that turn an unavailable primitive into an exact one are the
natural next steps.

## Usage

```bash
pip install -r requirements.txt
python run.py poincare --steps 20000
python run.py bsd --steps 5000 --skip-unavailable
python run.py hodge
python run.py hodge-full          # runs on one sample input tape
python run.py navier-stokes
python -m pytest -q
```

## Yang–Mills

Existence and mass gap asserts that a quantum field theory satisfying the
Wightman or Osterwalder–Schrader axioms *exists*. That is an existential claim
about analytic objects, and no reduction to arithmetic is known. Neither
halting, BBB nor BBBB machines can capture its truth. The only machine I can
give is proof search: enumerate ZFC proofs and halt on a proof of the
formalised statement. That encodes provability, not truth.

## Caveats

- **This is not a set of compiled state tables.** Compiling these programs to
  2-symbol Turing machines (Laconic-style) would give very large machines,
  because BSD and Hodge need certified arbitrary-precision analysis.
- **The numeric primitives are not proofs.** A halt or quasihalt observed while
  they are in use is a lead to verify, not a counterexample.
- **The Navier–Stokes reduction is a sketch.** The step from smooth data to
  rational trigonometric data relies on local H¹ well-posedness and continuity
  of the data-to-solution map. It should be written out in full before anyone
  relies on it.

## References

- S. Aaronson, *The Busy Beaver Frontier* (2020): beeping Busy Beavers.
- T. Tao, *A quantitative formulation of the global regularity problem for the
  periodic Navier–Stokes equation*, Dynamics of PDE 4 (2007).
- E. Moise, *Affine structures in 3-manifolds V*, Ann. Math. 56 (1952).
- A. Thompson, *Thin position and the recognition problem for S³*, Math. Res.
  Lett. 1 (1994).
- C. Voisin, *Hodge loci and absolute Hodge classes*, Compositio Math. 143 (2007).
- D. Holt, B. Eick, E. O'Brien, *Handbook of Computational Group Theory* (2005), §5.1.
- B. Burton, R. Budney, W. Pettersson et al., *Regina*; The PARI Group, *PARI/GP*.
