import Q5Bounds.Iterate.Run

/-! # From the reflection script to a bound on the answer -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Q5.Lower
open Q5Bounds.Frontend.Source (Deduction)
open Replay (localLimit)
open GuardedInput (statement)
open Q5Bounds.Frontend.Source.Forcing.Realize.Critical (Script)

abbrev Rv : Rel2 := NumericalEndpoint.translate (MatrixEval.verifier MatrixEval.reject)

theorem Rv_arith : Arithmetic Rv :=
  MoveDynamicNumericalExit.translatedArithmetic _ (MatrixEval.shape MatrixEval.reject).arithmetic

@[irreducible] def L1 : Nat := 2^256 + 106

theorem L1_eq : L1 = 2^256 + 106 := by unfold L1; rfl

theorem expand_strict {x y : Nat} (h : x < y) : expand x < expand y :=
  Nat.pow_lt_pow_right (by decide)
    (Nat.pow_lt_pow_right (by decide) (Nat.pow_lt_pow_right (by decide) h))

/-- The room between the two limits. -/
theorem room {L0 L : Nat} (hL : L0 < L) (K : Nat) (hK : K ≤ expand L) :
    130 * (localLimit L0 + 6*K + 1000) + 2560*K + 30000 ≤ localLimit L - 9 := by
  have e := expand_strict hL
  let X1 := 10^12 * (expand L0 + 100)^10
  let X2 := 10^12 * (expand L + 100)^10
  have p : (expand L0 + 100)^10 < (expand L + 100)^10 :=
    Nat.pow_lt_pow_left (by omega) (by decide)
  have a : X1 + 40 ≤ X2 := by
    have := Nat.mul_le_mul_left (10^12) (Nat.succ_le_of_lt p)
    simp only [Nat.mul_succ] at this
    show 10^12 * (expand L0 + 100)^10 + 40 ≤ 10^12 * (expand L + 100)^10
    omega
  have b : expand L + 40 ≤ X2 := by
    have q : expand L + 100 ≤ (expand L + 100)^10 := by
      simpa only [Nat.pow_one] using Nat.pow_le_pow_right (show 0 < expand L + 100 by omega)
        (show 1 ≤ 10 by decide)
    show expand L + 40 ≤ 10^12 * (expand L + 100)^10
    have := Nat.le_mul_of_pos_left ((expand L + 100)^10) (show 0 < 10^12 by decide)
    omega
  have c1 : 2^40 * localLimit L0 ≤ localLimit L := by
    change 2^40 * 2^X1 ≤ 2^X2
    rw [← Nat.pow_add]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  have c2 : 2^40 * (expand L + 1) ≤ localLimit L := by
    change 2^40 * (expand L + 1) ≤ 2^X2
    have h1 : expand L + 1 ≤ 2^(expand L) := Nat.lt_two_pow_self
    have h2 : 2^40 * 2^(expand L) ≤ 2^X2 := by
      rw [← Nat.pow_add]; exact Nat.pow_le_pow_right (by decide) (by omega)
    exact (Nat.mul_le_mul_left _ h1).trans h2
  have t : (2:Nat)^40 = 1099511627776 := by decide
  rw [t] at c1 c2
  omega

/-- Given the reflection script, every value of the hierarchy at level and input
`expand L` lies below the table order. -/
theorem iterated_from_script {m B L : Nat} (h : Two.Pays m B) (len : L ≤ B) (hL : L1 < L)
    (D : Script (MatrixEval.verifier MatrixEval.reject)) (paid : RawKernel.cost D ≤ localLimit L1 - 6)
    {b : Nat} (hv : levelRel Rv (expand L) (expand L) b) : b < m := by
  let a := Fixed.setup Q5Bounds.Frontend.Source.Forcing.Realize.Critical.requests
  let K := expand L
  let k := formulaRank (Fixed.assertion a Rv) + 6*K + 900
  obtain ⟨P, pr, ph⟩ := whole Rv a K K b k le_rfl
  have rD := RawKernel.rank_le D
  let final : HilbertDerivation RawKernel.Core []
      (FiniteTest.numeralLaw.imp ((extra Rv K K b).imp (a.imp (statement (answer K b))))) :=
    .modus_ponens D P.emit
  have ce := Q5Bounds.Frontend.Proof.cost_emit P
  have size : RawKernel.cost final ≤ localLimit L - 9 := by
    change max (RawKernel.cost D) (RawKernel.cost P.emit) + 6 ≤ _
    have r := room hL K le_rfl
    unfold Q5Bounds.Frontend.Proof.budget at ce
    have : formulaRank (Fixed.assertion a Rv) ≤ RawKernel.cost D := rD
    have h1 : RawKernel.cost D ≤ localLimit L - 15 := by omega
    have h2 : RawKernel.cost P.emit ≤ localLimit L - 15 := by omega
    have := max_le h1 h2
    omega
  have pos : ∀ m, Positive (read (extra Rv K K b) (empty m) (empty m)) := fun m =>
    positive_sentence _ (extra_arith Rv_arith K K b) (extra_true Rv K K b hv)
  have pr' := install_extra (Q5Bounds.Frontend.Source.Forcing.Realize.Critical.install L) final size pos
  exact run_answer h len pr' (large' L)

end Q5Bounds.Iterate
