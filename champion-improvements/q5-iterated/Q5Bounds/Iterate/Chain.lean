import Q5Bounds.Iterate.Base

/-! # The whole hierarchy at once -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open Q5Bounds.Q5.Lower
open GuardedInput (statement)

variable {F : Ctx} {Γ : Assumptions F} {k d e : Nat}

/-- Level 0 is the base relation; level j+1 iterates level j diagonally. -/
def level (R : Rel2) : Nat → Rel2
  | 0 => base R
  | j+1 => raise (level R j)

def facts (R : Rel2) : Nat → Sentence language
  | 0 => .truth
  | j+1 => (facts R j).conj (fact (level R j))

theorem level_rank (R : Rel2) (j : Nat) : formulaRank (level R j) ≤ formulaRank R + 4 + 6*j := by
  induction j with
  | zero => exact base_rank R
  | succ j ih => have := raise_rank (level R j); simp only [level]; omega

theorem facts_rank (R : Rel2) (j : Nat) : formulaRank (facts R j) ≤ formulaRank R + 24 + 6*j := by
  induction j with
  | zero => exact Nat.zero_le _
  | succ j ih =>
    have := fact_rank (level R j); have := level_rank R j
    simp only [facts, formulaRank]; omega

theorem level_arith {R : Rel2} (h : Arithmetic R) (j : Nat) : Arithmetic (level R j) := by
  induction j with
  | zero => exact base_arith h
  | succ j ih => exact (place_arith ..).mpr (iterate_arith ih)

theorem facts_arith {R : Rel2} (h : Arithmetic R) (j : Nat) : Arithmetic (facts R j) := by
  induction j with
  | zero => exact trivial
  | succ j ih => exact ⟨ih, fact_arith (level_arith h j)⟩

theorem cl_nil (c : Formula language [] []) : cl c (none' (F := [])) = c := by
  unfold cl
  convert Formula.substituteMapped_id c using 2 <;> funext i e <;> cases e

theorem apply3 {p q t r : Form F} (h : Deduction [p,q,t] r k d) (a : Deduction Γ p k e)
    (b : Deduction Γ q k e) (c : Deduction Γ t k e)
    (hr : max (formulaRank p) (max (formulaRank q) (max (formulaRank t) (formulaRank r))) + 6 ≤ k) :
    Deduction Γ r k (max e (d + Γ.length + 4) + 3) := by
  have i := intro (intro (intro h (by omega)) (by simp only [formulaRank]; omega))
    (by simp only [formulaRank]; omega)
  exact (mp (mp (mp (useLemma (Γ := Γ) i) c) b) a).enlarge le_rfl (by omega)

abbrev hyps (R : Rel2) (K : Nat) : Assumptions [] :=
  [cl (statement R) none', cl (facts R K) none', N []]

theorem chain (R : Rel2) (K : Nat) (hk : formulaRank R + 6*K + 700 ≤ k) :
    Deduction (hyps R K) (cl (closed (level R K)) none') k (k + 20*K) := by
  have sr := statement_rank R
  have lr := level_rank R
  have fr := facts_rank R
  induction K generalizing k with
  | zero =>
    have b := closed_base R
    rw [show hyps R 0 = [cl (statement R) none', cl (facts R 0) none', N []] from rfl]
    have h2 : Deduction (hyps R 0) (cl (statement R) none') k 0 := hyp .here
    have h3 : Deduction (hyps R 0) (N []) k 0 := hyp (.there (.there .here))
    have c1 := closed_rank (base R)
    have c2 := base_rank R
    have i := intro (intro (b.enlarge (r := k) (e := k - 10) (by omega) (by omega))
      (by simp only [formulaRank, rank_cl, rank_N]; omega))
      (by simp only [formulaRank, rank_cl, rank_N]; omega)
    exact (mp (mp (useLemma (Γ := hyps R 0) i) h3) h2).enlarge le_rfl (by
      simp only [List.length_cons, List.length_nil]; omega)
  | succ K ih =>
    have here : Deduction (hyps R (K+1)) (cl (facts R (K+1)) none') k 0 := hyp (.there .here)
    have here' : Deduction (hyps R (K+1)) ((cl (facts R K) none').conj (cl (fact (level R K)) none')) k 0 := by
      have e : cl (facts R (K+1)) (none' (F := [])) = (cl (facts R K) none').conj (cl (fact (level R K)) none') := by
        rw [cl_nil, cl_nil, cl_nil]; rfl
      rw [← e]; exact here
    have fl := left here' (by rw [rank_cl, rank_cl]; have := fact_rank (level R K); have := fr K; have := lr K; omega)
    have ff := right here' (by rw [rank_cl, rank_cl]; have := fact_rank (level R K); have := fr K; have := lr K; omega)
    have prev := apply3 (ih (k := k) (by omega)) ((hyp (k := k) .here).enlarge le_rfl (Nat.zero_le 1)) fl
      ((hyp (.there (.there .here))).enlarge le_rfl (Nat.zero_le 1))
      (by rw [rank_cl, rank_cl, rank_cl, rank_N]; have := closed_rank (level R K)
          have := fr K; have := lr K; omega)
    have step := (closed_raise (level R K)).enlarge (r := k) (e := k) (by have := lr K; omega)
      (by have := lr K; omega)
    have out := apply3 step (prev.enlarge le_rfl (e := k + 20*K + 12) (by
        simp only [List.length_cons, List.length_nil]; omega))
      (ff.enlarge le_rfl (by omega)) ((hyp (.there (.there .here))).enlarge le_rfl (by omega))
      (by rw [rank_cl, rank_cl, rank_cl, rank_N]; have := closed_rank (level R K)
          have := closed_rank (level R (K+1)); have := fact_rank (level R K); have := lr K; have := lr (K+1)
          simp only [level] at *; omega)
    exact out.enlarge le_rfl (by simp only [List.length_cons, List.length_nil]; omega)

end Q5Bounds.Iterate
