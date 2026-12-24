import Q5Bounds.Iterate.Chained
import Q5Bounds.Q5.Lower

/-! # The iterated lower bound for q(5)

Let T be ZFC with a proper class of 2-superhuge cardinals and let `M x` be the
largest least witness of a bounded Σ₁ sentence with a T-proof of code at most
`x`. With `F 0 x = max(x, M x) + 1` and `F (j+1) x = (F j)^[x+1] x`, put
`N₀ = expand symbolLimit = 2^2^2^symbolLimit`. Then
`F N₀ N₀ + 2 < d₆₄ < q₁₃(17) < q₁₁(5) < q(5)`. -/
namespace Q5Bounds
open Q5 Q5.Lower FiniteTable Iterate

set_option exponentiation.threshold 512 in
theorem q5_iterated_chain (h : ∃ d, 32 ≤ period d 1) :
    ∃ d64 q13 q11 : Nat,
      IsLeast {d | (tables d).mul (thresholdRow (tables d)) 64 ≠ 0} d64 ∧
      IsLeast {d | 2^17 ≤ period d 13} q13 ∧
      IsLeast {d | 32 ≤ period d 11} q11 ∧
      F (expand symbolLimit) (expand symbolLimit) + 2 < d64 ∧
      d64 < q13 ∧ q13 < q11 ∧ q11 < q5 h :=
  q5_iterated_of (by unfold decoderBudget; omega) bounded_reflection h

end Q5Bounds

#print axioms Q5Bounds.q5_iterated_chain
