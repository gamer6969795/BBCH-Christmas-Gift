import Q5Bounds.Iterate.Chain

/-! # What the formulas mean -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open NumericalEndpoint (standardModel)

def numeral {B F : Ctx} : Nat → FirstOrder.Term language B F .num
  | 0 => .app (σ := language) .zero .nil
  | n+1 => .app (σ := language) .succ (.cons (numeral n) .nil)

theorem numeral_eval {B F : Ctx} (n : Nat) (η : Env standardModel B F) :
    (numeral n : FirstOrder.Term language B F .num).eval η = n := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg Nat.succ ih

theorem numeral_subst {B F C G : Ctx} (n : Nat) (b : VariableSubstitution language B C G)
    (f : VariableSubstitution language F C G) :
    (numeral n : FirstOrder.Term language B F .num).substituteMapped b f = numeral n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change Term.app (σ := language) Func.succ
      (Arguments.substituteMapped b f (.cons (numeral n) .nil)) = _
    simp only [Arguments.substituteMapped, ih]; rfl

theorem numeral_weaken {B F : Ctx} (n : Nat) (s : Kind) :
    (numeral n : FirstOrder.Term language B F .num).weakenFree s = numeral n := by
  rw [weakenFree_term]; exact numeral_subst ..

/-- The meaning of the base relation. -/
def baseRel (R : Rel2) (x v : Nat) : Prop :=
  ∃ w : Nat, w + 1 = v ∧ (x = w ∨ ∃ z, z ≤ x ∧ ∀ n, holds R (val2 n z) → w ≤ n)

def levelRel (R : Rel2) : Nat → Nat → Nat → Prop
  | 0 => baseRel R
  | j+1 => fun x v => Steps (levelRel R j) x (x+1) v

theorem holds_level (R : Rel2) (j a b : Nat) : holds (level R j) (val2 a b) ↔ levelRel R j a b := by
  induction j generalizing a b with
  | zero => exact holds_base R a b
  | succ j ih =>
    change holds (place (iterate (level R j)) (three v0 (ts v0) v1)) (val2 a b) ↔ _
    rw [holds_three]
    exact holds_iterate (fun x y => ih x y) a (a+1) b

theorem holds_facts (R : Rel2) (j : Nat) : holds (facts R j) nil' := by
  induction j with
  | zero => trivial
  | succ j ih => exact ⟨ih, fact_true (fun x y => holds_level R j x y)⟩

/-- The extra true sentence supplied to the proof. -/
def extra (R : Rel2) (K a b : Nat) : Sentence language :=
  (facts R K).conj (place (level R K) (two (numeral a) (numeral b)))

theorem extra_true (R : Rel2) (K a b : Nat) (h : levelRel R K a b) : holds (extra R K a b) nil' := by
  refine ⟨holds_facts R K, ?_⟩
  change holds (place (level R K) (two (numeral a) (numeral b))) nil'
  rw [holds_two]
  have ea : value (numeral a : Tm []) nil' = a := numeral_eval a _
  have eb : value (numeral b : Tm []) nil' = b := numeral_eval b _
  rw [ea, eb]
  exact (holds_level R K a b).mpr h

theorem extra_arith {R : Rel2} (h : Arithmetic R) (K a b : Nat) : Arithmetic (extra R K a b) :=
  ⟨facts_arith h K, (place_arith ..).mpr (level_arith h K)⟩

theorem extra_rank (R : Rel2) (K a b : Nat) : formulaRank (extra R K a b) ≤ formulaRank R + 24 + 6*K := by
  have := facts_rank R K; have := level_rank R K
  simp only [extra, formulaRank, place_rank]; omega

/-- The answer relation of the final program: on the input `a`, the answer is `b`. -/
def answer (a b : Nat) : Rel2 := .imp (.equal (v1 : Tm _) (numeral a)) (.equal (v0 : Tm _) (numeral b))

theorem answer_arith (a b : Nat) : Arithmetic (answer a b) := ⟨rfl, rfl⟩
theorem answer_rank (a b : Nat) : formulaRank (answer a b) = 2 := rfl

theorem holds_answer (a b n z : Nat) : holds (answer a b) (val2 n z) ↔ (z = a → n = b) := by
  change ((v1 : Tm [.num,.num]).eval _ = (numeral a : Tm [.num,.num]).eval _ →
    (v0 : Tm [.num,.num]).eval _ = (numeral b : Tm [.num,.num]).eval _) ↔ _
  rw [numeral_eval, numeral_eval]
  rfl

end Q5Bounds.Iterate
