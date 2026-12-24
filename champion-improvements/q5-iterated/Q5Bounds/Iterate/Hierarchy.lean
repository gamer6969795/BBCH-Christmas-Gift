import Q5Bounds.Iterate.Assemble
import Q5Bounds.Q5.Lower.LeastWitness
import Mathlib.Data.Nat.Find
import Mathlib.Order.Bounds.Defs

/-! # The hierarchy over the witness function -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Q5.Lower

/-- Least witnesses of the bounded Σ₁ sentences that have a proof in T
(ZFC with a proper class of 2-superhuge cardinals) of code at most x. -/
def codeWitnesses (x : Nat) : Set Nat :=
  {n | ∃ p : Matrix, RawEndpoint.Bounded p ∧ ∃ D : Request ZFCsuperTwo p,
    ProofCode.input D ≤ x ∧ IsLeast {k | witnessed p k} n}

open scoped Classical in
/-- The largest such least witness, or zero if there is none. -/
noncomputable def M (x : Nat) : Nat :=
  if h : ∃ b, b ∈ upperBounds (codeWitnesses x) then Nat.find h else 0

/-- F 0 x = max(x, M x) + 1 and F (j+1) x = (F j)^[x+1] x. -/
noncomputable def F : Nat → Nat → Nat
  | 0, x => max x (M x) + 1
  | j+1, x => (F j)^[x+1] x

open scoped Classical in
theorem M_mem {x : Nat} (pos : 0 < M x) : M x ∈ codeWitnesses x := by
  by_cases h : ∃ b, b ∈ upperBounds (codeWitnesses x)
  · have e : M x = Nat.find h := by unfold M; rw [dif_pos h]
    have hpos : 0 < Nat.find h := by rw [← e]; exact pos
    rw [e]
    have up := Nat.find_spec h
    have notUp : Nat.find h - 1 ∉ upperBounds (codeWitnesses x) := Nat.find_min h (by omega)
    by_contra hne
    apply notUp
    intro y hy
    have le := up hy
    by_cases eq : y = Nat.find h
    · exact absurd (eq ▸ hy) hne
    · omega
  · have e : M x = 0 := by unfold M; rw [dif_neg h]
    omega

theorem holds_bridge (R : Rel2) (n z : Nat) : holds R (val2 n z) ↔ GuardedInput.holds R n z := by
  apply Iff.of_eq
  apply congrArg (fun e => R.satisfies e)
  exact Env.ext (fun v => by
    cases v with
    | here => rfl
    | there v => cases v with
      | here => rfl
      | there v => cases v) (fun v => nomatch v)

theorem base_F (x : Nat) : levelRel Rv 0 x (F 0 x) := by
  refine ⟨max x (M x), rfl, ?_⟩
  by_cases hm : M x ≤ x
  · exact .inl (max_eq_left hm).symm
  · right
    obtain ⟨p, hp, D, hz, least⟩ := M_mem (show 0 < M x by omega)
    refine ⟨ProofCode.input D, hz, fun n hn => ?_⟩
    rw [max_eq_right (by omega)]
    have hw := (MatrixEval.verifier_spec MatrixEval.reject_safe hp D n).mp ((holds_bridge _ _ _).mp hn)
    exact least.2 hw

theorem steps_iterate {C : Nat → Nat → Prop} {f : Nat → Nat} (hf : ∀ y, C y (f y)) (x : Nat) :
    ∀ i, Steps C x i (f^[i] x)
  | 0 => rfl
  | i+1 => ⟨f^[i] x, steps_iterate hf x i, by rw [Function.iterate_succ_apply']; exact hf _⟩

theorem level_F (j x : Nat) : levelRel Rv j x (F j x) := by
  induction j generalizing x with
  | zero => exact base_F x
  | succ j ih => exact steps_iterate (fun y => ih y) x (x+1)

open scoped Classical in
/-- M dominates the maximal least witness by proof length used in Q5Bounds. -/
theorem M_ge (L : Nat) : maxLeastWitness ZFCsuperTwo L ≤ M (expand L) ∨
    ¬ ∃ b, b ∈ upperBounds (codeWitnesses (expand L)) := by
  by_cases h : ∃ b, b ∈ upperBounds (codeWitnesses (expand L))
  · left
    have sub : ∀ n ∈ leastWitnesses ZFCsuperTwo L, n ≤ M (expand L) := by
      rintro n ⟨p, hp, D, hd, least⟩
      have mem : n ∈ codeWitnesses (expand L) :=
        ⟨p, hp, D, (ProofCode.input_le hp D).trans (expand_mono hd), least⟩
      unfold M; rw [dif_pos h]
      exact Nat.find_spec h mem
    unfold maxLeastWitness
    rw [dif_pos ⟨_, sub⟩]
    exact Nat.find_min' _ sub
  · exact .inr h

end Q5Bounds.Iterate
