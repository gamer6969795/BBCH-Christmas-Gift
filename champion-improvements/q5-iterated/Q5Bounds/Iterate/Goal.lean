import Q5Bounds.Iterate.Semantics
import Q5Bounds.Q5.Lower.UniformBound

/-! # The deduction handed to the compiler -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open Q5Bounds.Q5.Lower
open GuardedInput (statement output)
open private Q5Bounds.Q5.Lower.GuardedInput.insert from Q5Bounds.Q5.Lower.GuardedInput

variable {F : Ctx} {Γ : Assumptions F} {k d e : Nat} {p q : Form F}

theorem byCases' (l : Deduction (p :: Γ) q k d) (r : Deduction (p.neg :: Γ) q k d)
    (hr : max (formulaRank p) (formulaRank q) + 6 ≤ k) : Deduction Γ q k (d+4) := by
  obtain ⟨a,ar,ah⟩ := l
  obtain ⟨b,br,bh⟩ := r
  refine ⟨Proof.byCases p a b,?_,?_⟩
  · simp only [Proof.byCases,Proof.rank,formulaRank]; omega
  · simp only [Proof.byCases,Proof.height]; omega

theorem absurd' (a : Deduction Γ p k d) (b : Deduction Γ p.neg k d)
    (hr : formulaRank p + formulaRank q + 6 ≤ k) : Deduction Γ q k (d+4) := by
  obtain ⟨u,ur,uh⟩ := a
  obtain ⟨v,vr,vh⟩ := b
  refine ⟨(Proof.contradiction u v).falseE,?_,?_⟩
  · simp only [Proof.falseE,Proof.contradiction,Proof.rank,formulaRank]; omega
  · simp only [Proof.falseE,Proof.contradiction,Proof.height]; omega

theorem refl' (x : Expr F .num) : Deduction Γ (.equal x x) k 0 :=
  ⟨.eqRefl x, Nat.zero_le _, le_rfl⟩

theorem tcl_numeral {B : Ctx} (n : Nat) (σ : Slots B F) : tcl (numeral n : Tm B) σ = numeral n :=
  numeral_subst ..

theorem answer_eq (a b : Nat) (n z : Expr F .num) :
    A2 (answer a b) n z = .imp (.equal z (numeral a)) (.equal n (numeral b)) := by
  unfold A2 answer cl
  simp only [Formula.substituteMapped, numeral_subst]
  rfl

