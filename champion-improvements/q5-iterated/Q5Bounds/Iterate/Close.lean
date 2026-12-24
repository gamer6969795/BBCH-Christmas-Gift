import Q5Bounds.Iterate.Guard

/-! # Closure of the guarded numbers under iteration

If the guarded numbers are closed under `φ`, they are closed under
`x ↦ φ`-iterated `x+1` times. The induction runs over the guarded number of
steps. The only arithmetic input is one true sentence, `fact φ`. -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open RawEventualStage (numeralLaw)
open Q5Bounds.Q5.Lower

variable {B C F : Ctx} {s : Kind} {Γ : Assumptions F} {k d e : Nat}

abbrev gd (t : Tm B) : Formula language B [] := place Clock.guard (one t)

def closed (φ : Rel2) : Sentence language :=
  .forallE .num (.forallE .num (.imp (gd v1) (.imp (place φ (two v1 v0)) (gd v0))))

/-- Slots v, i, x. -/
def branch (φ : Rel2) : Rel3 :=
  .existsE .num (.existsE .num (.conj (place less (two v1 v3))
    (.conj (place (iterate φ) (three v4 v1 v0)) (place φ (two v0 v2)))))

def fact (φ : Rel2) : Sentence language :=
  .forallE .num (.forallE .num (.forallE .num (.imp (place (iterate φ) (three v2 v1 v0))
    (.disj (.equal (v2 : Tm _) v0) (branch φ)))))

/-- Slots x, v. -/
def raise (φ : Rel2) : Rel2 := place (iterate φ) (three v0 (ts v0) v1)

theorem holds_less (a b : Nat) : holds less (val2 a b) ↔ a < b := by
  change (∃ r : Nat, a + (r+1) = b) ↔ _
  constructor
  · rintro ⟨r,h⟩; omega
  · intro h; exact ⟨b-a-1, by omega⟩

