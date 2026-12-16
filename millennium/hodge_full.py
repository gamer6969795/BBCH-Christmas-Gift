"""The full Hodge conjecture (all complex varieties) as an all-inputs halting machine.

Statement. For every smooth projective X over C and every rational class
alpha in H^{2p}(X, Q) of type (p, p), some positive multiple of alpha is a
Q-linear combination of classes of algebraic cycles.

Why this needs a new level. Whether the conjecture reduces to varieties over
Q-bar is open (Maillot-Soule's question; Voisin, Compositio 143 (2007), proves
the reduction for Hodge classes whose Hodge locus is defined over a number
field). A Hodge-locus component defined only over a transcendental field may
contain no algebraic point, so the Pi_2 machine in ``hodge.py`` cannot see it.
Here the complex variety itself is an input.

Arithmetisation, for one complex variety.
* X = X_c in P^n is cut out by equations with complex coefficient vector c.
  Every smooth projective variety over C is isomorphic to such an X_c.
* c is given by a Cauchy name f (|f_k - f_{k+1}| <= 2^-(k+1)), together with a
  rational margin delta and a rational point c' such that the segment [c', c]
  stays at distance >= delta from the discriminant (singular-fibre) locus.
  Every smooth c admits such data.
* alpha is given by rational coordinates in H^{2p}(X_{c'}, Q). X_{c'} has
  rational coefficients, so its cohomology is computed exactly; alpha is
  transported to X_c along the segment (Ehresmann).
* "alpha is Hodge" is Pi_1 in the input (periods against F^{n-p+1} vanish).
* "alpha is algebraic" is Sigma_2 in the input: exists a witness w = (m, cycles
  Z_j with coefficients algebraic over Q(c), given by polynomials over Q[c]
  with Krawczyk-certified isolating boxes, rationals q_j) such that for all
  precisions k the identities Z_j in X_c and m*alpha = sum q_j [Z_j] hold to
  2^-k. Cycles over the algebraic closure of Q(c) suffice because the
  Hilbert-scheme fibre over c is a variety over Q(c).

Normal form. ∃w ∀k Q(w, k)  <=>  ∀h ∃w Q(w, h(w))  (Skolemise the refutation).
So the full conjecture is

    ∀ input (header, f, h)  ∃ n:  [input invalid] or [alpha not Hodge] or
                                   [some w passes the challenge Q(w, h(w))],

a Pi^1_1 sentence. The machine below halts on an input iff that input is not a
counterexample, so it halts on EVERY infinite input iff the full Hodge
conjecture holds.

Primitive status: the Cauchy-name check is EXACT; certified distance to the
discriminant, transported periods and cycle-witness checks are UNAVAILABLE.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import count

from .runtime import STEP, Oracle, PrimitiveUnavailable, untuple, zigzag


# ---------------------------------------------------------------- decoding

def _rational(n: int) -> Fraction:
    a, b = untuple(n, 2)
    return Fraction(zigzag(a), b + 1)


def header(g: Oracle):
    """Discrete part of the input: ambient P^n, equation degrees, p, margin delta,
    rational base point c' and rational coordinates of alpha."""
    n, r, degs, p, d, cp, al = untuple(g(0), 7)
    n, r = n + 1, r + 1
    degrees = [x + 1 for x in untuple(degs, r)]
    N = sum(_monomial_count(n, e) for e in degrees)       # complex coefficients
    delta = Fraction(1, d + 1)
    c_base = [_rational(x) for x in untuple(cp, 2 * N)]   # real/imag parts
    return dict(n=n, degrees=degrees, p=p, N=N, delta=delta,
                c_base=c_base, alpha_code=al)


def _monomial_count(n: int, e: int) -> int:
    from math import comb
    return comb(n + e, e)                                  # monomials of degree e in n+1 vars


def name_term(g: Oracle, N: int, k: int):
    """k-th approximation f_k in Q^{2N} of the coefficient vector c."""
    return [_rational(x) for x in untuple(g(2 * k + 1), 2 * N)]


def challenge(g: Oracle, w: int) -> int:
    """h(w): the precision at which witness w must pass."""
    return g(2 * w + 2)


# ---------------------------------------------------- primitives (spec only)

def segment_too_close(H, approx, k: int) -> bool:
    """True if, using approximation ``approx`` of c (accurate to 2^-k), the
    segment [c', c] is certified to come within delta of the discriminant, or
    |c - c'| > delta/2. Sound; detects every real violation at some k."""
    raise PrimitiveUnavailable("certified distance to the discriminant locus")


def not_hodge_certified(H, approx, k: int) -> bool:
    """True if some period of the transported alpha against F^{n-p+1} is
    certified nonzero using precision 2^-k."""
    raise PrimitiveUnavailable("certified transported periods on X_c")


def witness_passes(H, g: Oracle, w: int, k: int) -> bool:
    """Decode w into (m, cycles over algebraic closure of Q(c), q_j); check
    Krawczyk isolation of the algebraic coefficients, Z_j in X_c, and
    m*alpha = sum q_j [Z_j] via periods, all to precision 2^-k."""
    raise PrimitiveUnavailable("cycle-witness verification over Q(c)-bar")


# ---------------------------------------------------------------- machine

def name_violation(g: Oracle, N: int, k: int) -> bool:
    """EXACT: the Cauchy condition fails between terms k and k+1."""
    a, b = name_term(g, N, k), name_term(g, N, k + 1)
    return max(abs(x - y) for x, y in zip(a, b)) > Fraction(1, 2 ** (k + 1))


def machine(g: Oracle):
    """Halts on input g unless g describes a counterexample.

    Halts on every infinite input iff the full Hodge conjecture holds.
    """
    H = header(g)
    for k in count():
        yield STEP
        if name_violation(g, H["N"], k):
            return "invalid name"
        approx = name_term(g, H["N"], k + 1)
        if segment_too_close(H, approx, k):
            return "invalid margin"
        if not_hodge_certified(H, approx, k):
            return "alpha is not a Hodge class"
        if witness_passes(H, g, k, challenge(g, k)):   # witness w = k, once
            return ("alpha is algebraic", k)
