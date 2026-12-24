import Q5Bounds.Iterate.Close

/-! # The induction on the number of steps -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open RawEventualStage (numeralLaw)
open Q5Bounds.Q5.Lower

variable {F : Ctx} {Γ : Assumptions F} {k d e : Nat}

/-- Carry a fact below a new variable and a new hypothesis. -/
theorem carry {p : Form F} (h : Deduction Γ p k d) (s : Kind) (q : Form (s :: F)) :
    Deduction (q :: liftHyps s Γ) (p.weakenFree s) k (d+2) := (h.lift s).weaken q

theorem branch_use {φ : Rel2} {x i v : Expr F .num}
    (b : Deduction Γ (A3 (branch φ) v i x) k d)
    (c : Deduction Γ (cl (closed φ) none') k d)
    (p : Deduction Γ (A2 (earlier φ) i x) k d)
    (hk : formulaRank φ + 60 ≤ k) : Deduction Γ (G v) k (d + 40) := by
  have ri := iterate_rank φ
  let inner : Formula language [.num,.num,.num,.num] [] :=
    .existsE .num (.conj (place less (two v1 v3))
      (.conj (place (iterate φ) (three v4 v1 v0)) (place φ (two v0 v2))))
  let body : Formula language [.num,.num,.num,.num,.num] [] :=
    .conj (place less (two v1 v3)) (.conj (place (iterate φ) (three v4 v1 v0)) (place φ (two v0 v2)))
  have rb : formulaRank body ≤ formulaRank φ + 6 := by
    simp only [body, formulaRank, place_rank, rank_less]; omega
  have rn : formulaRank inner ≤ formulaRank φ + 6 := by
    change max 0 (formulaRank body) ≤ _; omega
  refine (exE (c := inner) (e := d + 34) b ?_ (by rw [rank_G]; omega)).enlarge le_rfl (by omega)
  refine (exE (c := body) (e := d + 28) (hyp .here) ?_ (by
    rw [weak1, rank_G]; omega)).enlarge le_rfl (by omega)
  have c2 := carry (carry c Kind.num (cl inner (push (.fvar .here)
    (wk Kind.num (push v (push i (push x none'))))))) Kind.num (cl body (push (.fvar .here)
      (wk Kind.num (push (.fvar .here) (wk Kind.num (push v (push i (push x none'))))))))
  have p2 := carry (carry p Kind.num (cl inner (push (.fvar .here)
    (wk Kind.num (push v (push i (push x none'))))))) Kind.num (cl body (push (.fvar .here)
      (wk Kind.num (push (.fvar .here) (wk Kind.num (push v (push i (push x none'))))))))
  rw [weak0, weak0] at c2
  rw [weak2, weak2] at p2
  rw [weak1, weak1]
  let Δ := cl body (push (.fvar .here) (wk Kind.num (push (.fvar .here)
      (wk Kind.num (push v (push i (push x none'))))))) :: liftHyps Kind.num
    (cl inner (push (.fvar .here) (wk Kind.num (push v (push i (push x none'))))) :: liftHyps Kind.num Γ)
  have h : Deduction Δ ((cl (place less (two v1 v3)) (push (.fvar .here) (wk Kind.num
      (push (.fvar .here) (wk Kind.num (push v (push i (push x none')))))))).conj
      ((cl (place (iterate φ) (three v4 v1 v0)) (push (.fvar .here) (wk Kind.num
      (push (.fvar .here) (wk Kind.num (push v (push i (push x none')))))))).conj
      (cl (place φ (two v0 v2)) (push (.fvar .here) (wk Kind.num
      (push (.fvar .here) (wk Kind.num (push v (push i (push x none')))))))))) k 0 := hyp .here
  rw [cl_two, cl_three, cl_two] at h
  have l := left h (by simp only [formulaRank, rank_A2, rank_A3, rank_less]; omega)
  have r := right h (by simp only [formulaRank, rank_A2, rank_A3, rank_less]; omega)
  have r1 := left r (by simp only [rank_A2, rank_A3]; omega)
  have r2 := right r (by simp only [rank_A2, rank_A3]; omega)
  have m := earlier_use p2 _ l (by omega)
  have g := reach_use m _ r1 (by omega)
  exact (closed_use (e := d + 20) c2 _ _ (g.enlarge le_rfl (by omega)) (r2.enlarge le_rfl (by omega)) (by omega)).enlarge le_rfl (by omega)

theorem reach_all {φ : Rel2} {x : Expr F .num} (n : Ref Γ (N F))
    (c : Deduction Γ (cl (closed φ) none') k d) (f : Deduction Γ (cl (fact φ) none') k d)
    (g : Deduction Γ (G x) k d) (hk : formulaRank φ + d + 100 ≤ k) :
    Deduction Γ (Numeric.valid (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)))
      (k+2*F.length+164) (k+2*F.length+Γ.length+164) := by
  have rr := reach_rank φ
  have ri := iterate_rank φ
  refine Numeric.allIndices (by rw [rank_A2]; omega) n ?_
  let P := A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)
  have pr : Deduction (Numeric.hypotheses Γ P) (A2 (earlier φ) (.fvar .here) (x.weakenFree Kind.num)) k 0 := by
    rw [← previous_eq]; exact hyp .here
  have c1 : Deduction (Numeric.hypotheses Γ P) (cl (closed φ) none') k (d+3) := by
    have a := (carry c Kind.num (RawAccessibleNames.guard (name .here))).weaken (Numeric.previous P)
    rwa [weak0] at a
  have f1 : Deduction (Numeric.hypotheses Γ P) (cl (fact φ) none') k (d+3) := by
    have a := (carry f Kind.num (RawAccessibleNames.guard (name .here))).weaken (Numeric.previous P)
    rwa [weak0] at a
  have g1 : Deduction (Numeric.hypotheses Γ P) (G (x.weakenFree Kind.num)) k (d+3) := by
    have a := (carry g Kind.num (RawAccessibleNames.guard (name .here))).weaken (Numeric.previous P)
    rwa [weak1] at a
  let q : Form (.num :: .num :: F) := A3 (iterate φ) ((x.weakenFree Kind.num).weakenFree Kind.num)
    (.fvar (.there .here)) (.fvar .here)
  have c2 := carry c1 Kind.num q
  have f2 := carry f1 Kind.num q
  have g2 := carry g1 Kind.num q
  have p2 := carry pr Kind.num q
  rw [weak0] at c2 f2
  rw [weak1] at g2
  rw [weak2] at p2
  have s := fact_use f2 _ _ _ (hyp (p := q) .here) (by omega)
  have all := orE (t := G (.fvar .here : Expr (.num :: .num :: F) .num)) s
    (eqG (hyp .here) (g2.weaken _) (by omega))
    (branch_use (d := d + 20) (hyp .here |>.enlarge le_rfl (by omega))
      ((c2.weaken _).enlarge le_rfl (by omega)) ((p2.weaken _).enlarge le_rfl (by omega)) (by omega))
    (by
      have rb : formulaRank (branch φ) ≤ formulaRank φ + 6 := by
        simp only [branch, formulaRank, place_rank, rank_less, sortRank]; omega
      rw [rank_A3, rank_G]; simp only [formulaRank]; omega)
  have imp := intro all (by rw [rank_G]; simp only [q, rank_A3]; omega)
  have b : Deduction (liftHyps Kind.num (Numeric.hypotheses Γ P))
      (cl (.imp (place (iterate φ) (three v2 v1 v0)) (gd v0))
        (push (.fvar .here) (wk Kind.num (push (.fvar .here) (push (x.weakenFree Kind.num) none'))))) k (d+80) := by
    change Deduction _ ((cl (place (iterate φ) (three v2 v1 v0)) _).imp (cl (gd v0) _)) k (d+80)
    rw [cl_three, cl_one]
    exact imp.enlarge le_rfl (by omega)
  exact (allI b (by simp only [formulaRank, place_rank, rank_cg]; omega)).enlarge le_rfl (by omega)

theorem valid_eq (φ : Rel2) (x : Expr F .num) :
    Numeric.valid (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)) =
      cl (.forallE .num (.imp (gd v0) (place (reach φ) (two v0 v1)))) (push x none') := by
  have h : (RawAccessibleNames.guard (name (F := .num :: F) .here)).imp
      (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)) =
      cl (.imp (gd v0) (place (reach φ) (two v0 v1))) (push (.fvar .here) (wk Kind.num (push x none'))) := by
    rw [push_wk, wk_none, show name (F := .num :: F) .here = nu (.fvar .here) from rfl, ← G_eq]
    change _ = (cl (gd v0) _).imp (cl (place (reach φ) (two v0 v1)) _)
    rw [cl_one, cl_two]
    rfl
  unfold Numeric.valid
  rw [h, forallTop]

theorem raise_eq (φ : Rel2) (x v : Expr F .num) :
    A2 (raise φ) x v = A3 (iterate φ) x (.app (σ := language) .succ (.cons x .nil)) v := by
  unfold raise; rw [A2, cl_three]; rfl

theorem closed_eq (φ : Rel2) (x v : Expr F .num) :
    (G x).imp ((A2 φ x v).imp (G v)) =
      cl (.imp (gd v1) (.imp (place φ (two v1 v0)) (gd v0))) (push v (push x none')) := by
  change _ = (cl (gd v1) _).imp ((cl (place φ (two v1 v0)) _).imp (cl (gd v0) _))
  rw [cl_one, cl_one, cl_two]; rfl

/-- Closure passes from `φ` to its diagonal iterate. The cost depends only on
the rank of `φ`. -/
theorem closed_raise (φ : Rel2) :
    Deduction [cl (closed φ) none', cl (fact φ) none', N []] (cl (closed (raise φ)) none')
      (formulaRank φ + 600) (formulaRank φ + 600) := by
  let r := formulaRank φ
  have rr := reach_rank φ
  have ri := iterate_rank φ
  let x : Expr [.num,.num] .num := .fvar (.there .here)
  let v : Expr [.num,.num] .num := .fvar .here
  let Γ : Assumptions [.num,.num] := [A2 (raise φ) x v, G x, cl (closed φ) none', cl (fact φ) none', N _]
  have n : Ref Γ (N _) := .there (.there (.there (.there .here)))
  have c : Deduction Γ (cl (closed φ) none') (r+400) 300 :=
    (hyp (.there (.there .here))).enlarge le_rfl (by omega)
  have f : Deduction Γ (cl (fact φ) none') (r+400) 300 :=
    (hyp (.there (.there (.there .here)))).enlarge le_rfl (by omega)
  have g : Deduction Γ (G x) (r+400) 300 := (hyp (.there .here)).enlarge le_rfl (by omega)
  have a := reach_all n c f g (by omega)
  have a2 : Deduction Γ (Numeric.valid (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)))
      (r+600) (r+580) := a.enlarge (by simp only [List.length_cons, List.length_nil]; omega)
        (by simp only [Γ, List.length_cons, List.length_nil]; omega)
  rw [valid_eq] at a2
  let sx : Expr [.num,.num] .num := .app (σ := language) .succ (.cons x .nil)
  have b := allE a2 sx (by simp only [formulaRank, place_rank, rank_cg]; omega)
  have b' : Deduction Γ ((cl (gd v0) (push sx (push x none'))).imp
      (cl (place (reach φ) (two v0 v1)) (push sx (push x none')))) (r+600) (r+581) := b
  rw [cl_one, cl_two] at b'
  have gs := up x (k := r+600) (d := 300) ((hyp n).enlarge le_rfl (by omega))
    ((hyp (.there .here)).enlarge le_rfl (by omega)) (by omega) (by omega)
    (by simp only [Γ, List.length_cons, List.length_nil]; omega)
  have t := mp b' (gs.enlarge (e := r+581) le_rfl (by omega))
  have q : Deduction Γ (A3 (iterate φ) x sx v) (r+600) 0 := by
    have h : Deduction Γ (A2 (raise φ) x v) (r+600) 0 := hyp .here
    rwa [raise_eq] at h
  have out := reach_use t v (q.enlarge (e := r+580) le_rfl (by omega)) (by omega)
  have rz := raise_rank φ
  have i1 := intro out (by rw [rank_A2, rank_G]; omega)
  have i2 := intro i1 (by simp only [formulaRank, rank_A2, rank_G]; omega)
  rw [closed_eq] at i2
  let Γ0 : Assumptions [] := [cl (closed φ) none', cl (fact φ) none', N []]
  have ctx : liftHyps Kind.num (liftHyps Kind.num Γ0) =
      [cl (closed φ) none', cl (fact φ) none', N [.num,.num]] := by
    change [((cl (closed φ) none').weakenFree Kind.num).weakenFree Kind.num,
      ((cl (fact φ) none').weakenFree Kind.num).weakenFree Kind.num,
      ((N []).weakenFree Kind.num).weakenFree Kind.num] = _
    rw [weak0, weak0, weak0, weak0]; rfl
  have i3 : Deduction (liftHyps Kind.num (liftHyps Kind.num Γ0))
      (cl (.imp (gd v1) (.imp (place (raise φ) (two v1 v0)) (gd v0)))
        (push (.fvar .here) (wk Kind.num (push (.fvar .here) (wk Kind.num none'))))) (r+600) (r+598) := by
    rw [ctx, wk_none, push_wk, wk_none]
    exact i2.enlarge le_rfl (by omega)
  exact allI (allI i3 (by simp only [formulaRank, place_rank, rank_cg]; omega))
    (by simp only [formulaRank, place_rank, rank_cg]; omega)

end Q5Bounds.Iterate
