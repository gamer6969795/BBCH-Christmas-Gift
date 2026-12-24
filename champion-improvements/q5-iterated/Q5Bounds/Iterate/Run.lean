import Q5Bounds.Iterate.Goal
import Q5Bounds.Q5.Lower.Setup
import Q5Bounds.Q5.Lower.FiniteReflection
import Q5Bounds.Q5.Lower.Frontend.GenericZFDCPositive

/-! # Compiling the deduction and running it in a table -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive MoveLive.Source
open Q5Bounds.Q5.Lower
open Q5Bounds.Q5.Lower.FiniteTest
open Replay (localLimit localRoom serviceContext)
open GuardedInput (statement)

private def members : ScopedFinite.Proof [] [] numeralLaw :=
  .allI (.allI (.nuMembers _ _))

private theorem membersCost : ScopedFinite.cost members ≤ 40 := by decide

/-- A true arithmetic sentence is available as a leaf of cost zero. -/
theorem positive_any {a : Sentence language} (h : ∀ m, Positive (read a (empty m) (empty m))) :
    ∀ m (x : MoveEntryOwner.Tuple m []), Positive (read a (empty m) x) := by
  intro m x
  have e : Eq (α := MoveEntryOwner.Tuple m []) x (empty m) := by funext _ j; cases j
  rw [e]; exact h m

theorem grantScoped {a : Sentence language}
    (h : ∀ m (x : MoveEntryOwner.Tuple m []), Positive (read a (empty m) x))
    (m V : Nat) : Scoped [] [] a m V 0 returnFact := by
  intro x s E vs _ _ _ _ frame
  obtain ⟨_,_,rfl,caller,_⟩ := frame.uncons
  refine Checked.grant (h m x) ?_
  intro G _ old proof
  exact Checked.call rfl rfl (old _ _ _ caller) (.ret proof)

theorem install_extra {R : GuardedInput.Relation} {a H : Sentence language} {L : Nat}
    (ready : Install a L)
    (d : HilbertDerivation RawKernel.Core [] (numeralLaw.imp (H.imp (a.imp (statement R)))))
    (size : RawKernel.cost d ≤ localLimit L - 9)
    (pos : ∀ m, Positive (read H (empty m) (empty m))) : ProgramFor R L := by
  obtain ⟨rank,child,j,code,point,below,start⟩ := ready
  obtain ⟨k,fn,le,run⟩ := RawKernel.compile d
  have limit := localRoom L
  have room := Replay.totalRoom L
  unfold cutCost at room
  have full : formulaRank (numeralLaw.imp (H.imp (a.imp (statement R)))) + 1 ≤ capCost L := by
    have := RawKernel.rank_le d
    omega
  have fit1 : formulaRank (H.imp (a.imp (statement R))) + 1 ≤ capCost L := by
    rw [formulaRank] at full; omega
  have fit2 : formulaRank (a.imp (statement R)) + 1 ≤ capCost L := by
    rw [formulaRank] at fit1; omega
  obtain ⟨lit,litRun⟩ := ScopedFinite.compile members
  refine ⟨rank,child,j,twoCuts 0 (twoCuts 0 (twoCuts 0 fn lit (.call 1 [0,2])) returnFact
    (.call 1 [0,2])) code (.call 1 [0,2]),point,below,?_⟩
  intro m s E keep funds services v cont
  let C := serviceContext m j rank child (cutCost (localLimit L+3) 18)
  have localLaw : Build Clock.Only C [] (atForm m (numeralLaw.imp (H.imp (a.imp (statement R))))) k fn := by
    have raw := run m (capCost L) (by omega)
    unfold Scoped at raw
    rw [declarations.emptyBook] at raw
    intro x t G vs stable live money _ frame
    exact raw x t G vs stable live money trivial frame
  have numeral : Build Clock.Only C [] (atForm m numeralLaw) 40 lit := by
    have raw := litRun m (capCost L) 40 (membersCost.trans (by omega)) membersCost
    unfold Scoped at raw
    rw [declarations.emptyBook] at raw
    intro x t G vs stable live money _ frame
    exact raw x t G vs stable live money trivial frame
  have given : Build Clock.Only C [] (atForm m H) 0 returnFact := by
    have raw := grantScoped (positive_any pos) m (capCost L)
    unfold Scoped at raw
    rw [declarations.emptyBook] at raw
    intro x t G vs stable live money _ frame
    exact raw x t G vs stable live money trivial frame
  have l1 := impE (C := C) (S := atForm m numeralLaw) (T := atForm m (H.imp (a.imp (statement R))))
    full localLaw numeral
  have l2 := impE (C := C) (S := atForm m H) (T := atForm m (a.imp (statement R))) fit1 l1 given
  have result := impE (C := C) (S := atForm m a) (T := atForm m (statement R)) fit2 l2 (start m)
  have depth : cutCost (cutCost (cutCost k (cutCost 40 0)) (cutCost 0 0))
      (cutCost (localLimit L - 6) 0) ≤ localLimit L := by
    clear * - limit le size
    unfold cutCost; omega
  exact result (empty m) s E [v] keep (fun {_} i => nomatch i)
    (funds.shorten depth) services (.cons cont .nil)

