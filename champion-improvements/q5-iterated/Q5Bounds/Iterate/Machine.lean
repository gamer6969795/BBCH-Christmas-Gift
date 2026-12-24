import Q5Bounds.Q5.Lower.Frontend.Costed
import Q5Bounds.Foundation.Logic.FirstOrder.FreshVariable

/-! # Deductions with explicit environments

Every formula is a closed template `c` whose bound slots are filled by an
environment `ρ` of open terms. Opening a binder pushes a term, and lifting a
hypothesis weakens the environment, so no substitution is ever computed. -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open Q5Bounds.Frontend
open Q5Bounds.Frontend.Source (Deduction)

variable {B F : Ctx} {s : Kind}

abbrev Slots (B F : Ctx) := VariableSubstitution language B [] F

abbrev none' : Slots [] F := VariableSubstitution.empty

abbrev push (x : Expr F s) (ρ : Slots B F) : Slots (s :: B) F := VariableSubstitution.cons x ρ

def cl (c : Formula language B []) (ρ : Slots B F) : Form F :=
  c.substituteMapped ρ VariableSubstitution.empty

def wk (s : Kind) (ρ : Slots B F) : Slots B (s :: F) := fun e => (ρ e).weakenFree s

theorem weakenFree_eq {B : Ctx} (p : Formula language B F) (s : Kind) :
    p.weakenFree s = p.substituteMapped (σ := language) VariableSubstitution.boundId
      (VariableSubstitution.of_renaming (fun j => .there j)) :=
  (@Formula.substituteMapped_of_renaming language B F (s::F) (fun j => .there j) p).symm

theorem weakenFree_term {B : Ctx} {i : Kind} (t : FirstOrder.Term language B F i) (s : Kind) :
    t.weakenFree s = t.substituteMapped (σ := language) VariableSubstitution.boundId
      (VariableSubstitution.of_renaming (fun j => .there j)) :=
  (@Term.substituteMapped_of_renaming language B F (s::F) (fun j => .there j) i t).symm

theorem cl_weak (c : Formula language B []) (ρ : Slots B F) (s : Kind) :
    (cl c ρ).weakenFree s = cl c (wk s ρ) := by
  rw [weakenFree_eq, cl, Formula.substituteMapped_comp, cl]
  congr 1
  · funext i e; exact (weakenFree_term _ s).symm
  · funext i e; cases e

theorem push_wk (x : Expr F s) (ρ : Slots B F) (t : Kind) :
    @wk (s :: B) F t (push x ρ) = @push (s := s) B (t :: F) (x.weakenFree t) (wk t ρ) := by
  funext i e; cases e <;> rfl

def vac (B F : Ctx) : VariableSubstitution language [] B F := fun e => nomatch e

/-- The body of a binder, with the outer environment lifted. -/
def under (c : Formula language (s :: B) []) (ρ : Slots B F) : Formula language [s] F :=
  c.substituteMapped (VariableSubstitution.liftBound s ρ) (vac [s] F)

theorem cl_all (c : Formula language (s :: B) []) (ρ : Slots B F) :
    cl (.forallE s c) ρ = .forallE s (under c ρ) := by
  unfold cl under
  rw [Formula.substituteMapped]
  congr 2
  funext i e; cases e

theorem cl_ex (c : Formula language (s :: B) []) (ρ : Slots B F) :
    cl (.existsE s c) ρ = .existsE s (under c ρ) := by
  unfold cl under
  rw [Formula.substituteMapped]
  congr 2
  funext i e; cases e

theorem rank_under (c : Formula language (s :: B) []) (ρ : Slots B F) :
    formulaRank (under c ρ) = formulaRank c := by
  have h := formulaRank_subst c (Substitution.map (targetBound := [s]) (targetFree := F) (fun e => VariableSubstitution.liftBound s ρ e) (vac [s] F))
  exact h

theorem cl_inst (c : Formula language (s :: B) []) (ρ : Slots B F) (x : Expr F s) :
    (under c ρ).instantiateTop x =
      cl c (push x ρ) := by
  change (Formula.substituteMapped _ _ (Formula.substituteMapped _ _ _)) = _
  rw [Formula.substituteMapped_comp, cl]
  congr 1
  · funext i e
    cases e with
    | here => rfl
    | there e => exact Term.instantiateTop_weakenBound x (ρ e)
  · funext i e; cases e

theorem open_term {i : Kind} (t : Expr F i) :
    (t.weakenBound s).substituteMapped
      (VariableSubstitution.instantiateTop (FreshVariable.newest (σ := language) (free := F) s))
      (VariableSubstitution.of_renaming (fun j => .there j)) = t.weakenFree s := by
  have a := Term.substituteMapped_weakenBound s
    (VariableSubstitution.boundId (σ := language) (bound := []) (free := s :: F))
    (VariableSubstitution.of_renaming (fun j => .there j)) t
  have b := congrArg (fun u => Term.instantiateTop u (FreshVariable.newest (σ := language) (free := F) s)) a
  dsimp only at b
  rw [Term.instantiateTop_weakenBound, ← weakenFree_term] at b
  rw [← b]
  change _ = Term.substituteMapped _ _ _
  rw [Term.substituteMapped_comp]
  congr 1
  funext i e; cases e with
  | here => rfl
  | there e => cases e

theorem cl_open (c : Formula language (s :: B) []) (ρ : Slots B F) :
    Formula.openBoundTop (σ := language) s (under c ρ) =
      cl c (push (.fvar .here) (wk s ρ)) := by
  unfold Formula.openBoundTop under
  rw [Formula.substituteMapped_comp, cl]
  congr 1
  · funext i e
    cases e with
    | here => rfl
    | there e => exact open_term (ρ e)
  · funext i e; cases e

