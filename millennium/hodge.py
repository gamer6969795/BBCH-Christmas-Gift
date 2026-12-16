"""Hodge conjecture for varieties over Q-bar, as a Pi_2 beeping machine.

Statement encoded. For every smooth projective variety X defined over Q-bar,
every p, and every alpha in H^{2p}(X, Q): if alpha is of type (p, p), then some
positive multiple of alpha is a Q-linear combination of classes of algebraic
cycles.

Scope. The full conjecture ranges over all complex varieties, an uncountable
domain. No unconditional reduction to Q-bar is known to me (Voisin derives one
from the assumption that Hodge classes are absolute), so this machine encodes
the Q-bar version only. A proof of the full conjecture implies it; a
counterexample found here is a counterexample to the full conjecture.

Arithmetisation.
* X ranges over finite systems of homogeneous equations with algebraic
  coefficients; smoothness and dimension are decidable (Jacobian criterion and
  Groebner bases over a number field).
* H^{2p}(X, Q) has a computable rational basis: X(C) admits an effective
  semialgebraic triangulation.
* "alpha is of type (p, p)" iff alpha lies in F^p, iff integral(alpha ^ omega) = 0
  for a basis omega of F^{n-p+1} H^{2n-2p}. Those are computable periods, so the
  condition is Pi_1 and its failure is Sigma_1.
* "alpha is algebraic" is Sigma_1: Hilbert schemes of X are defined over Q-bar
  and cycle classes are locally constant in families, so if a cycle exists then
  one over Q-bar does. A witness is (m, Z_i, q_i) with m*alpha = sum q_i [Z_i],
  checked exactly in the triangulated cohomology.

So the statement is  forall (X, p, alpha) exists s.
  [a period integral is certified nonzero at precision s]  or
  [a cycle witness of size <= s checks out],
which is Pi_2.

Primitive status: none of the primitives below exists in a Python library I
can use here, so each raises PrimitiveUnavailable with its exact specification.
The control flow is the encoding; the primitives are the work to be done.
"""
from __future__ import annotations

from itertools import count

from .runtime import BEEP, STEP, PrimitiveUnavailable, untuple


# ------------------------------------------------------------ primitives

def variety(i: int):
    """i-th smooth projective variety over Q-bar (every one appears, up to
    isomorphism). Spec: decode i into (n, equations with coefficients in a
    number field given by a minimal polynomial and root isolation); return None
    unless the scheme is smooth, projective, geometrically irreducible."""
    raise PrimitiveUnavailable("variety enumeration with smoothness test over Q-bar")


def cohomology_rank(X, p: int) -> int:
    """dim H^{2p}(X, Q), via an effective semialgebraic triangulation of X(C)."""
    raise PrimitiveUnavailable("Betti numbers via semialgebraic triangulation")


def not_hodge_certified(X, p: int, alpha, bits: int) -> bool:
    """True if some period integral of alpha against a basis of
    F^{n-p+1} H^{2n-2p}(X) is certified nonzero at precision 2^-bits."""
    raise PrimitiveUnavailable("certified period integrals (Hodge-type test)")


def algebraic_witness(X, p: int, alpha, size: int) -> bool:
    """True if there are m >= 1, codimension-p subvarieties Z_i over Q-bar and
    rationals q_i, all of description size <= size, with
    m * alpha = sum q_i [Z_i] in H^{2p}(X, Q)."""
    raise PrimitiveUnavailable("cycle class computation in triangulated cohomology")


def rational_vector(code: int, dim: int):
    """Exact rational vector from a natural number (every vector appears)."""
    from fractions import Fraction
    from .runtime import zigzag
    parts = untuple(code, 2 * dim) if dim else ()
    return [Fraction(zigzag(parts[2 * k]), parts[2 * k + 1] + 1) for k in range(dim)]


# ---------------------------------------------------------------- machine

def _instance(rest):
    i, p, a = untuple(rest, 3)
    X = variety(i)
    if X is None:
        return
    b = cohomology_rank(X, p)
    alpha = rational_vector(a, b)
    if not any(alpha):
        return                                           # 0 is algebraic
    for s in count():
        yield STEP
        if not_hodge_certified(X, p, alpha, s) or algebraic_witness(X, p, alpha, s):
            return


def machine(skip_unavailable: bool = False, skipped: list | None = None):
    """Beeps forever iff the Hodge conjecture holds for all X over Q-bar."""
    for idx in count():
        yield STEP
        try:
            yield from _instance(idx)
        except PrimitiveUnavailable as exc:
            if not skip_unavailable:
                raise
            if skipped is not None:
                skipped.append((idx, str(exc)))
            continue
        yield BEEP
