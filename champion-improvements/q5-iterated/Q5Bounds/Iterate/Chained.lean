import Q5Bounds.Iterate.Hierarchy
import Q5Bounds.Q5.Lower.Thirteen
import Q5Bounds.Q5.Lower.Numerical

/-! # The bound in the chain of thresholds, for any reflection deduction of the given size -/
namespace Q5Bounds
open Q5 Q5.Lower FiniteTable Iterate
open Frontend.Source.Forcing.Realize.Critical (context conclusion)

set_option exponentiation.threshold 512 in
theorem q5_iterated_of {k : Nat} (hk : k + 5 ≤ 2^256 + 106)
    (valid : Frontend.Source.Deduction context conclusion k k) (h : ∃ d, 32 ≤ period d 1) :
    ∃ d64 q13 q11 : Nat,
      IsLeast {d | (tables d).mul (thresholdRow (tables d)) 64 ≠ 0} d64 ∧
      IsLeast {d | 2^17 ≤ period d 13} q13 ∧
      IsLeast {d | 32 ≤ period d 11} q11 ∧
      F (expand symbolLimit) (expand symbolLimit) + 2 < d64 ∧
      d64 < q13 ∧ q13 < q11 ∧ q11 < q5 h := by
  obtain ⟨_,d64,q13,q11,_,w,r,t,_,_,_,_,rest⟩ := q13_threshold_chain h
  have hm := firstTable h
  obtain ⟨a,b,c,e⟩ := thresholdActions tables (q5 h) hm
  have live := a.trans (b.trans (c.trans e))
  obtain ⟨m,low,pay⟩ := Two.Small.belowBound (F := tables) hm live
  have funds : Two.Pays m symbolLimit := pay
  have crossing : d64 = Two.Small.bound tables (q5 h) + 1 :=
    w.unique (firstWord (m := q5 h) (k := 6) live)
  have hL1 : L1 = 2^256 + 106 := L1_eq
  obtain ⟨D, paid⟩ := Frontend.Source.Forcing.Realize.Critical.boundedScript
    (k := k) (L := L1) (by rw [hL1]; exact hk) (by rw [hL1]; omega) valid
  have lt : L1 < symbolLimit := by
    have hs : allowance ≤ symbolLimit := allowance_le_limit
    generalize symbolLimit = S at hs ⊢
    have ha : allowance = 2^257 := rfl
    rw [ha] at hs
    rw [hL1]
    omega
  refine ⟨d64,q13,q11,w,r,t,?_,rest⟩
  generalize symbolLimit = S at funds lt ⊢
  have v := iterated_from_script funds le_rfl lt D paid (level_F (expand S) (expand S))
  omega

end Q5Bounds

#print axioms Q5Bounds.q5_iterated_of
