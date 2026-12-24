import Q5Bounds.Iterate.Chained
import Q5Bounds.Q5.Lower.Cantor

/-! # The bound in the standard fast-growing hierarchy

`Hierarchy.fast` is the repo's hierarchy: f₀(n) = n+1, successors iterate n+1
times, ω[n] = n+1. Dropping M from F gives the finite levels f_j, so
q(5) > f_{N₀}(N₀) ≥ f_ω(N₀ - 1). -/
namespace Q5Bounds.Iterate
open Q5 Q5.Lower FiniteTable Hierarchy Hierarchy.Term

/-- Finite levels: std 0 x = x+1, std (j+1) x = (std j)^[x+1] x. -/
def std : Nat → Nat → Nat
  | 0, x => x + 1
  | j+1, x => (std j)^[x+1] x

theorem iter_ge {g : Nat → Nat} (hg : ∀ y, y < g y) (x : Nat) : ∀ n, x ≤ g^[n] x
  | 0 => le_rfl
  | n+1 => by
    rw [Function.iterate_succ_apply']
    exact (iter_ge hg x n).trans (hg _).le

theorem iter_more {g : Nat → Nat} (hg : ∀ y, y < g y) (x : Nat) {a b : Nat} (h : a ≤ b) :
    g^[a] x ≤ g^[b] x := by
  obtain ⟨c, rfl⟩ := Nat.exists_eq_add_of_le h
  rw [Nat.add_comm, Function.iterate_add_apply]
  exact iter_ge hg _ c

theorem std_gt (j x : Nat) : x < std j x := by
  induction j generalizing x with
  | zero => exact Nat.lt_succ_self x
  | succ j ih =>
    change x < (std j)^[x+1] x
    rw [Function.iterate_succ_apply']
    exact Nat.lt_of_le_of_lt (iter_ge ih x x) (ih _)

theorem std_mono (j : Nat) : Monotone (std j) := by
  induction j with
  | zero => intro a b h; exact Nat.succ_le_succ h
  | succ j ih =>
    intro a b h
    change (std j)^[a+1] a ≤ (std j)^[b+1] b
    exact (iter_more (std_gt j) a (Nat.succ_le_succ h)).trans ((ih.iterate (b+1)) h)

theorem iter_le {g G : Nat → Nat} (mg : Monotone g) (le : ∀ y, g y ≤ G y) (x : Nat) :
    ∀ n, g^[n] x ≤ G^[n] x
  | 0 => le_rfl
  | n+1 => by
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
    exact (mg (iter_le mg le x n)).trans (le _)

theorem std_le_F (j x : Nat) : std j x ≤ F j x := by
  induction j generalizing x with
  | zero => exact Nat.succ_le_succ (le_max_left _ _)
  | succ j ih => exact iter_le (std_mono j) ih x (x+1)

theorem fast_copies (k : Nat) : fast (copies zero zero k) = std k := by
  induction k with
  | zero => rfl
  | succ k ih => funext n; rw [copies, fast_succ, ih]; rfl

/-- f_ω(n) = f_{n+1}(n). -/
theorem fast_omega (n : Nat) : fast (omegaTower 1) n = std (n+1) n := by
  have h : omegaTower 1 = add zero (add zero zero) := rfl
  rw [h, fast_limit]
  change fast (copies zero zero (n+1)) n = _
  rw [fast_copies]

theorem fgh_le (N : Nat) (pos : 0 < N) :
    fast (omegaTower 1) (N - 1) ≤ std N N ∧ std N N ≤ F N N := by
  refine ⟨?_, std_le_F N N⟩
  rw [fast_omega, Nat.sub_add_cancel pos]
  exact std_mono N (Nat.sub_le N 1)

theorem expand_pos (S : Nat) : 0 < expand S := Nat.two_pow_pos _

set_option exponentiation.threshold 512 in
/-- Standard-FGH form of `q5_iterated_of`, with N₀ = 2^2^2^symbolLimit. -/
theorem q5_fgh_of {k : Nat} (hk : k + 5 ≤ 2^256 + 106)
    (valid : Frontend.Source.Deduction Frontend.Source.Forcing.Realize.Critical.context
      Frontend.Source.Forcing.Realize.Critical.conclusion k k) (h : ∃ d, 32 ≤ period d 1) :
    ∃ d64 q13 q11 : Nat,
      IsLeast {d | (tables d).mul (thresholdRow (tables d)) 64 ≠ 0} d64 ∧
      IsLeast {d | 2^17 ≤ period d 13} q13 ∧
      IsLeast {d | 32 ≤ period d 11} q11 ∧
      fast (omegaTower 1) (expand symbolLimit - 1) ≤ std (expand symbolLimit) (expand symbolLimit) ∧
      std (expand symbolLimit) (expand symbolLimit) + 2 < d64 ∧
      d64 < q13 ∧ q13 < q11 ∧ q11 < q5 h := by
  obtain ⟨d64,q13,q11,w,r,t,b,rest⟩ := q5_iterated_of hk valid h
  obtain ⟨l1, l2⟩ := fgh_le (expand symbolLimit) (expand_pos _)
  exact ⟨d64,q13,q11,w,r,t,l1,Nat.lt_of_le_of_lt (Nat.add_le_add_right l2 2) b,rest⟩

end Q5Bounds.Iterate

#print axioms Q5Bounds.Iterate.q5_fgh_of


