"""Periodic Navier-Stokes global regularity as a Pi_3 (BBBB) machine.

Statement encoded (Clay formulation B, zero forcing). Every smooth
divergence-free initial velocity u0 on the torus (R/Z)^3 has a global smooth
solution.

Arithmetisation.
* Tao (arXiv:0710.1604) proved this is equivalent to a uniform bound: there is
  a non-decreasing F with ||u(T)||_{H^1} <= F(||u0||_{H^1}) for all 0 < T <= 1
  and all smooth solutions.
* Any norm equivalent to H^1 gives an equivalent statement (F just changes).
  This file uses N(u)^2 = sum_k (1 + |k|^2)(|a_k|^2 + |b_k|^2), which is exactly
  rational on rational data.
* Local H^1 well-posedness lets the data range over divergence-free
  trigonometric polynomials with rational coefficients (a countable dense set):
  a bound on that set passes to all smooth data by continuity of the
  data-to-solution map on the common existence interval.
* For fixed data, "the bound F fails before time 1" (including blow-up) is
  Sigma_1: a validated-numerics computation of the solution eventually
  certifies N(u(t)) > F.

So the statement is  forall A exists F forall (u0, t): no violation, i.e.
forall A. Sigma_2(A): Pi_3, one level above Aaronson's beeping machines.

Machine. M_A is a beeping machine that quasihalts iff some F works for data
of size <= A: it starts with F = 1, searches all (data, time, precision) for a
certified violation, and on finding one beeps, doubles F and restarts the scan.
``machine()`` feeds M_0, M_1, ... into the cell-indexed combiner ``bbbb``, so
it 2-quasihalts (every tape cell beeped at finitely often) iff periodic
Navier-Stokes global regularity holds.

Primitive status:
  rational divergence-free data and its exact norm ........ EXACT (below)
  certified violation N(u(t)) > F via validated numerics .. UNAVAILABLE
"""
from __future__ import annotations

from fractions import Fraction
from itertools import count

from .runtime import BEEP, STEP, PrimitiveUnavailable, bbbb, untuple, zigzag


# ------------------------------------------------------------ exact data

def _mode(i: int):
    """Bijection N -> half-space of Z^3 \\ {0} (one of each pair +-k)."""
    seen = 0
    for r in count(1):                                   # shells |k|_inf = r
        shell = [(x, y, z)
                 for x in range(-r, r + 1) for y in range(-r, r + 1) for z in range(-r, r + 1)
                 if max(abs(x), abs(y), abs(z)) == r and (x, y, z) > (0, 0, 0)]
        if i < seen + len(shell):
            return shell[i - seen]
        seen += len(shell)


def _cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _perp_basis(k):
    """Two integer vectors spanning the plane orthogonal to k."""
    v = (1, 0, 0) if (k[1], k[2]) != (0, 0) else (0, 1, 0)
    e1 = _cross(k, v)
    return e1, _cross(k, e1)


def _rational(n: int) -> Fraction:
    a, b = untuple(n, 2)
    return Fraction(zigzag(a), b + 1)


def initial_datum(i: int) -> dict:
    """i -> {k: (a_k, b_k)} for u0 = sum a_k cos(2 pi k.x) + b_k sin(2 pi k.x),
    with a_k, b_k rational vectors orthogonal to k (so div u0 = 0). Every
    rational divergence-free trigonometric polynomial appears."""
    length, code = untuple(i, 2)
    entries = untuple(code, 5 * length) if length else ()
    data: dict = {}
    for e in range(length):
        m, c1, c2, c3, c4 = entries[5 * e:5 * e + 5]
        k = _mode(m)
        e1, e2 = _perp_basis(k)
        x1, x2, x3, x4 = (_rational(c) for c in (c1, c2, c3, c4))
        a = tuple(x1 * e1[j] + x2 * e2[j] for j in range(3))
        b = tuple(x3 * e1[j] + x4 * e2[j] for j in range(3))
        if k in data:
            pa, pb = data[k]
            a = tuple(p + q for p, q in zip(pa, a))
            b = tuple(p + q for p, q in zip(pb, b))
        data[k] = (a, b)
    return data


def norm_sq(data: dict) -> Fraction:
    """N(u0)^2, exact (equivalent to the H^1 norm squared)."""
    return sum(((1 + sum(c * c for c in k)) *
                (sum(x * x for x in a) + sum(x * x for x in b))
                for k, (a, b) in data.items()), Fraction(0))


def time_point(i: int) -> Fraction:
    """Rationals in (0, 1], each appearing."""
    a, b = untuple(i, 2)
    return Fraction(min(a, b) + 1, max(a, b) + 1)


# --------------------------------------------------- unavailable primitive

def violation_certified(data: dict, t: Fraction, F: int, bits: int) -> bool:
    """True if validated numerics at precision ``bits`` prove that the solution
    starting from ``data`` either leaves the existence region before time t or
    has N(u(t)) > F. Must be sound; must succeed for some ``bits`` whenever the
    violation is real (smooth solutions on compact intervals have bounded
    norms, so rigorous Galerkin enclosures with tail estimates converge)."""
    if not data:
        return False                     # u = 0 solves NS for all time: EXACT
    raise PrimitiveUnavailable("rigorous (interval) Navier-Stokes integrator")


# ---------------------------------------------------------------- machines

def M(A: int):
    """Beeping machine: quasihalts iff some F bounds every solution with
    N(u0) <= A on (0, 1]."""
    F = 1
    while True:
        for idx in count():
            yield STEP
            d, t, s = untuple(idx, 3)
            data = initial_datum(d)
            if norm_sq(data) > A * A:
                continue
            if violation_certified(data, time_point(t), F, s):
                yield BEEP
                F *= 2
                break                                    # rescan from the start


def machine(chunk: int = 1):
    """2-quasihalts iff periodic Navier-Stokes global regularity holds."""
    return bbbb(M, chunk=chunk)
