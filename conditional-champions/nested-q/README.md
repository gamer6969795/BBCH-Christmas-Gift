# BB(46) > q^(q^(q(5))(5))(5): BB(37) with a second nested counter

**Claim (conditional on q being total, e.g. ZFC + n-huge for all n, the same assumption as the
wiki's BB(37) row).** The 46-state, 2-symbol machine [`bb46_nested_q.txt`](bb46_nested_q.txt) halts.
Put Q = q(5), d₁ = 2^(Q−1) − 1, e₁ = q^(2^d₁ − 3)(5), d₂ = 2^(e₁−1) − 1 and e₂ = q^(2^d₂ − 3)(5).
The machine halts on trial p = 2^e₂ − 2, with a spare run of length p − 1 still on the tape, so

    BB(46) > 2^e₂ − 3 > e₂ > q^(e₁)(5) > q^(q^(Q)(5))(5) = q^(q^(q(5))(5))(5).

BB(37) reaches only e₁ > q^(q(5))(5). This machine iterates q from 5 more than BB(37)'s whole bound
many times, and it uses 9 more states. Below BB(88) the wiki lists no conditional champion between
BB(37) and BB(88), and the 34+n family gives only q^(1,048,573)(5) at 47 states.

The machine was built by Claude from the BB(37) machine of hzyhhzy and GPT Astra.
It has not been independently verified.

## The algorithm

BB(37) runs `for p = 4, 6, 8, …: k = 2·max(1, D(p)); halt if D(k) ≥ 2`, where D(x) counts the
consecutive positive results of the Laver-table squaring T starting from x. This machine adds one
more level:

    for p = 4, 6, 8, …:
        k₁ = 2·max(1, D(p))
        k₂ = 2·max(1, D(k₁))
        halt if D(k₂) ≥ 2

**Why it halts exactly at p = 2^e₂ − 2.** BB(37)'s README proves lemma (1): if E_(2^a) exists and
V = 2^(E_(2^a)), then V − 2 is the least even p ≥ 2 with D(p) ≥ a, and D(V − 2) = a exactly. Here
E₀ = 1, E_(s+1) = q(E_s), so E_(2^a) = q^(2^a − 3)(5) for a ≥ 2. Apply it three times:

* a = 2: the least even k with D(k) ≥ 2 is k* = 2^Q − 2 = 2d₁, and D(k*) = 2.
* a = d₁: the least even k with D(k) ≥ d₁ is m₁ = 2^e₁ − 2 = 2d₂, and D(m₁) = d₁.
* a = d₂: the least even p with D(p) ≥ d₂ is m₂ = 2^e₂ − 2, and D(m₂) = d₂.

For even p < m₂ we have D(p) < d₂, so k₁ < 2d₂ = m₁. Then D(k₁) < d₁, so k₂ < 2d₁ = k*, and so
D(k₂) < 2: the trial fails. At p = m₂ these become equalities, k₁ = m₁ and k₂ = k*, and D(k*) = 2,
so the machine halts. As in BB(37), no monotonicity of D is needed. Only the exact values at the
three thresholds are used.

## The tape and what changed

At the start of a trial the tape is

    1^p 0^4 1^2 0^4 1^2 0^4 1^(p−1)        (active, counter₁, counter₂, odd spare)

This uses BB(37)'s parity controller unchanged. After two positive squares the controller looks at
the next run: if it is even (a counter), it increments that run by two; if it is odd (the spare), it
halts. A zero result pops through empty fields to the next non-empty run. So the active run feeds
counter₁, counter₁ feeds counter₂, and counter₂ is tested against the odd spare. A failure in the
last level pops to the spare and starts the next trial with p + 2.

Only two of BB(37)'s fixed windows change. They are entered through two arms that BB(37) uses only
for trial preparation: state 37 on 0, and state 12 on 1 (its K₁₅ arm).

| Window | BB(37) | This machine |
|---|---|---|
| Preparation (state 2 on blanks) | `00000000` → `11111010`, enter 6 at offset 4 | `00000000000` → `11111111010`, enter 6 at offset 7 |
| Trim (state 10 at the left separator) | `11110110111` → `00000110000` | `11111110110111111` → `00000110000110000` |

The source of the seeded copy grows from b + 5 to b + 8, so the copier yields (b + 9, 2, b + 8). The
trim leaves active p = b + 3, counter₁ = 2, counter₂ = 2 and spare b + 2 = p − 1, with four zeros in
every gap. The relation p' = p + 2 between trials is unchanged.

New states 38–46: 38–40 write the three extra preparation ones on 0, and zero cells of the right
copy on 1. 41–46 lay out the second `11` and return left. The trim ends through BB(37)'s own erase
chain 22 → 23 → 26 → 5 → 6. The new trim no longer uses BB(37)'s arm for state 21 on 1, so state 21
also takes over the last new state's job. The arms 22 on 0, 23 on 0 and the 0-arms of 41, 42 and 44
are never used.

## Verification

* **Every arm accounted for.** BB(37)'s `check_interfaces` passes with the two new windows put in
  place of the old ones: the core evaluator, the sweep rules and the 11 local windows cover every
  arm, apart from the dead arms listed above.
* **Injected cases.** `verify46.py` (run it with hzyhhzy's BB(37) `verify.py` as the second
  argument) checks 2,470 finite Laver squaring identities and 21 injected preparations. It also
  checks 30 increment cases with a further counter and spare behind, 30 odd-spare halts and 3
  final-square handoffs.
* **Blank-tape model replay.** For trials p = 4 to 16, every square, both counter pops and each
  retry reach the exact tape predicted by the Laver-table model.
* **Long blank run.** `blank_replay.c` runs from blank for about 2.2 billion steps. All 15 trials,
  p = 4 to 32, start in exactly the layout above with nothing else on the tape. Their entry steps
  agree with the Python replay.

The increment branch (D ≥ 2) and the halting branch first happen at p ≈ 2^Q, far beyond any
simulation. As for BB(37), they are covered by the injected local windows together with the proof
above.

## Extending further

Each further counter adds `0^4 1^2` to the trim and three more preparation ones. A third counter
would give q iterated q^(q^(q(5))(5))(5) times, at an estimated 55 states.