open Item1SchemaChallenge (sig fullModel)

def numS {B : SortContext sig} : Nat → FirstOrder.Term sig B [] Item1IntrinsicQuantified.N
  | 0 => .app (σ := sig) Item1SchemaChallenge.Func.zero .nil
  | n+1 => .app (σ := sig) Item1SchemaChallenge.Func.succ (.cons (numS n) .nil)

theorem numS_eval {B : SortContext sig} (n : Nat) (η : Env fullModel B []) :
    (numS n : FirstOrder.Term sig B [] Item1IntrinsicQuantified.N).eval η = n := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg Nat.succ ih

/-- The matrix `n = b`. -/
def isValue (b : Nat) : Matrix := .equal (.bvar .here) (numS b)

theorem witnessed_isValue_iff (b : Nat) : witnessed (isValue b) b := by
  have e := numS_eval (B := [Item1IntrinsicQuantified.N]) b
    ((Env.empty (M := fullModel)).pushBound (sort := Item1IntrinsicQuantified.N) b)
  exact e.symm

theorem witnessed_isValue (b n : Nat) : witnessed (isValue b) n → n = b := by
  intro h
  have e := numS_eval (B := [Item1IntrinsicQuantified.N]) b ((Env.empty (M := fullModel)).pushBound (sort := Item1IntrinsicQuantified.N) n)
  exact h.trans e

theorem holds_answer' (a b n : Nat) : GuardedInput.holds (answer a b) n a → n = b := by
  intro h
  have key : ∀ env : Env NumericalEndpoint.standardModel [Kind.num,Kind.num] [], (answer a b).satisfies env →
      env.boundVal (.there .here) = a → env.boundVal .here = b := by
    intro env hs h1
    have hs' : ((v1 : Tm [.num,.num]).eval env = (numeral a : Tm [.num,.num]).eval env) →
        ((v0 : Tm [.num,.num]).eval env = (numeral b : Tm [.num,.num]).eval env) := hs
    rw [numeral_eval, numeral_eval] at hs'
    exact hs' h1
  exact key _ h rfl

theorem large' (L : Nat) : 6 * expand L + 18 ≤ localLimit L := by
  calc
    _ ≤ 6 * (expand L + 100) := by omega
    _ ≤ 10^12 * (expand L + 100)^10 := by
      apply Nat.mul_le_mul (by decide)
      simpa only [Nat.pow_one] using Nat.pow_le_pow_right
        (show 0 < expand L + 100 by omega) (show 1 ≤ 10 by decide)
    _ ≤ localLimit L := Nat.le_of_lt Nat.lt_two_pow_self

/-- Run the compiled program at the input `a0`. Its answer `b0` lies below the table order. -/
theorem run_answer {m B L a0 b0 : Nat} (h : Two.Pays m B) (len : L ≤ B)
    (pr : ProgramFor (answer a0 b0) L) (small : 6*a0 + 18 ≤ localLimit L) : b0 < m := by
  obtain ⟨rank,child,j,code,atRank,sub,producer⟩ := pr
  have hp : RawEndpoint.Bounded (isValue b0) := .eq _ _
  have limit := localRoom L
  have room : localLimit L + 3 ≤ capCost L := by
    have h := Replay.totalRoom L
    unfold cutCost at h
    omega
  have depth : GuardedInput.grade (localLimit L) a0 = localLimit L + 3 := by
    unfold GuardedInput.grade cutCost
    rw [max_eq_left small]
  have rs : formulaRank (statement (answer a0 b0)) ≤ 22 :=
    (statement_rank _).trans (by rw [answer_rank])
  have rp : formulaRank (NumericalEndpoint.translate (isValue b0)) = 0 := rfl
  have widths : GuardedInput.width (answer a0 b0) (isValue b0) ≤ capCost L := by
    unfold GuardedInput.width; rw [rp]; omega
  have installed : GuardedInput.Producer (answer a0 b0) (capCost L) (localLimit L) rank child
      (cutCost (GuardedInput.grade (localLimit L) a0) 18) j code := by
    rw [depth]; exact producer
  have prg := GuardedInput.programAt (z := a0) hp (answer_arith a0 b0)
    (fun n hn => by rw [holds_answer' a0 b0 n hn]; exact witnessed_isValue_iff b0) widths installed
  rw [depth] at prg
  obtain ⟨n,hn,w⟩ := prg.witnessAt hp (by omega) (by rw [rp]; omega) atRank sub
    (below_bill len le_rfl room) h
  rw [← witnessed_isValue b0 n w]
  exact hn

end Q5Bounds.Iterate
