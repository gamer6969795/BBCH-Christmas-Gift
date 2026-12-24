import Q5Bounds.Iterate.Machine
import Q5Bounds.Iterate.Define
import Q5Bounds.Q5.Lower.Frontend.CodeGroundGuard

/-! # Facts about guarded numbers in the environment calculus -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend Q5Bounds.Frontend.CodeInduction
open Q5Bounds.Frontend.Source (Deduction)
open RawEventualStage (numeralLaw)
open Q5Bounds.Q5.Lower

variable {B C F : Ctx} {s : Kind} {Γ : Assumptions F} {k d e : Nat}

/-- Evaluate a template term in an environment. -/
def tcl {i : Kind} (t : FirstOrder.Term language B [] i) (σ : Slots B F) : Expr F i :=
  t.substituteMapped σ VariableSubstitution.empty

theorem cl_place (c : Formula language C []) (ρ : VariableSubstitution language C B [])
    (σ : Slots B F) : cl (place c ρ) σ = cl c (fun e => tcl (ρ e) σ) := by
  unfold cl place
  rw [Formula.substituteMapped_comp]
  congr 1
  funext i e; cases e

def A1 (c : Formula language [.num] []) (x : Expr F .num) : Form F := cl c (push x none')
def A2 (c : Rel2) (x y : Expr F .num) : Form F := cl c (push x (push y none'))
def A3 (c : Rel3) (x y z : Expr F .num) : Form F := cl c (push x (push y (push z none')))

theorem cl_one (c : Formula language [.num] []) (a : Tm B) (σ : Slots B F) :
    cl (place c (one a)) σ = A1 c (tcl a σ) := by
  rw [cl_place, A1]; congr 1; funext i e
  cases e with | here => rfl | there e => cases e

theorem cl_two (c : Rel2) (a b : Tm B) (σ : Slots B F) :
    cl (place c (two a b)) σ = A2 c (tcl a σ) (tcl b σ) := by
  rw [cl_place, A2]; congr 1; funext i e
  cases e with | here => rfl | there e => cases e with | here => rfl | there e => cases e

theorem cl_three (c : Rel3) (a b t : Tm B) (σ : Slots B F) :
    cl (place c (three a b t)) σ = A3 c (tcl a σ) (tcl b σ) (tcl t σ) := by
  rw [cl_place, A3]; congr 1; funext i e
  cases e with
  | here => rfl
  | there e => cases e with | here => rfl | there e => cases e with | here => rfl | there e => cases e

theorem wk_none (s : Kind) : @wk [] F s none' = @none' (s :: F) := by funext i e; cases e

theorem weak0 (c : Formula language [] []) :
    (cl c (none' (F := F))).weakenFree s = cl c none' := by rw [cl_weak, wk_none]
theorem weak1 (c : Formula language [.num] []) (x : Expr F .num) :
    (A1 c x).weakenFree s = A1 c (x.weakenFree s) := by
  unfold A1; rw [cl_weak, push_wk, wk_none]
theorem weak2 (c : Rel2) (x y : Expr F .num) :
    (A2 c x y).weakenFree s = A2 c (x.weakenFree s) (y.weakenFree s) := by
  unfold A2; rw [cl_weak, push_wk, push_wk, wk_none]
theorem weak3 (c : Rel3) (x y z : Expr F .num) :
    (A3 c x y z).weakenFree s = A3 c (x.weakenFree s) (y.weakenFree s) (z.weakenFree s) := by
  unfold A3; rw [cl_weak, push_wk, push_wk, push_wk, wk_none]

/-- The guard of a numerical term. -/
abbrev G (x : Expr F .num) : Form F := A1 Clock.guard x

theorem A1_inst {E : Ctx} (c : Formula language [.num] []) (x : Expr E .num) (σ : Actual E F) :
    inst (A1 c x) σ = A1 c (x.substituteMapped VariableSubstitution.boundId σ) := by
  change Formula.substituteMapped _ _ (Formula.substituteMapped _ _ _) = _
  rw [Formula.substituteMapped_comp, A1, cl]
  congr 1
  · funext i e; cases e with | here => rfl | there e => cases e
  · funext i e; cases e

theorem G_eq (x : Expr F .num) : G x = RawAccessibleNames.guard (nu x) := by
  let σ : Actual [Kind.num] F := VariableSubstitution.cons x VariableSubstitution.empty
  have a : G (.fvar .here : Expr [Kind.num] .num) = RawAccessibleNames.guard (nu (.fvar .here)) := rfl
  have b := congrArg (fun p => inst p σ) a
  dsimp only at b
  rw [subst_guard] at b
  exact (A1_inst Clock.guard (.fvar .here) σ).symm.trans b

theorem rank_G (x : Expr F .num) : formulaRank (G x) = 11 := by rw [G_eq]; exact rank_guard _

theorem abs_num {i : Kind} (x : Expr F i) :
    (x.weakenFree Kind.num).substituteMapped
      (VariableSubstitution.abstractBound (σ := language) Kind.num)
      VariableSubstitution.abstractFreeTop = x.weakenBound Kind.num := by
  induction x using Term.rec (motive_2 := fun k (a : Arguments language [] F k) =>
    (a.weakenFree Kind.num).substituteMapped (VariableSubstitution.abstractBound (σ := language) Kind.num)
      VariableSubstitution.abstractFreeTop = a.weakenBound Kind.num) with
  | bvar i => cases i
  | fvar => rfl
  | app f a ih => exact congrArg (Term.app f) ih
  | nil => rfl
  | cons x a ih jh => exact congrArg₂ Arguments.cons ih jh

def less : Rel2 := .existsE .num (.equal (ta v1 (ts v0)) (v2 : Tm _))
theorem less_eq (x y : Expr F .num) : A2 less x y = numLess x y := by
  change (Formula.existsE Kind.num (.equal (.app (σ := language) .add
    (.cons (x.weakenBound Kind.num) (.cons (.app (σ := language) .succ (.cons (.bvar .here) .nil)) .nil)))
    (y.weakenBound Kind.num)) : Form F) = _
  rw [← abs_num x, ← abs_num y]
  rfl

theorem rank_A1 (c : Formula language [.num] []) (x : Expr F .num) :
    formulaRank (A1 c x) = formulaRank c := rank_cl _ _
theorem rank_A2 (c : Rel2) (x y : Expr F .num) : formulaRank (A2 c x y) = formulaRank c := rank_cl _ _
theorem rank_A3 (c : Rel3) (x y z : Expr F .num) :
    formulaRank (A3 c x y z) = formulaRank c := rank_cl _ _

/-- a ≤ b, as a disjunction. -/
def upto : Rel2 := .disj (place less (two v0 v1)) (.equal (v1 : Tm _) v0)
theorem upto_eq (x y : Variable F Kind.num) :
    A2 upto (.fvar x) (.fvar y) = Numeric.upTo x y := by
  have h : A2 upto (.fvar x : Expr F .num) (.fvar y) =
    Formula.disj (cl (place less (two v0 v1)) (push (.fvar x) (push (.fvar y) none')))
      (.equal (.fvar y) (.fvar x)) := rfl
  rw [h, cl_two]
  exact congrArg (fun p => Formula.disj p _) (less_eq _ _)

abbrev N (F : Ctx) : Form F := numeralLaw F

theorem rank_N : formulaRank (N F) = 6 := rfl

/-- Use a two-premise lemma at any context. -/
theorem apply2 {p q r : Form F} (h : Deduction [p,q] r k d) (a : Deduction Γ p k e)
    (b : Deduction Γ q k e)
    (hr : max (formulaRank p) (max (formulaRank q) (formulaRank r)) + 4 ≤ k) :
    Deduction Γ r k (max e (d + Γ.length + 2) + 2) := by
  have i := intro (intro h (by omega)) (by simp only [formulaRank]; omega)
  exact (mp (mp (useLemma (Γ := Γ) i) b) a).enlarge le_rfl (by omega)

theorem down (x y : Variable F Kind.num) (n : Deduction Γ (N F) k d)
    (g : Deduction Γ (G (.fvar y)) k d) (l : Deduction Γ (A2 upto (.fvar x) (.fvar y)) k d)
    (hk : 200 ≤ k) (hd : 300 ≤ d) (hf : F.length ≤ 12) (hg : Γ.length ≤ 40) :
    Deduction Γ (G (.fvar x)) k (d + 8) := by
  have a := Numeric.guardedRoot (Γ := [A2 upto (.fvar x) (.fvar y), G (.fvar y), N F]) x y
    (.there (.there .here)) (by rw [← G_eq]; exact .there .here)
    (k := 0) (d := 0) (by rw [← upto_eq]; exact Deduction.hyp .here)
  rw [← G_eq] at a
  have r2 : formulaRank (A2 upto (.fvar x) (.fvar y : Expr F .num)) = 0 := (rank_A2 ..).trans rfl
  have i := intro (k := k) (intro (k := k) (intro (k := k)
    (a.enlarge (r := k) (e := 180) (by omega) (by simp only [List.length_cons, List.length_nil]; omega))
    (by rw [r2, rank_G]; omega)) (by simp only [formulaRank, r2, rank_G]; omega))
    (by simp only [formulaRank, r2, rank_G, rank_N]; omega)
  exact (mp (mp (mp (useLemma (Γ := Γ) i) n) g) l).enlarge le_rfl (by omega)

theorem up (x : Expr F .num) (n : Deduction Γ (N F) k d) (g : Deduction Γ (G x) k d)
    (hk : 300 ≤ k) (hd : 300 ≤ d) (hg : Γ.length ≤ 40) :
    Deduction Γ (G (.app (σ := language) .succ (.cons x .nil))) k (d + 8) := by
  have a := SetProof.GroundMatrix.Guards.successor (Γ := [N F]) .here x
  have i := intro (k := k) (a.enlarge (r := k) (e := 200) (by omega) (by simp only [List.length_cons, List.length_nil]; omega))
    (by simp only [formulaRank, rank_N, rank_guard]; omega)
  have b := mp (useLemma (Γ := Γ) i) n
  unfold SetProof.GroundMatrix.Guards.I at b
  rw [← G_eq, ← G_eq] at b
  exact (mp b g).enlarge le_rfl (by omega)

end Q5Bounds.Iterate
