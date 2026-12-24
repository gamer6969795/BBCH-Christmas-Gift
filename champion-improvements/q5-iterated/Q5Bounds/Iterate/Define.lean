import Q5Bounds.Compiler.Types
import Q5Bounds.Compiler.Substitution
import Mathlib.Logic.Godel.GodelBetaFunction

/-! # Iterating an arithmetically definable relation

If `φ(x,y)` defines `C`, then `iterate φ` is an arithmetic formula defining
"`v` is reached from `x` by `i` steps of `C`". Sequences use Gödel's β function. -/
namespace Q5Bounds.Iterate
open LaverWA0 YesMetaZFC.Logic YesMetaZFC.Logic.FirstOrder
open CutoffCompactness ScopeCalculus MoveLive
open NumericalEndpoint (standardModel)

abbrev Tm (B : Ctx) := FirstOrder.Term language B [] .num
abbrev Val (B : Ctx) := Assignment standardModel B
abbrev nums (n : Nat) : Ctx := List.replicate n Kind.num

variable {B C : Ctx}

def holds (c : Formula language B []) (β : Val B) : Prop :=
  c.satisfies ⟨β, Assignment.empty⟩

def value (t : Tm B) (β : Val B) : Nat := t.eval (M := standardModel) ⟨β, Assignment.empty⟩

def vac0 (B F : Ctx) : VariableSubstitution language [] B F := fun e => nomatch e

def place (c : Formula language C []) (ρ : VariableSubstitution language C B []) :
    Formula language B [] := c.substituteMapped ρ (vac0 _ [])

theorem holds_place (c : Formula language C []) (ρ : VariableSubstitution language C B [])
    (β : Val B) : holds (place c ρ) β ↔
      holds c (fun e => (ρ e).eval (M := standardModel) ⟨β, Assignment.empty⟩) := by
  refine (Formula.satisfies_substitute (M := standardModel) ⟨β, Assignment.empty⟩
    (.map ρ (vac0 _ [])) c).trans ?_
  apply Iff.of_eq
  apply congrArg (fun e => c.satisfies e)
  apply Env.ext
  · intro _ _; rfl
  · intro _ e; cases e

theorem place_arith (c : Formula language C []) (ρ : VariableSubstitution language C B []) :
    Arithmetic (place c ρ) ↔ Arithmetic c :=
  by
  have h := arithmetic_subst c (Substitution.map (fun e => ρ e) (vac0 B []))
  exact h

theorem place_rank (c : Formula language C []) (ρ : VariableSubstitution language C B []) :
    formulaRank (place c ρ) = formulaRank c :=
  by
  have h := formulaRank_subst c (Substitution.map (fun e => ρ e) (vac0 B []))
  exact h

/-! Terms and slots. -/
def v0 : Tm (.num :: B) := .bvar .here
def v1 {s} : Tm (s :: .num :: B) := .bvar (.there .here)
def v2 {s t} : Tm (s :: t :: .num :: B) := .bvar (.there (.there .here))
def v3 {s t u} : Tm (s :: t :: u :: .num :: B) := .bvar (.there (.there (.there .here)))
def v4 {s t u w} : Tm (s :: t :: u :: w :: .num :: B) := .bvar (.there (.there (.there (.there .here))))
def v5 {s t u w x} : Tm (s :: t :: u :: w :: x :: .num :: B) :=
  .bvar (.there (.there (.there (.there (.there .here)))))
def v6 {s t u w x y} : Tm (s :: t :: u :: w :: x :: y :: .num :: B) :=
  .bvar (.there (.there (.there (.there (.there (.there .here))))))
def tz : Tm B := .app (σ := language) .zero .nil
def ts (x : Tm B) : Tm B := .app (σ := language) .succ (.cons x .nil)
def ta (x y : Tm B) : Tm B := .app (σ := language) .add (.cons x (.cons y .nil))
def tm (x y : Tm B) : Tm B := .app (σ := language) .mul (.cons x (.cons y .nil))

abbrev one (a : Tm B) : VariableSubstitution language [.num] B [] :=
  VariableSubstitution.cons a (vac0 _ [])
abbrev two (a b : Tm B) : VariableSubstitution language [.num,.num] B [] :=
  VariableSubstitution.cons a (one b)