theorem rank_cl (c : Formula language B []) (ρ : Slots B F) : formulaRank (cl c ρ) = formulaRank c :=
  formulaRank_subst c (.map ρ VariableSubstitution.empty)

variable {Γ : Assumptions F} {k d r e : Nat} {p q t : Form F}

theorem allE {c : Formula language (s :: B) []} {ρ : Slots B F}
    (h : Deduction Γ (cl (.forallE s c) ρ) k d) (x : Expr F s) (hr : formulaRank c + 3 ≤ k) :
    Deduction Γ (cl c (push x ρ)) k (d+1) := by
  rw [cl_all] at h
  have a := Deduction.allEBound h x
  rw [cl_inst] at a
  refine a.enlarge (max_le le_rfl ?_) le_rfl
  exact (Nat.add_le_add_right (rank_under c ρ).le _).trans hr

theorem allI {c : Formula language (s :: B) []} {ρ : Slots B F}
    (h : Deduction (liftHyps s Γ) (cl c (push (.fvar .here) (wk s ρ))) k d)
    (hr : formulaRank c + 2 ≤ k) : Deduction Γ (cl (.forallE s c) ρ) k (d+1) := by
  rw [← cl_open] at h
  have a := Deduction.allI h
  rw [Formula.forallFreeTop_openBoundTop, ← cl_all] at a
  refine a.enlarge (max_le le_rfl ?_) le_rfl
  rw [cl_open, rank_cl]; exact hr

theorem exI {c : Formula language (s :: B) []} {ρ : Slots B F} (x : Expr F s)
    (h : Deduction Γ (cl c (push x ρ)) k d) (hr : max (sortRank s) (formulaRank c) + 2 ≤ k) :
    Deduction Γ (cl (.existsE s c) ρ) k (d+1) := by
  rw [← cl_inst] at h
  rw [cl_ex]
  refine (Deduction.exIBound _ x h).enlarge (max_le le_rfl ?_) le_rfl
  exact (Nat.add_le_add_right (max_le_max le_rfl (rank_under c ρ).le) _).trans hr

theorem exE {c : Formula language (s :: B) []} {ρ : Slots B F}
    (h : Deduction Γ (cl (.existsE s c) ρ) k d)
    (b : Deduction (cl c (push (.fvar .here) (wk s ρ)) :: liftHyps s Γ) (q.weakenFree s) k e)
    (hr : max (formulaRank c) (formulaRank q + 1) + 4 ≤ k) :
    Deduction Γ q k (max d (e+3) + 1) := by
  rw [← cl_open] at b
  have h' : Deduction Γ ((Formula.openBoundTop (σ := language) s (under c ρ)).existsFreeTop s) k d := by
    rw [Formula.existsFreeTop_openBoundTop, ← cl_ex]; exact h
  refine (Deduction.exE h' b).enlarge ?_ le_rfl
  rw [cl_open, rank_cl]
  omega

theorem orE (h : Deduction Γ (p.disj q) k d) (l : Deduction (p :: Γ) t k e)
    (u : Deduction (q :: Γ) t k r)
    (hr : max (formulaRank p) (max (formulaRank q) (formulaRank t)) + 8 ≤ k) :
    Deduction Γ t k (max d (max e r) + 6) := by
  obtain ⟨a,ar,ah⟩ := h
  obtain ⟨b,br,bh⟩ := l
  obtain ⟨c,cr,ch⟩ := u
  refine ⟨a.orE b c,?_,?_⟩
  · simp only [Proof.orE,Proof.rank,formulaRank]; omega
  · simp only [Proof.orE,Proof.height]; omega

theorem mp (f : Deduction Γ (p.imp q) k d) (a : Deduction Γ p k e) :
    Deduction Γ q k (max d e + 1) := (Deduction.mp f a).enlarge (by omega) (by omega)

theorem intro (a : Deduction (p :: Γ) q k d) (hr : max (formulaRank p) (formulaRank q + 1) + 1 ≤ k) :
    Deduction Γ (p.imp q) k (d+1) := (Deduction.intro a).enlarge (max_le le_rfl hr) le_rfl

theorem left (a : Deduction Γ (p.conj q) k d)
    (hr : max (formulaRank p) (formulaRank q) + 3 ≤ k) : Deduction Γ p k (d+1) :=
  (Deduction.left a).enlarge (max_le le_rfl (by simp only [formulaRank]; omega)) le_rfl

theorem right (a : Deduction Γ (p.conj q) k d)
    (hr : max (formulaRank p) (formulaRank q) + 3 ≤ k) : Deduction Γ q k (d+1) :=
  (Deduction.right a).enlarge (max_le le_rfl (by simp only [formulaRank]; omega)) le_rfl

theorem andI (a : Deduction Γ p k d) (b : Deduction Γ q k e)
    (hr : max (formulaRank p) (formulaRank q) + 5 ≤ k) : Deduction Γ (p.conj q) k (max d e + 2) :=
  (Deduction.andI a b).enlarge (by simp only [formulaRank]; omega) (by omega)

theorem hyp (i : Ref Γ p) : Deduction Γ p k 0 := (Deduction.hyp i).enlarge (Nat.zero_le _) le_rfl

theorem useLemma (h : Deduction [] p k d) : Deduction Γ p k (d + Γ.length) := by
  obtain ⟨a,ar,ah⟩ := h
  exact ⟨a.useLemma, by rw [Proof.rank_useLemma]; exact ar, by rw [Proof.height_useLemma]; omega⟩

end Q5Bounds.Iterate
