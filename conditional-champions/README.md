# Conditional champions

New conditional champions that beat or extend the ones on the
[bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions#Conditional_Champions).
Each one halts only if an axiom beyond ZFC holds, so each is a cryptid in its own right. The wiki's
own machines are not copied here. The tables below link to the wiki for them.

## New: BB(46) > q^(q^(q(5))(5))(5) ([`nested-q/`](nested-q/))

This is a real improvement in the 2-symbol Laver row. It takes BB(37)'s machine and adds a second
nested counter, giving `for p = 4, 6, …: k₁ = 2·max(1,D(p)); k₂ = 2·max(1,D(k₁)); halt if D(k₂) ≥ 2`.
BB(37)'s first-success lemma, applied three times, shows that the first halting trial is
p = 2^e₂ − 2, where e₂ > q^(e₁)(5) and e₁ is BB(37)'s whole bound. Only BB(37)'s preparation and
trim windows change, and the machine has 46 states. The README there gives the arm accounting, the
injected checks and a blank replay of 15 trials over 2.2 billion steps.

## New: 3-state conditional champions ([`three-state/`](three-state/))

The wiki has no conditional champions with 3 states. Every machine in this folder is a 3-state
machine with many symbols. Each one simulates one of the wiki's conditional champions, so it halts exactly when
that champion halts, and under the same assumption. It never takes fewer steps than its source, so
the source's runtime bound carries over.

The construction is Shannon-style (`src/three_state.py`). State A executes one simulated step.
B and C carry the head right and left. The simulated state is passed to the neighbouring cell in
unary by bouncing between the two cells, and both cells count. The source's states are relabelled
to keep the sender's counters short, which cuts the symbol count. A source machine with n states
and m symbols needs about m + m·n + Σ_w (largest label written together with w) symbols.

A row is listed only if it beats every smaller row with the same kind of assumption. Each of these
bounds also exceeds every unconditional lower bound known for 3-state machines with that many
symbols, so each is a new champion row for its domain.

| Domain | File | Simulates | Runtime (inherited) | Assumption |
|---|---|---|---|---|
| BB(3,75) | [bb3x75_q5](three-state/bb3x75_q5.txt) | BB(10,4) q(5) machine | > q(5) | 4-huge |
| BB(3,94) | [bb3x94_q5](three-state/bb3x94_q5.txt) | BB(24) | > 2^(2^q(5)) | 4-huge |
| BB(3,96) | [bb3x96_q17](three-state/bb3x96_q17.txt) | BB(26) | > q_17(5) > q(q(q(16))) | 7-huge |
| BB(3,102) | [bb3x102_laver](three-state/bb3x102_laver.txt) | BB(27) | > q^5(5) | 8-huge |
| BB(3,109) | [bb3x109_laver](three-state/bb3x109_laver.txt) | BB(29) | > q^13(5) | 16-huge |
| BB(3,114) | [bb3x114_laver](three-state/bb3x114_laver.txt) | BB(30) | > q^29(5) | 32-huge |
| BB(3,126) | [bb3x126_laver](three-state/bb3x126_laver.txt) | BB(34) | > q^125(5) | 128-huge |
| BB(3,138) | [bb3x138_laver](three-state/bb3x138_laver.txt) | BB(37) | > q^(q(5))(5) | n-huge |
| BB(3,189) | [bb3x189_lty](three-state/bb3x189_lty.txt) | BB(20,5) | > F_1(2)^3/4 > f_{ε_{Λ+1}}(6) | I2 |
| BB(3,1275) | [bb3x1275_zfc](three-state/bb3x1275_zfc.txt) | BB(358) | > D_ZFC^(2↑↑2^(2^44))(0) | 1-Con(ZFC) |
| BB(3,2232) | [bb3x2232_reinhardt](three-state/bb3x2232_reinhardt.txt) | BB(613) | > D_{ZF(j)+Reinhardt}^(2^65536)(0) | 1-Con(ZF(j)+Reinhardt) |
| BB(3,3056) | [bb3x3056_berkeley](three-state/bb3x3056_berkeley.txt) | BB(840) | > D_{ZF+Berkeley}^(2^65536)(0) | 1-Con(ZF+Berkeley) |
| BB(3,3164) | [bb3x3164_lcb](three-state/bb3x3164_lcb.txt) | BB(874) | > D_{ZF+LCB}^(2^65536)(0) | 1-Con(ZF+LCB) |
| BB(3,3321) | [bb3x3321_hlcb](three-state/bb3x3321_hlcb.txt) | BB(919) | > D_{ZF+limit HLCB}^(2^65536)(0) | 1-Con(ZF+limit HLCB) |

The BB(3,189) row uses I2, while the rows above it use n-huge, and nobody has established how
`F_1(2)` compares with `q^(q(5))(5)`. The ZF rows rest on assumptions of a different kind
from the Laver rows, just as the two subsections on the wiki do. I left out the compilations of
BB(15,3) (needs 81 symbols, dominated by BB(3,75)) and of BB(88), BB(35,3) and BB(27,4), which
are dominated by BB(3,189).

The tables use a numbered format, because they have more than 10 symbols. Each row holds a state
(1 = A is the start) followed by one entry per symbol: `<write><L/R><next state>`, where next state
0 means halt and `---` marks an arm that is never used. Every machine was co-simulated in lockstep
with its source for 100,000 source steps. At every simulated step the two machines had the same
state, symbol and head position, and every 5,000 steps the decoded tapes matched. This reached
about 98 million compiled steps for the largest machine. `python3 src/three_state.py SOURCE OUT
[steps]` recompiles a machine from its wiki source (in standard text format) and repeats the check.

These rows add new domains. The wiki's existing rows have not been improved.