theorem statement_open (R : Rel2) :
    cl (Clock.guard.imp (output R)) (push (.fvar .here) (wk Kind.num (none' (F := [])))) =
      (G (.fvar .here)).imp (cl (output R) (push (.fvar .here) none')) := by
  rw [wk_none]; rfl

theorem output_body (R : Rel2) (n z : Expr F .num) :
    cl ((Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert).conj R) (push n (push z none')) =
      (G n).conj (A2 R n z) := by
  change (cl (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) _).conj (cl R _) = _
  rw [guard_out]; rfl

theorem extra_split (R : Rel2) (K a b : Nat) :
    extra R K a b = (facts R K).conj (A2 (level R K) (numeral a) (numeral b) : Form []) := by
  unfold extra
  rw [← cl_nil (place (level R K) _), cl_two, tcl_numeral, tcl_numeral]

/-- Inside the binder for the input z. -/
theorem answerAt (R : Rel2) (K a b : Nat) {Δ : Assumptions [.num]}
    (cls : Deduction Δ (cl (closed (level R K)) none') k d)
    (lv : Deduction Δ (A2 (level R K) (numeral a) (numeral b)) k d)
    (hk : formulaRank R + 6*K + 100 ≤ k) :
    Deduction Δ (cl (Clock.guard.imp (output (answer a b))) (push (.fvar .here) (wk Kind.num none'))) k (d+40) := by
  have lr := level_rank R K
  rw [statement_open]
  let z : Expr [.num] .num := .fvar .here
  let c0 : Expr [.num] .num := numeral a
  let c1 : Expr [.num] .num := numeral b
  have ro : formulaRank (output (answer a b)) ≤ 15 := by
    have h : formulaRank (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) = 11 := (formulaRank_subst _ _).trans rfl
    simp only [output, formulaRank, h, answer_rank, sortRank]; omega
  have rG : ∀ x : Expr [.num] .num, formulaRank (G x) = 11 := rank_G
  refine intro ?_ (by rw [rank_G, rank_cl]; omega)
  -- the two cases
  let bodyAt (n : Expr [.num] .num) := (G n).conj (A2 (answer a b) n z)
  have pack : ∀ {Θ : Assumptions [.num]} (n : Expr [.num] .num), Deduction Θ (bodyAt n) k (d+30) →
      Deduction Θ (cl (output (answer a b)) (push z none')) k (d+31) := by
    intro Θ n h
    have h' : Deduction Θ (cl ((Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert).conj (answer a b))
        (push n (push z none'))) k (d+30) := by rw [output_body]; exact h
    have hg : formulaRank (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) = 11 :=
      (formulaRank_subst _ _).trans rfl
    exact exI (c := (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert).conj (answer a b)) n h'
      (by simp only [formulaRank, hg, answer_rank, sortRank]; omega)
  have rA : ∀ n : Expr [.num] .num, formulaRank (A2 (answer a b) n z) = 2 := fun n => rank_A2 ..
  refine (byCases' (d := d+35) (p := .equal z c0) ?_ ?_ (by rw [rank_cl]; simp only [formulaRank]; omega)).enlarge le_rfl (by omega)
  · -- z is the input a
    have gz : Deduction (Formula.equal z c0 :: G z :: Δ) (G z) k 0 := hyp (.there .here)
    have g0 := eqG (hyp .here) gz (by omega)
    have g1 := closed_use ((cls.weaken _).weaken _) c0 c1 (g0.enlarge le_rfl (by omega : _ ≤ d+4))
      (((lv.weaken _).weaken _).enlarge le_rfl (by omega : _ ≤ d+4)) (by omega)
    have ans : Deduction (Formula.equal z c0 :: G z :: Δ) (A2 (answer a b) c1 z) k 1 := by
      rw [answer_eq]
      exact intro (refl' c1) (by simp only [formulaRank]; omega)
    exact (pack c1 ((andI g1 ans (by rw [rG, rA]; omega)).enlarge le_rfl
      (by omega))).enlarge le_rfl (by omega)
  · have gz : Deduction ((Formula.equal z c0).neg :: G z :: Δ) (G z) k 0 := hyp (.there .here)
    have ans : Deduction ((Formula.equal z c0).neg :: G z :: Δ) (A2 (answer a b) z z) k 5 := by
      rw [answer_eq]
      refine intro ?_ (by simp only [formulaRank]; omega)
      exact absurd' (hyp .here) (hyp (.there .here)) (by simp only [formulaRank]; omega)
    exact (pack z ((andI gz ans (by rw [rG, rA]; omega)).enlarge le_rfl
      (by omega))).enlarge le_rfl (by omega)

/-- From the reflection script, a deduction that the input `a0` has the answer `b0`. -/
theorem whole (R : Rel2) (a : Sentence language) (K a0 b0 k : Nat)
    (hk : formulaRank (Fixed.assertion a R) + 6*K + 900 ≤ k) :
    Deduction [] ((Fixed.assertion a R).imp (FiniteTest.numeralLaw.imp
      ((extra R K a0 b0).imp (a.imp (statement (answer a0 b0)))))) k (k + 20*K + 200) := by
  have ra : formulaRank a + 1 ≤ formulaRank (Fixed.assertion a R) ∧
      formulaRank (statement R) + 2 ≤ formulaRank (Fixed.assertion a R) := by
    simp only [Fixed.assertion, formulaRank]; omega
  have rR : formulaRank R + 4 ≤ formulaRank (statement R) := by
    have hg : formulaRank (Clock.guard.substitute Q5Bounds.Q5.Lower.GuardedInput.insert) = 11 :=
      (formulaRank_subst _ _).trans rfl
    simp only [statement, output, formulaRank, sortRank, hg]; omega
  have lr := level_rank R K
  have er := extra_rank R K a0 b0
  have fr := facts_rank R K
  have sr : formulaRank (statement (answer a0 b0)) ≤ 22 := statement_rank _ |>.trans (by rw [answer_rank])
  let A : Form [] := Fixed.assertion a R
  let H : Form [] := extra R K a0 b0
  let Γ0 : Assumptions [] := [a, H, FiniteTest.numeralLaw, A]
  have len : Γ0.length = 4 := rfl
  have rH : formulaRank H ≤ formulaRank R + 24 + 6*K := er
  have rA : formulaRank A = formulaRank (Fixed.assertion a R) := rfl
  have rn : formulaRank FiniteTest.numeralLaw = 6 := rfl
  have hA : Deduction Γ0 A k 0 := hyp (.there (.there (.there .here)))
  have hN : Deduction Γ0 (N []) k 0 := hyp (.there (.there .here))
  have hH : Deduction Γ0 ((facts R K).conj (A2 (level R K) (numeral a0) (numeral b0) : Form [])) k 0 := by
    rw [← extra_split]; exact hyp (.there .here)
  have hS : Deduction Γ0 (statement R) k 2 := mp (mp hA hN) (hyp .here)
  have hf := left hH (by rw [rank_A2]; omega)
  have hl := right hH (by rw [rank_A2]; omega)
  have ch := chain R K (k := k) (by omega)
  rw [show hyps R K = [statement R, facts R K, N []] by simp only [hyps, cl_nil]] at ch
  have cls := apply3 ch (hS.enlarge (e := 2) le_rfl (by omega)) (hf.enlarge (e := 2) le_rfl (by omega))
    (hN.enlarge (e := 2) le_rfl (by omega))
    (by rw [rank_N, rank_cl]; have := closed_rank (level R K); omega)
  have cls' := cls.lift Kind.num
  rw [weak0] at cls'
  have hl' := hl.lift Kind.num
  rw [weak2, numeral_weaken, numeral_weaken] at hl'
  have body := answerAt R K a0 b0 (cls'.enlarge le_rfl (e := k + 20*K + 13) (by
      rw [len]; omega))
    (hl'.enlarge le_rfl (by omega)) (by omega)
  have all := allI (c := Clock.guard.imp (output (answer a0 b0))) (ρ := none') body
    (by have sr' : formulaRank (Clock.guard.imp (output (answer a0 b0))) + 2 ≤ 22 := sr
        omega)
  rw [show cl (Formula.forallE Kind.num (Clock.guard.imp (output (answer a0 b0)))) (none' (F := [])) =
    statement (answer a0 b0) from cl_nil _] at all
  have i1 := intro all (by omega)
  have i2 := intro i1 (by simp only [formulaRank]; omega)
  have i3 := intro i2 (by simp only [formulaRank, rn]; omega)
  have i4 := intro i3 (by simp only [formulaRank, rn]; omega)
  exact i4.enlarge le_rfl (by omega)

end Q5Bounds.Iterate
