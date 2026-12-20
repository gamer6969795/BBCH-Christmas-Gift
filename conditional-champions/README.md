# Conditional champions

These are the conditional champions from the
[bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions#Conditional_Champions)
(snapshot of 17 Dec 2026). Each one halts only if an extra axiom beyond ZFC holds. If it halts, it
beats the ordinary champion for its domain. Because each one depends on an open question, these
machines are cryptids in their own right.

Every file holds one machine in standard text format, starting in state A. Below each machine is a
header that gives the bound, the assumption, who found it and the original source. For machines with more than 52
states, states after `z` are written `[n]` with a 0-based index. `---` marks a halting arm or an
unused arm. For machines with fewer than 26 states, `Z` is used for halting, as on the wiki.

None of these have been independently verified. The bounds are the authors' claims as the wiki
lists them.

## Laver tables and extensions ([`laver-tables/`](laver-tables/))

`q(n)` is the least `k` such that row 1 of the Laver table of order `2^k` has period `2^n`, and
`q_m(n)` is the same for row `m`. `q` is provably total in ZFC + n-huge but not known to be total in ZFC.
The machines for `q(5)` halt if and only if `q(5)` exists. `F_1` comes from Laver table yarn (LTY).

| Domain | File | Runtime (claimed) | Sufficient axiom | Found by |
|---|---|---|---|---|
| BB(24) | [bb24_q5](laver-tables/bb24_q5.txt) | > 2^(2^q(5)) > f_{lim(BMS)+ω+1}(3) | 4-huge | Adam P. Goucher & GPT Astra |
| BB(26) | [bb26_q17](laver-tables/bb26_q17.txt) | > q_17(5) > q(q(q(16))) | 7-huge | hzyhhzy & GPT Astra |
| BB(27) | [bb27_laver](laver-tables/bb27_laver.txt) | > q^5(5) | 8-huge | hzyhhzy & GPT Astra |
| BB(29) | [bb29_laver](laver-tables/bb29_laver.txt) | > q^13(5) | 16-huge | hzyhhzy & GPT Astra |
| BB(30) | [bb30_laver](laver-tables/bb30_laver.txt) | > q^29(5) | 32-huge | hzyhhzy & GPT Astra |
| BB(34) | [bb34_laver](laver-tables/bb34_laver.txt) | > q^125(5) | 128-huge | hzyhhzy & GPT Astra |
| BB(37) | [bb37_laver](laver-tables/bb37_laver.txt) | > q^(q(5))(5) | n-huge | hzyhhzy & GPT Astra |
| BB(88) | [bb88_lty](laver-tables/bb88_lty.txt) | > F_1(2)+2 > f_{ε_{Λ+1}}(6) | I2 | maxilism |
| BB(15,3) | [bb15x3_q5](laver-tables/bb15x3_q5.txt) | > q(5) | 4-huge | hzyhhzy & GPT Astra |
| BB(35,3) | [bb35x3_lty](laver-tables/bb35x3_lty.txt) | > F_1(2)^3/4 > f_{ε_{Λ+1}}(6) | I2 | maxilism |
| BB(10,4) | [bb10x4_q5](laver-tables/bb10x4_q5.txt) | > q(5) | 4-huge | hzyhhzy & GPT Astra |
| BB(27,4) | [bb27x4_lty](laver-tables/bb27x4_lty.txt) | > F_1(2)^3/4 > f_{ε_{Λ+1}}(6) | I2 | maxilism |
| BB(20,5) | [bb20x5_lty](laver-tables/bb20x5_lty.txt) | > F_1(2)^3/4 > f_{ε_{Λ+1}}(6) | I2 | maxilism |

## Extensions of ZF ([`extensions-of-zf/`](extensions-of-zf/))

Each of these machines halts if the named theory is arithmetically 1-consistent (Σ⁰₁-sound).

| Domain | File | Runtime (claimed) | Assumption | Found by |
|---|---|---|---|---|
| BB(358) | [bb358_zfc](extensions-of-zf/bb358_zfc.txt) | > D_ZFC^(2↑↑2^(2^44))(0) | 1-Con(ZFC) | maxilism |
| BB(613) | [bb613_reinhardt](extensions-of-zf/bb613_reinhardt.txt) | > D_{ZF(j)+Reinhardt}^(2^65536)(0) | 1-Con(ZF(j)+Reinhardt), no DC | maxilism |
| BB(840) | [bb840_berkeley](extensions-of-zf/bb840_berkeley.txt) | > D_{ZF+Berkeley}^(2^65536)(0) | 1-Con(ZF+Berkeley) | maxilism |
| BB(874) | [bb874_lcb](extensions-of-zf/bb874_lcb.txt) | > D_{ZF+LCB}^(2^65536)(0) | 1-Con(ZF+LCB) | maxilism |
| BB(919) | [bb919_hlcb](extensions-of-zf/bb919_hlcb.txt) | > D_{ZF+limit HLCB}^(2^65536)(0) | 1-Con(ZF+limit HLCB) | maxilism |

The wiki also lists BB(1216), BB(1391) and BB(1435) by 67 (f_PTO of ZF+Berkeley, ZF+LCB and
ZF+limit HLCB at 2↑↑↑5). It gives no machine for these, and they were announced only on Discord,
so they are not included here.

The 840, 874 and 919 tables came from maxilism's JSON files. Their many `---` arms are read-1
transitions that the machine never uses. Each of those machines has one real halt.

## New: BB(46) > q^(q^(q(5))(5))(5) ([`nested-q/`](nested-q/))

This is a real improvement in the 2-symbol Laver row. It takes BB(37)'s machine and adds a second
nested counter, giving `for p = 4, 6, …: k₁ = 2·max(1,D(p)); k₂ = 2·max(1,D(k₁)); halt if D(k₂) ≥ 2`.
BB(37)'s first-success lemma, applied three times, shows that the first halting trial is
p = 2^e₂ − 2, where e₂ > q^(e₁)(5) and e₁ is BB(37)'s whole bound. Only BB(37)'s preparation and
trim windows change, and the machine has 46 states. The README there gives the arm accounting, the
injected checks and a blank replay of 15 trials over 2.2 billion steps.

## New: 3-state conditional champions ([`three-state/`](three-state/))

The wiki has no conditional champions with 3 states. Every machine in this folder is a 3-state
machine with many symbols. Each one simulates one of the champions above, so it halts exactly when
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
[steps]` recompiles a machine and repeats the check.

These rows add new domains. The existing rows above have not been improved.

## Checking

`python3 src/check.py [steps]` parses every machine, prints its size and halting arms, and runs it
directly from a blank tape. All 18 machines were still running after 200,000 steps. The 2-symbol
`q(5)` and `q(5)`-iterate tables were converted from hzyhhzy's numbered format, and the BB(15,3) and
BB(10,4) conversions match the wiki's strings character for character.