abbrev three (a b c : Tm B) : VariableSubstitution language [.num,.num,.num] B [] :=
  VariableSubstitution.cons a (two b c)
abbrev four (a b c d : Tm B) : VariableSubstitution language [.num,.num,.num,.num] B [] :=
  VariableSubstitution.cons a (three b c d)

abbrev put (n : Nat) (β : Val B) : Val (.num :: B) := @Assignment.push language standardModel B .num n β
abbrev nil' : Val [] := Assignment.empty
abbrev val2 (a b : Nat) : Val [.num,.num] := put a (put b nil')
abbrev val3 (a b c : Nat) : Val [.num,.num,.num] := put a (val2 b c)
abbrev val4 (a b c d : Nat) : Val [.num,.num,.num,.num] := put a (val3 b c d)

abbrev Rel2 := Formula language [.num,.num] []
abbrev Rel3 := Formula language [.num,.num,.num] []

theorem holds_two (c : Rel2) (a b : Tm B) (β : Val B) :
    holds (place c (two a b)) β ↔ holds c (val2 (value a β) (value b β)) := by
  rw [holds_place]
  apply Iff.of_eq; congr 1; funext i e
  cases e with | here => rfl | there e => cases e with | here => rfl | there e => cases e

theorem holds_three (c : Rel3) (a b d : Tm B) (β : Val B) :
    holds (place c (three a b d)) β ↔ holds c (val3 (value a β) (value b β) (value d β)) := by
  rw [holds_place]
  apply Iff.of_eq; congr 1; funext i e
  cases e with
  | here => rfl
  | there e => cases e with | here => rfl | there e => cases e with | here => rfl | there e => cases e

theorem holds_four (c : Formula language [.num,.num,.num,.num] []) (a b d f : Tm B) (β : Val B) :
    holds (place c (four a b d f)) β ↔
      holds c (val4 (value a β) (value b β) (value d β) (value f β)) := by
  rw [holds_place]
  apply Iff.of_eq; congr 1; funext i e
  cases e with
  | here => rfl
  | there e => cases e with
    | here => rfl
    | there e => cases e with | here => rfl | there e => cases e with | here => rfl | there e => cases e

/-- Slots a, b, i, v. The remainder of a modulo (i+1)b+1 is v. -/
def entry : Formula language [.num,.num,.num,.num] [] :=
  .existsE .num (.existsE .num (.conj
    (.equal (v2 : Tm _) (ta (tm v1 (ts (tm (ts v4) v3))) v5))
    (.equal (ta v5 v0) (tm (ts v4) v3))))

theorem entry_arith : Arithmetic entry := ⟨rfl,rfl,rfl,rfl⟩

theorem holds_entry (a b i v : Nat) : holds entry (val4 a b i v) ↔ v = a % ((i+1)*b+1) := by
  change (∃ q r : Nat, a = q * ((i+1)*b+1) + v ∧ v + r = (i+1)*b) ↔ _
  constructor
  · rintro ⟨q,r,rfl,h⟩
    rw [Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt (by omega)]
  · rintro rfl
    have h := Nat.mod_lt a (show 0 < (i+1)*b+1 by omega)
    exact ⟨a / ((i+1)*b+1), (i+1)*b - a % ((i+1)*b+1),
      (by rw [Nat.mul_comm]; exact (Nat.div_add_mod _ _).symm), by omega⟩

/-- Slots x, i, v. -/
def iterate (φ : Rel2) : Rel3 :=
  .existsE .num (.existsE .num (.conj (place entry (four v1 v0 tz v2)) (.conj
    (place entry (four v1 v0 v3 v4))
    (.forallE .num (.forallE .num (.imp (.equal (ts (ta v1 v0)) (v5 : Tm _))
      (.existsE .num (.existsE .num (.conj (place entry (four v5 v4 v3 v1)) (.conj
        (place entry (four v5 v4 (ts v3) v0)) (place φ (two v1 v0))))))))))))

def Steps (C : Nat → Nat → Prop) (x : Nat) : Nat → Nat → Prop
  | 0, v => v = x
  | i+1, v => ∃ u, Steps C x i u ∧ C u v

theorem Steps.path {C : Nat → Nat → Prop} {x i v : Nat} (h : Steps C x i v) :
    ∃ g : Nat → Nat, g 0 = x ∧ g i = v ∧ ∀ k, k < i → C (g k) (g (k+1)) := by
  induction i generalizing v with
  | zero => exact ⟨fun _ => x, rfl, h.symm, fun _ h => absurd h (Nat.not_lt_zero _)⟩
  | succ i ih =>
    obtain ⟨u,a,b⟩ := h
    obtain ⟨g,g0,gi,gs⟩ := ih a
    refine ⟨fun k => if k ≤ i then g k else v, by simp [g0], by simp, ?_⟩
    intro k hk
    by_cases e : k = i
    · subst e
      dsimp only; rw [if_pos le_rfl, if_neg (by omega), gi]; exact b
    · have l : k + 1 ≤ i := by omega
      simp [l, show k ≤ i by omega, gs k (by omega)]

theorem holds_iterate {φ : Rel2} {C : Nat → Nat → Prop} (hφ : ∀ a b, holds φ (val2 a b) ↔ C a b)
    (x i v : Nat) : holds (iterate φ) (val3 x i v) ↔ Steps C x i v := by
  have sem : holds (iterate φ) (val3 x i v) ↔ ∃ a b : Nat, x = a % ((0+1)*b+1) ∧
      v = a % ((i+1)*b+1) ∧ ∀ k r : Nat, k + r + 1 = i → ∃ u w : Nat,
        u = a % ((k+1)*b+1) ∧ w = a % ((k+1+1)*b+1) ∧ C u w := by
    refine exists_congr fun a => exists_congr fun b => and_congr ?_ (and_congr ?_ ?_)
    · exact (holds_four entry _ _ _ _ _).trans (holds_entry ..)
    · exact (holds_four entry _ _ _ _ _).trans (holds_entry ..)
    · refine forall_congr' fun k => forall_congr' fun r => imp_congr Iff.rfl
        (exists_congr fun u => exists_congr fun w => and_congr ?_ (and_congr ?_ ?_))
      · exact (holds_four entry _ _ _ _ _).trans (holds_entry ..)
      · exact (holds_four entry _ _ _ _ _).trans (holds_entry ..)
      · exact (holds_two φ _ _ _).trans (hφ ..)
  rw [sem]
  constructor
  · rintro ⟨a,b,hx,hv,hs⟩
    have go : ∀ k, k ≤ i → Steps C x k (a % ((k+1)*b+1)) := by
      intro k
      induction k with
      | zero => intro _; exact hx.symm
      | succ k ih =>
        intro hk
        obtain ⟨u,w,rfl,rfl,c⟩ := hs k (i-k-1) (by omega)
        exact ⟨_, ih (by omega), c⟩
    rw [hv]; exact go i le_rfl
  · intro h
    obtain ⟨g,g0,gi,gs⟩ := h.path
    let l := (List.range (i+1)).map g
    have look : ∀ k, k ≤ i → g k = (Nat.unbeta l).unpair.1 % ((k+1) * (Nat.unbeta l).unpair.2 + 1) := by
      intro k hk
      have := Nat.beta_unbeta_coe l ⟨k, by simp [l]; omega⟩
      simp only [Nat.beta] at this
      rw [this]; simp [l]
    refine ⟨_,_,g0 ▸ look 0 (Nat.zero_le _),gi ▸ look i le_rfl,?_⟩
    intro k r hk
    exact ⟨_,_,rfl,rfl, by rw [← look k (by omega), ← look (k+1) (by omega)]; exact gs k (by omega)⟩

theorem iterate_arith {φ : Rel2} (h : Arithmetic φ) : Arithmetic (iterate φ) :=
  ⟨rfl,rfl,(place_arith ..).mpr entry_arith,(place_arith ..).mpr entry_arith,rfl,rfl,rfl,rfl,rfl,
    (place_arith ..).mpr entry_arith,(place_arith ..).mpr entry_arith,(place_arith ..).mpr h⟩

theorem iterate_rank (φ : Rel2) : formulaRank (iterate φ) ≤ formulaRank φ + 6 := by
  have e : formulaRank entry = 0 := rfl
  simp only [iterate, formulaRank, place_rank, e, sortRank]
  omega

end Q5Bounds.Iterate