theorem fact_true {φ : Rel2} {C : Nat → Nat → Prop} (hφ : ∀ a b, holds φ (val2 a b) ↔ C a b) :
    holds (fact φ) nil' := by
  change ∀ x i v : Nat, holds (place (iterate φ) (three v2 v1 v0)) (put v (put i (put x nil'))) →
    (x = v ∨ ∃ k u : Nat, holds (place less (two v1 v3)) (put u (put k (put v (put i (put x nil'))))) ∧
      holds (place (iterate φ) (three v4 v1 v0)) (put u (put k (put v (put i (put x nil'))))) ∧
      holds (place φ (two v0 v2)) (put u (put k (put v (put i (put x nil'))))))
  intro x i v h
  rw [holds_three] at h
  have h' := (holds_iterate hφ x i v).mp h
  cases i with
  | zero => exact .inl h'.symm
  | succ i =>
    obtain ⟨u,a,b⟩ := h'
    refine .inr ⟨i,u,?_,?_,?_⟩
    · rw [holds_two]; exact (holds_less _ _).mpr (Nat.lt_succ_self i)
    · rw [holds_three]; exact (holds_iterate hφ x i u).mpr a
    · rw [holds_two]; exact (hφ u v).mpr b

theorem fact_arith {φ : Rel2} (h : Arithmetic φ) : Arithmetic (fact φ) :=
  ⟨rfl,rfl,rfl,(place_arith ..).mpr (iterate_arith h),rfl,rfl,rfl,
    (place_arith ..).mpr ⟨rfl,rfl⟩,(place_arith ..).mpr (iterate_arith h),(place_arith ..).mpr h⟩

theorem rank_cg : formulaRank Clock.guard = 11 := rfl

theorem rank_less : formulaRank less = 0 := rfl

theorem fact_rank (φ : Rel2) : formulaRank (fact φ) ≤ formulaRank φ + 20 := by
  have := iterate_rank φ
  simp only [fact, branch, formulaRank, place_rank, rank_less, sortRank]; omega

theorem rank_gd (t : Tm B) : formulaRank (gd t) = 11 := (place_rank ..).trans rfl

theorem closed_rank (φ : Rel2) : formulaRank (closed φ) ≤ formulaRank φ + 20 := by
  simp only [closed, formulaRank, place_rank, rank_cg]; omega

theorem raise_rank (φ : Rel2) : formulaRank (raise φ) ≤ formulaRank φ + 6 :=
  (place_rank ..).le.trans (iterate_rank φ)

/-! ## Using the hypotheses -/

theorem closed_use {φ : Rel2} (h : Deduction Γ (cl (closed φ) none') k d) (x y : Expr F .num)
    (g : Deduction Γ (G x) k e) (c : Deduction Γ (A2 φ x y) k e)
    (hk : formulaRank φ + 30 ≤ k) : Deduction Γ (G y) k (max d e + 5) := by
  have r := closed_rank φ
  unfold closed at r
  simp only [formulaRank, place_rank, rank_cg] at r
  have a := allE (allE h x (by simp only [formulaRank, place_rank, rank_cg]; omega)) y
    (by simp only [formulaRank, place_rank, rank_cg]; omega)
  have a' : Deduction Γ ((cl (gd v1) (push y (push x none'))).imp
      ((cl (place φ (two v1 v0)) (push y (push x none'))).imp
        (cl (gd v0) (push y (push x none'))))) k (d+1+1) := a
  rw [cl_one, cl_one, cl_two] at a'
  exact (mp (mp a' g) c).enlarge le_rfl (by omega)

theorem fact_use {φ : Rel2} (h : Deduction Γ (cl (fact φ) none') k d) (x i v : Expr F .num)
    (c : Deduction Γ (A3 (iterate φ) x i v) k e) (hk : formulaRank φ + 30 ≤ k) :
    Deduction Γ ((Formula.equal x v).disj (A3 (branch φ) v i x)) k (max d e + 5) := by
  have r := fact_rank φ
  unfold fact at r
  simp only [formulaRank] at r
  have a := allE (allE (allE h x (by simp only [formulaRank]; omega)) i
    (by simp only [formulaRank]; omega)) v (by simp only [formulaRank]; omega)
  have a' : Deduction Γ ((cl (place (iterate φ) (three v2 v1 v0)) (push v (push i (push x none')))).imp
      ((Formula.equal x v).disj (A3 (branch φ) v i x))) k (d+1+1+1) := a
  rw [cl_three] at a'
  exact (mp a' c).enlarge le_rfl (by omega)

theorem eqG {x y : Expr F .num} (h : Deduction Γ (.equal x y) k d) (g : Deduction Γ (G x) k e)
    (hk : 30 ≤ k) : Deduction Γ (G y) k (max d e + 4) := by
  have a : Deduction Γ ((under (B := []) Clock.guard none').instantiateTop x) k e := by
    rw [cl_inst]; exact g
  have b := Deduction.eqSubstBound h _ a
  rw [cl_inst] at b
  have r : formulaRank (under (B := []) (F := F) Clock.guard none') = 11 := (rank_under ..).trans rfl
  exact b.enlarge (by omega) (by omega)

/-! ## The induction -/

theorem forallTop (c : Formula language (s :: B) []) (ρ : Slots B F) :
    (cl c (push (.fvar .here) (wk s ρ))).forallFreeTop s = cl (.forallE s c) ρ := by
  rw [← cl_open, Formula.forallFreeTop_openBoundTop, cl_all]

theorem cl_rename {E : Ctx} (c : Formula language B []) (ρ : Slots B F) (r : VariableRenaming F E) :
    (cl c ρ).renameFree r = cl c (fun e => (ρ e).renameFree r) := by
  have a : (cl c ρ).renameFree r = (cl c ρ).substituteMapped (σ := language)
      VariableSubstitution.boundId (VariableSubstitution.of_renaming r) :=
    (@Formula.substituteMapped_of_renaming language [] F E r (cl c ρ)).symm
  rw [a, cl, Formula.substituteMapped_comp, cl]
  congr 1
  · funext i e; exact @Term.substituteMapped_of_renaming language [] F E r i (ρ e)
  · funext i e; cases e

/-- Slots i, x. Every value reached in i steps is guarded. -/
def reach (φ : Rel2) : Rel2 :=
  .forallE .num (.imp (place (iterate φ) (three v2 v1 v0)) (gd v0))

def earlier (φ : Rel2) : Rel2 :=
  .forallE .num (.imp (place less (two v0 v1)) (place (reach φ) (two v0 v2)))

theorem reach_rank (φ : Rel2) : formulaRank (reach φ) ≤ formulaRank φ + 16 := by
  have := iterate_rank φ
  simp only [reach, formulaRank, place_rank, rank_cg]; omega

theorem earlier_rank (φ : Rel2) : formulaRank (earlier φ) ≤ formulaRank φ + 20 := by
  have := reach_rank φ
  simp only [earlier, formulaRank, place_rank, rank_less]; omega

theorem reach_use {φ : Rel2} {x i : Expr F .num} (h : Deduction Γ (A2 (reach φ) i x) k d)
    (v : Expr F .num) (c : Deduction Γ (A3 (iterate φ) x i v) k e)
    (hk : formulaRank φ + 30 ≤ k) : Deduction Γ (G v) k (max d e + 4) := by
  have r := reach_rank φ
  unfold reach at r
  rw [formulaRank] at r
  have a := allE h v (by omega)
  have a' : Deduction Γ ((cl (place (iterate φ) (three v2 v1 v0)) (push v (push i (push x none')))).imp
      (cl (gd v0) (push v (push i (push x none'))))) k (d+1) := a
  rw [cl_three, cl_one] at a'
  exact (mp a' c).enlarge le_rfl (by omega)

theorem earlier_use {φ : Rel2} {x i : Expr F .num} (h : Deduction Γ (A2 (earlier φ) i x) k d)
    (j : Expr F .num) (c : Deduction Γ (A2 less j i) k e)
    (hk : formulaRank φ + 30 ≤ k) : Deduction Γ (A2 (reach φ) j x) k (max d e + 4) := by
  have r := earlier_rank φ
  unfold earlier at r
  rw [formulaRank] at r
  have a := allE h j (by omega)
  have a' : Deduction Γ ((cl (place less (two v0 v1)) (push j (push i (push x none')))).imp
      (cl (place (reach φ) (two v0 v2)) (push j (push i (push x none'))))) k (d+1) := a
  rw [cl_two, cl_two] at a'
  exact (mp a' c).enlarge le_rfl (by omega)

theorem lift_weaken (x : Expr F .num) :
    (x.weakenFree Kind.num).renameFree (VariableRenaming.lift (VariableRenaming.weaken Kind.num)) =
      (x.weakenFree Kind.num).weakenFree Kind.num := by
  have b := @Term.substituteMapped_of_renaming language [] (.num :: F) (.num :: .num :: F)
    (VariableRenaming.lift (VariableRenaming.weaken Kind.num)) .num (x.weakenFree Kind.num)
  refine b.symm.trans ?_
  rw [weakenFree_term (x.weakenFree Kind.num), weakenFree_term x,
    Term.substituteMapped_comp, Term.substituteMapped_comp]
  rfl

theorem previous_eq (φ : Rel2) (x : Expr F .num) :
    Numeric.previous (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)) =
      A2 (earlier φ) (.fvar .here) (x.weakenFree Kind.num) := by
  unfold Numeric.previous Numeric.keep
  rw [show (A2 (reach φ) (.fvar .here) (x.weakenFree Kind.num)).renameFree
      (VariableRenaming.lift (VariableRenaming.weaken Kind.num)) =
      A2 (reach φ) (.fvar .here) ((x.weakenFree Kind.num).weakenFree Kind.num) by
    unfold A2
    rw [cl_rename]
    congr 1
    funext i e
    cases e with
    | here => rfl
    | there e => cases e with
      | there e => cases e
      | here =>
        exact lift_weaken x]
  rw [show numLess top (.fvar (.there .here)) = A2 less (.fvar .here) (.fvar (.there .here) : Expr (.num :: .num :: F) .num) from
    (less_eq _ _).symm]
  unfold A2 earlier
  rw [← forallTop]
  congr 1
  rw [push_wk, push_wk, wk_none]
  change _ = (cl (place less (two v0 v1)) _).imp (cl (place (reach φ) (two v0 v2)) _)
  rw [cl_two, cl_two]
  rfl

end Q5Bounds.Iterate
