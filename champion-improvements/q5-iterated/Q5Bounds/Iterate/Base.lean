import Q5Bounds.Iterate.Induct
import Q5Bounds.Q5.Lower.GuardedInput

/-! # The base level: one use of reflection -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open RawEventualStage (numeralLaw)
open Q5Bounds.Q5.Lower
open GuardedInput (statement output)
open private Q5Bounds.Q5.Lower.GuardedInput.insert from Q5Bounds.Q5.Lower.GuardedInput

variable {F : Ctx} {Γ : Assumptions F} {k d e : Nat}

/-- Slots w, z. Whenever `R(n,z)`, `w ≤ n`. -/
def under' (R : Rel2) : Rel2 :=
  .forallE .num (.imp (place R (two v0 v2)) (place upto (two v1 v0)))

/-- Slots w, x. `w = x`, or `w` is a lower bound for the answers at some `z ≤ x`. -/
def core (R : Rel2) : Rel2 :=
  .disj (.equal (v1 : Tm _) v0) (.existsE .num (.conj (place upto (two v0 v2)) (place (under' R) (two v1 v0))))

/-- Slots x, v. `v = w+1` for such a `w`. -/
def base (R : Rel2) : Rel2 :=
  .existsE .num (.conj (.equal (ts v0) (v2 : Tm _)) (place (core R) (two v0 v1)))

theorem holds_upto (a b : Nat) : holds upto (val2 a b) ↔ a ≤ b := by
  change (holds (place less (two v0 v1)) (val2 a b) ∨ b = a) ↔ _
  rw [holds_two]
  refine (or_congr (holds_less a b) Iff.rfl).trans ?_
  omega

theorem holds_base (R : Rel2) (x v : Nat) : holds (base R) (val2 x v) ↔
    ∃ w : Nat, w + 1 = v ∧ (x = w ∨ ∃ z, z ≤ x ∧ ∀ n, holds R (val2 n z) → w ≤ n) := by
  refine exists_congr fun w => and_congr Iff.rfl ?_
  refine (holds_two (core R) v0 v1 (put w (val2 x v))).trans ?_
  refine or_congr Iff.rfl (exists_congr fun z => and_congr ?_ ?_)
  · exact (holds_two upto v0 v2 _).trans (holds_upto _ _)
  · refine (holds_two (under' R) v1 v0 _).trans (forall_congr' fun n => imp_congr ?_ ?_)
    · exact holds_two R v0 v2 _
    · exact (holds_two upto v1 v0 _).trans (holds_upto _ _)

theorem upto_arith : Arithmetic upto := ⟨(place_arith ..).mpr ⟨rfl,rfl⟩,rfl⟩

theorem base_arith {R : Rel2} (h : Arithmetic R) : Arithmetic (base R) :=
  ⟨rfl,rfl,(place_arith ..).mpr ⟨rfl,rfl,(place_arith ..).mpr upto_arith,
    (place_arith ..).mpr ⟨rfl,(place_arith ..).mpr h,(place_arith ..).mpr upto_arith⟩⟩⟩

theorem rank_upto : formulaRank upto = 0 := rfl
theorem under_rank (R : Rel2) : formulaRank (under' R) ≤ formulaRank R + 4 := by
  simp only [under', formulaRank, place_rank, rank_upto]; omega
theorem core_rank (R : Rel2) : formulaRank (core R) ≤ formulaRank R + 4 := by
  have := under_rank R
  simp only [core, formulaRank, place_rank, rank_upto, sortRank]; omega
theorem base_rank (R : Rel2) : formulaRank (base R) ≤ formulaRank R + 4 := by
  have := core_rank R
  simp only [base, formulaRank, place_rank, sortRank]; omega

theorem statement_rank (R : Rel2) : formulaRank (statement R) ≤ formulaRank R + 20 := by
  have h : formulaRank (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) = 11 :=
    (formulaRank_subst _ _).trans rfl
  simp only [statement, output, formulaRank, h, rank_cg, sortRank]; omega

theorem guard_out (n z : Expr F .num) :
    cl (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) (push n (push z none')) = G n := by
  change Formula.substituteMapped _ _ (Formula.substituteMapped _ _ _) = _
  rw [Formula.substituteMapped_comp, G, A1, cl]
  congr 1
  · funext i e; cases e with | here => rfl | there e => cases e
  · funext i e; cases e

/-- The case where `w` bounds the answers at `z ≤ x` from below. -/
theorem lowCase {R : Rel2} {w z x : Variable F Kind.num}
    (N0 : Deduction Γ (N F) k d) (S : Deduction Γ (cl (statement R) none') k d)
    (gx : Deduction Γ (G (.fvar x)) k d)
    (l : Deduction Γ (A2 upto (.fvar z) (.fvar x)) k d)
    (u : Deduction Γ (A2 (under' R) (.fvar w) (.fvar z)) k d)
    (hk : formulaRank R + 400 ≤ k) (hd : 300 ≤ d) (hf : F.length ≤ 10) (hg : Γ.length ≤ 30) :
    Deduction Γ (G (.fvar w)) k (d+60) := by
  have ur := under_rank R
  have sr := statement_rank R
  have gz := down z x N0 gx l (by omega) hd (by omega) (by omega)
  unfold statement at sr
  rw [formulaRank] at sr
  have a := allE S (.fvar z) (by omega)
  have a' : Deduction Γ ((G (.fvar z)).imp (cl (output R) (push (.fvar z) none'))) k (d+1) := a
  have o := mp a' gz
  have or' : formulaRank (output R) ≤ formulaRank R + 20 := by
    rw [formulaRank] at sr; omega
  unfold output at o or'
  rw [formulaRank] at or'
  refine (exE (e := d+30) o ?_ (by rw [rank_G]; omega)).enlarge le_rfl (by omega)
  rw [weak1]
  let q := cl ((Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert).conj R)
    (push (.fvar .here) (wk Kind.num (push (.fvar z) none')))
  have h : Deduction (q :: liftHyps .num Γ) ((G (.fvar .here)).conj
      (A2 R (.fvar .here) (.fvar (.there z)))) k 0 := by
    have h0 : Deduction (q :: liftHyps .num Γ) ((cl (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert)
        (push (.fvar .here) (wk Kind.num (push (.fvar z) none')))).conj
        (cl R (push (.fvar .here) (wk Kind.num (push (.fvar z) none'))))) k 0 := hyp .here
    rw [push_wk, wk_none, guard_out] at h0
    exact h0
  have gn := left h (by rw [rank_G, rank_A2]; omega)
  have rn := right h (by rw [rank_G, rank_A2]; omega)
  have u1 := carry u Kind.num q
  have n1 := carry N0 Kind.num q
  rw [weak2] at u1
  have ur2 := ur
  unfold under' at ur2
  rw [formulaRank] at ur2
  have b := allE u1 (.fvar .here) (by omega)
  have b' : Deduction (q :: liftHyps .num Γ)
      ((cl (place R (two v0 v2)) (push (.fvar .here) (push (.fvar (.there w)) (push (.fvar (.there z)) none')))).imp
      (cl (place upto (two v1 v0)) (push (.fvar .here) (push (.fvar (.there w)) (push (.fvar (.there z)) none')))))
      k (d+2+1) := b
  rw [cl_two, cl_two] at b'
  have t := mp b' rn
  have n1' : Deduction (q :: liftHyps .num Γ) (N (.num :: F)) k (d+8) := n1.enlarge le_rfl (by omega)
  exact (down (.there w) .here n1' (gn.enlarge le_rfl (by omega)) (t.enlarge le_rfl (by omega))
    (by omega) (by omega) (by simp only [List.length_cons]; omega)
    (by simp only [liftHyps, List.length_cons, List.length_map]; omega)).enlarge le_rfl (by omega)

theorem coreCase {R : Rel2} {w x : Variable F Kind.num}
    (N0 : Deduction Γ (N F) k d) (S : Deduction Γ (cl (statement R) none') k d)
    (gx : Deduction Γ (G (.fvar x)) k d) (c : Deduction Γ (A2 (core R) (.fvar w) (.fvar x)) k d)
    (hk : formulaRank R + 400 ≤ k) (hd : 300 ≤ d) (hf : F.length ≤ 9) (hg : Γ.length ≤ 28) :
    Deduction Γ (G (.fvar w)) k (d+90) := by
  have cr := core_rank R
  have ur := under_rank R
  let body : Rel3 := .conj (place upto (two v0 v2)) (place (under' R) (two v1 v0))
  have rb : formulaRank body ≤ formulaRank R + 4 := by
    simp only [body, formulaRank, place_rank, rank_upto]; omega
  let P := cl (.existsE .num body) (push (.fvar w : Expr F .num) (push (.fvar x) none'))
  have c' : Deduction Γ ((Formula.equal (.fvar x) (.fvar w)).disj P) k d := c
  have rp : formulaRank P ≤ formulaRank R + 4 := by
    rw [rank_cl, formulaRank]; simp only [sortRank]; omega
  refine (orE c' (eqG (hyp .here) (gx.weaken _) (by omega)) (r := d+80) ?_ (by
    rw [rank_G]; simp only [formulaRank]; omega)).enlarge le_rfl (by omega)
  refine (exE (c := body) (e := d+70) (hyp .here) ?_ (by rw [rank_G]; omega)).enlarge le_rfl (by omega)
  rw [weak1]
  let q := cl body (push (.fvar .here) (wk Kind.num (push (.fvar w : Expr F .num) (push (.fvar x) none'))))
  have n2 := carry (N0.weaken P) Kind.num q
  have s2 := carry (S.weaken P) Kind.num q
  have g2 := carry (gx.weaken P) Kind.num q
  rw [weak0] at s2
  rw [weak1] at g2
  have h : Deduction (q :: liftHyps .num (P :: Γ)) ((A2 upto (.fvar .here) (.fvar (.there x))).conj
      (A2 (under' R) (.fvar (.there w)) (.fvar .here))) k 0 := by
    have h0 : Deduction (q :: liftHyps .num (P :: Γ)) ((cl (place upto (two v0 v2))
        (push (.fvar .here) (wk Kind.num (push (.fvar w : Expr F .num) (push (.fvar x) none'))))).conj
        (cl (place (under' R) (two v1 v0)) (push (.fvar .here) (wk Kind.num
          (push (.fvar w : Expr F .num) (push (.fvar x) none')))))) k 0 := hyp .here
    rw [cl_two, cl_two] at h0
    exact h0
  have l := left h (by rw [rank_A2, rank_A2, rank_upto]; omega)
  have u := right h (by rw [rank_A2, rank_A2, rank_upto]; omega)
  have n2' : Deduction (q :: liftHyps .num (P :: Γ)) (N (.num :: F)) k (d+3) := n2
  exact (lowCase (d := d+3) (w := .there w) (z := .here) (x := .there x) n2' s2 g2
    (l.enlarge le_rfl (by omega)) (u.enlarge le_rfl (by omega)) hk (by omega)
    (by simp only [List.length_cons]; omega)
    (by simp only [liftHyps, List.length_cons, List.length_map]; omega)).enlarge le_rfl (by omega)

theorem closed_base (R : Rel2) :
    Deduction [cl (statement R) none', N []] (cl (closed (base R)) none')
      (formulaRank R + 500) 500 := by
  have br := base_rank R
  have cr := core_rank R
  have sr := statement_rank R
  let x : Expr [.num,.num] .num := .fvar (.there .here)
  let v : Expr [.num,.num] .num := .fvar .here
  let Γ : Assumptions [.num,.num] := [A2 (base R) x v, G x, cl (statement R) none', N _]
  let body : Rel3 := .conj (.equal (ts v0) (v2 : Tm _)) (place (core R) (two v0 v1))
  have rb : formulaRank body ≤ formulaRank R + 4 := by
    simp only [body, formulaRank, place_rank]; omega
  let K := formulaRank R + 500
  let q := cl body (push (.fvar .here) (wk Kind.num (push x (push v none'))))
  have h0 : Deduction Γ (cl (.existsE .num body) (push x (push v none'))) K 0 := hyp .here
  have main : Deduction (q :: liftHyps .num Γ) (G (v.weakenFree Kind.num)) K 440 := by
    have n1 : Deduction (q :: liftHyps .num Γ) (N [.num,.num,.num]) K 302 :=
      (carry (hyp (Γ := Γ) (.there (.there (.there .here)))) Kind.num q).enlarge le_rfl (by omega)
    have s1 := (carry (hyp (Γ := Γ) (k := K) (.there (.there .here))) Kind.num q).enlarge
      (e := 302) le_rfl (by omega)
    rw [weak0] at s1
    have g1 := (carry (hyp (Γ := Γ) (k := K) (.there .here)) Kind.num q).enlarge
      (e := 302) le_rfl (by omega)
    rw [weak1] at g1
    have h : Deduction (q :: liftHyps .num Γ) ((Formula.equal
        (.app (σ := language) .succ (.cons (.fvar .here) .nil)) (v.weakenFree Kind.num)).conj
        (cl (place (core R) (two v0 v1)) (push (.fvar .here) (wk Kind.num (push x (push v none')))))) K 0 :=
      hyp .here
    rw [cl_two] at h
    have e1 := left h (by rw [rank_A2]; simp only [formulaRank]; omega)
    have c1 := right h (by rw [rank_A2]; simp only [formulaRank]; omega)
    have gw := coreCase (d := 302) (w := .here) (x := .there (.there .here)) n1 s1 g1
      (c1.enlarge le_rfl (by omega)) (by omega) (by omega) (by simp only [List.length_cons, List.length_nil]; omega)
      (by simp only [Γ, liftHyps, List.length_cons, List.length_map, List.length_nil]; omega)
    have gs := up _ (d := 392) (n1.enlarge le_rfl (by omega)) (gw.enlarge le_rfl (by omega)) (by omega) (by omega)
      (by simp only [Γ, liftHyps, List.length_cons, List.length_map, List.length_nil]; omega)
    exact (eqG e1 gs (by omega)).enlarge le_rfl (by omega)
  rw [G, ← weak1] at main
  have out := exE h0 main (by rw [rank_G]; omega)
  have i1 := intro out (by rw [rank_A2, rank_G]; omega)
  have i2 := intro i1 (by simp only [formulaRank, rank_A2, rank_G]; omega)
  rw [closed_eq] at i2
  let Γ0 : Assumptions [] := [cl (statement R) none', N []]
  have ctx : liftHyps Kind.num (liftHyps Kind.num Γ0) = [cl (statement R) none', N [.num,.num]] := by
    change [((cl (statement R) none').weakenFree Kind.num).weakenFree Kind.num,
      ((N []).weakenFree Kind.num).weakenFree Kind.num] = _
    rw [weak0, weak0]; rfl
  have i3 : Deduction (liftHyps Kind.num (liftHyps Kind.num Γ0))
      (cl (.imp (gd v1) (.imp (place (base R) (two v1 v0)) (gd v0)))
        (push (.fvar .here) (wk Kind.num (push (.fvar .here) (wk Kind.num none'))))) K 480 := by
    rw [ctx, wk_none, push_wk, wk_none]
    exact i2.enlarge le_rfl (by omega)
  exact (allI (allI i3 (by simp only [formulaRank, place_rank, rank_cg]; omega))
    (by simp only [formulaRank, place_rank, rank_cg]; omega)).enlarge le_rfl (by omega)

end Q5Bounds.Iterate
