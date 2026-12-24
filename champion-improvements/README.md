# Champion improvements (Dec 2026)

Improvements to rows of the [bbchallenge Champions page](https://wiki.bbchallenge.org/wiki/Champions).
These results are not independently verified; please check them before posting to the wiki.

## 1. Strict improvements to listed 2-symbol lim(BMS) rows

The machines are unchanged. They are hzyhhzy's tables in
[busy-beaver-results/bb68/variants](https://github.com/hzyhhzy/busy-beaver-results/tree/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants)
(pinned commit `3594239`). Their proof for the diagonal-trade machines needs only

    H - 2 - t >= x + 2,   t = bitlen(x+1)

where H is the certified seed height (see that folder's README, "For the larger inputs…", and `forest_check` in its `verify.py`).
The published inputs x are round numbers below the maximum. [`scripts/bms_max_input.py`](scripts/bms_max_input.py)
recomputes H from the printer formulas, checks it against `certificates.json`, and returns the largest x that meets the
condition (x+1 fails).

| Row | Machine | Wiki bound | New bound |
|---|---|---|---|
| BB(79) | [BMS-79-x230.tm](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants/BMS-79-x230.tm) | F_L(230) | **F_L(233)** |
| BB(81) | [BMS-81-x3100.tm](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants/BMS-81-x3100.tm) | F_L(3100) | **F_L(3111)** |
| BB(83) | [BMS-83-x46000.tm](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants/BMS-83-x46000.tm) | F_L(46000) | **F_L(46641)** |
| BB(85) | [BMS-85-x1e15.tm](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants/BMS-85-x1e15.tm) | F_L(10^15) | **F_L(5559060566555496)** |
| BB(87) | [BMS-87-x1e600.tm](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb68/variants/BMS-87-x1e600.tm) | F_L(10^600) | **F_L(4^1032 - 1039)** ≈ F_L(2.12·10^621) |

L = lim(BMS). Padding with unreachable states carries these bounds to 80, 82, 84, 86 and 88–140.
To check with the authors' verifier, set the larger x in `certificates.json` (rename the file labels to match) and run `python -B variants/verify.py`.
I have not run it myself.

## 2. Wiki rows that the source repositories already beat (credit to the authors)

* **BB(20):** the wiki lists F_α(100) with α = ω^(ω^(ω²+1)+1). [bb20/README](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb20/README.md) proves > F_α(F_β(10↑↑9)) and sharpens it further.
* **BB(208):** the wiki lists F_{PTO(Z_ω)+1}(255). [bb208/README](https://github.com/hzyhhzy/busy-beaver-results/blob/35942391f7851d460f493f8730b5b4e7d8ca0319/bb208/README.md) and its Lean proof show the 255 iterations work from any start value in 8…2^2048,
  i.e. > F_{PTO(Z_ω)}^255(2^2048).

## 3. Rows improved through lower-symbol tables

A machine with fewer symbols is also a machine with more symbols, so BB(n,m) >= BB(n,m-1). That beats the best bound the m-symbol table implies for these unlisted rows.

| Rows | New bound from | Old implied bound |
|---|---|---|
| (20,3) | BB(20): F_{ω^(ω^(ω²+1)+1)}(100) | (13,3): f_{ω²}(f_{ω·2}(17)) |
| (21,3), (22,3) | BB(21): f_{ε0}²(10↑↑10↑↑8) | same |
| (23,3) | BB(23): f_{ε0+1}(f_{ε0}(4)) | same |
| (36,3)…(51,3) | BB(36)…BB(51) | (24,3): f_{φ(ω,0)}²(6) |
| (70,3)…(108,3) | BB(70)…: f_L(14) and up (and section 1's larger inputs) | (53,3): f_L(13) |
| (141,3)…, (141,4)… | BB(141): f_{L+1}(13) | (109,3) / (91,4) |
| (44,4), (47,4)…(90,4) | BB(44), BB(47)… | (40,4): f_{ψ0(Ω3)}(6) |
| (44,5), (47,5)… | same | (19,5) |
| (44,6), (47,6)… | same ordinal as (22,6), larger argument | (22,6) |
| (14,8)…(25,8) | (14,5), (15,5), (18,5), (19,5), (20,7), (25,7) | (8,8) |

## 4. Small strict bumps for blank rows

The old halt is redirected into new states that sweep over the nonzero cells, write 1 on the first blank, and halt.
This adds ≥1 step and exactly +1 nonzero per state ([`scripts/halt_sweep_bump.py`](scripts/halt_sweep_bump.py), tested on BB(4) and BB(2,4)).
The headline FGH bound does not change.

| Row | Machine |
|---|---|
| BB(9) | `0RB0RC_0LC1RI_0RD1RH_1RE1RC_1RF1RD_1RG0LF_1LH1LF_1RA0LG_1RZ1RI` |
| BB(10) | `0RB0RC_0LC1RI_0RD1RH_1RE1RC_1RF1RD_1RG0LF_1LH1LF_1RA0LG_1LJ1RI_1RZ1LJ` |
| BB(22) | `1LB1RV_1RC0RC_1LD1RB_0RE1RF_0RG1LH_0LI0LJ_0RK1RL_1LE0LE_1LA0LM_0LN1LF_0LD0RO_0RO0RB_0LB1RP_0LG0LQ_1RR0RR_0LS1RM_1RT1LN_1LP1RO_1LQ1LU_0LG1RG_1LS0LS_1RZ1RV` |

Still open: (5,9), (7,9) and (11,9).

## 5. Larger inputs for the proposed multicolor rows (hzyhhzy multicolor-e0)

The machines are unchanged; they are hzyhhzy's proposed updates in [multicolor-e0](https://github.com/hzyhhzy/busy-beaver-results/blob/444038aace8ad50e75fd4ed40e65d110322aedd8/multicolor-e0/README.md) (commit `444038a`).
Each proof grows the tape width with  W_p(h) = 2p − 30 + ⌈30·(5/4)^⌊(h−2p)/6⌋⌉  ([growth §2.1](https://github.com/hzyhhzy/busy-beaver-results/blob/444038aace8ad50e75fd4ed40e65d110322aedd8/multicolor-e0/growth.zh-CN.md)),
which needs only z = h − 2p ≥ 8. For Tri the formula is 3p + 63((7/6)^k − 1) with k = ⌊(h−3p)/9⌋. At the last amplification the authors
voluntarily cap k at 512 (Tri: 420); the text itself says "末次将指数向下截到 512". Dropping that cap only at the final step
gives a much wider tape. The simulation lemma (growth §2.2, h ≥ 32(t+2)(m+4)) then allows a far larger input t.
[`scripts/forest_uncap.py`](scripts/forest_uncap.py) recomputes every chain with exact integers. It reproduces all of the authors'
earlier k values (2, 3, 5, 10, 42; Tri 15, 64 / 16, 75) and changes only the last one.

| Row | Machine | Proposed bound | New bound |
|---|---|---|---|
| BB(12,3) | Tri12x3 | f_{ω^ω^ω^ω^ω^ω^ω^(ω²+1)}(10^24) | same index, **(10^9023)** |
| BB(13,3) | Tri13x3 | f_{ω^…^(ω+1)} (ten ω's)(10^24) | same index, **(10^49183)** |
| BB(7,4) | Carry7x4 | f_{ω↑↑20}(10^24) | **f_{ω↑↑20}(10^5693)** |
| BB(8,4) | Carry8x4 | f_{ω↑↑59}(10^24) | **f_{ω↑↑59}(10^5693)** |
| BB(4,7) | Forest4x7 | f_{ω↑↑5}(10^24) | **f_{ω↑↑5}(10^5694)** |
| BB(4,8) | Forest4x8 | f_{ω↑↑13}(10^24) | **f_{ω↑↑13}(10^5694)** |
| BB(4,9) | Forest4x9 | f_{ω↑↑20}(10^24) | **f_{ω↑↑20}(10^5693)** |
| BB(3,10) | Long3x10 | f_{ω↑↑23}(10^24) | **f_{ω↑↑23}(10^5693)** |

t is taken 3 below the lemma limit, so t and t−1 both qualify (the authors use both). For Tri I took m as the tree size plus 3.
These rest on the authors' unchecked proofs; only the final-step arithmetic is new.

## 5. Iterated lower bound for q(5)

[`q5-iterated/`](q5-iterated/) adds Lean files to [apgoucher/q5_bounds](https://github.com/apgoucher/q5_bounds).
That repository proves q(5) > W_T(f_ε₀(2^2046)) by using one reflection deduction for T = ZFC + a proper class of 2-superhuge cardinals.
These files use the same deduction repeatedly, as a closure property, to iterate it through a fast-growing hierarchy.

Let M(x) be the largest least witness of a bounded Σ₁ sentence with a T-proof of code at most x.
Let F₀(x) = max(x, M(x)) + 1 and F_{j+1}(x) = F_j^{x+1}(x). If q(5) exists, then

    F_{N₀}(N₀) + 2 < d₆₄ < q₁₃(17) < q₁₁(5) < q(5),   N₀ = 2^2^2^f_ε₀(2^2046).

In the standard fast-growing hierarchy this gives **q(5) > f_ω(N₀)** (with ω[n] = n), which drops M and is much weaker.
Informally the bound is about f_{PTO(T)+ω}(N₀), but no notation reaches PTO(T).

Lean status: `q5_iterated_of` and `q5_fgh_of` build and use only `propext`, `Classical.choice` and `Quot.sound`.
They hold for any reflection deduction of the size of Goucher's `bounded_reflection`.
`Final.lean`, which plugs in `bounded_reflection` itself, needs the full repository build, and I have not run it.
