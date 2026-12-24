# Iterating the q(5) lower bound

Lean files that extend [apgoucher/q5_bounds](https://github.com/apgoucher/q5_bounds)
(commit `7ec8857`). Copy the `Q5Bounds` folder here into the root of a q5_bounds checkout.
None of the repository's own files are changed.

`Q5Bounds.Q5.Lower.bounded_reflection` is used once in the main theorem. Here it is
used as a closure property of the guarded numbers and iterated through a
fast-growing hierarchy.

**Definitions.** T is ZFC with a proper class of 2-superhuge cardinals.
`M x` is the largest least witness of a bounded Σ₁ sentence with a T-proof whose
code is at most `x` (zero if there is none). Then

* `F 0 x = max(x, M x) + 1`
* `F (j+1) x = (F j)^[x+1] x`
* `N₀ = expand symbolLimit = 2^2^2^max(2^257, f_ε₀(2^2046))`

**Theorem** (`Q5Bounds.q5_iterated_chain`, in `Final.lean`). If q(5) exists, then

    F N₀ N₀ + 2 < d₆₄ < q₁₃(17) < q₁₁(5) < q(5).

`F N₀ N₀ ≥ F_ω(N₀)`, where `F_ω(x) = F x x`. Since `F 0 ≥ M + 1` and a proof of
size L has code at most `expand L` (`M_ge`), this improves the single application
`W_T(f_ε₀(2^2046)) + 2 < d₆₄`.

## How it works

| File | Content |
|---|---|
| `Machine.lean` | Deduction rules for formulas written as templates plus an environment of terms |
| `Define.lean` | An arithmetic formula for "v is reached from x in i steps", via Gödel's β function, with its semantics |
| `Guard.lean`, `Close.lean`, `Induct.lean` | If the guarded numbers are closed under a relation φ, they are closed under its diagonal iterate. The induction runs over the guarded step count; the only extra input is one true arithmetic sentence about the β coding |
| `Base.lean` | Closure of the base relation, from the reflection statement |
| `Chain.lean`, `Semantics.lean` | All levels at once, and what each formula means |
| `Goal.lean` | The deduction given to the compiler: input `N₀` has answer `b` |
| `Run.lean`, `Assemble.lean` | Compilation, with the true sentences supplied as free leaves, then the run in the table |
| `Hierarchy.lean`, `Chained.lean` | `M`, `F`, and the theorem for any reflection deduction of the given size |
| `Final.lean` | Instantiation with `bounded_reflection` |

## Checking

`Chained.lean` and everything below it build and depend only on `propext`,
`Classical.choice` and `Quot.sound`. `Final.lean` is a one-line instantiation; it
needs the full repository build.

```sh
LEAN_NUM_THREADS=1 lake build Q5Bounds.Iterate
```

## Standard fast-growing hierarchy (`Standard.lean`)

`q5_fgh_of` restates the theorem in the repo's hierarchy `Hierarchy.fast`
(f₀(n) = n+1, successor levels iterate n+1 times, ω[n] = n+1):

    f_ω(N₀ − 1) ≤ f_{N₀}(N₀) < d₆₄ < q₁₃(17) < q₁₁(5) < q(5),   N₀ = 2^2^2^symbolLimit.

With the other common convention ω[n] = n, this is q(5) > f_ω(N₀).
This form drops M, so it is much weaker than `q5_iterated_of`.
