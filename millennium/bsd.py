"""Birch and Swinnerton-Dyer, full form over Q, as a Pi_2 beeping machine.

For every elliptic curve E/Q, with r = rank E(Q):
  (1) r = ord_{s=1} L(E, s);
  (2) Sha(E/Q) is finite;
  (3) L^(r)(E,1)/r! = Omega * Reg * |Sha| * prod c_p / |E(Q)_tors|^2.

Why it is Pi_2 (see README for the full argument):
* "rank >= n" is Sigma_1 (n independent points); "ord >= n" is Pi_1 (vanishing
  of the first n derivatives at s = 1, computable reals).
* Given r, |Sha[m]| = |Sel_m| / (m^r |E(Q)_tors[m]|), and Sel_m is computable.
* Sha is torsion, so (2)+(3) say  sup_m |Sha[m!]| = S_an  with
  S_an = L^(r)(1)/r! / (Omega Reg prod c_p / |tors|^2).  "<=" is Pi_1 and
  ">= S_an - eps for all eps" is Pi_2. A bounded sup of integers equal to S_an
  forces S_an to be an integer and Sha to be finite of that order.
* A wrong guess for r is escaped by finding r+1 independent points (Sigma_1).

Instance types, interleaved: W1 (rank >= n => ord >= n), W2 (ord >= n =>
rank >= n), S1 (|Sha[m!]| <= S_an), S2 (sup >= S_an - eps). Each instance ends
with a beep, a halt (W1 refuted) or an endless search (W2/S1/S2 refuted).
The machine beeps forever iff full BSD holds for all E/Q.

Primitive status (backend: PARI/GP through cypari2):
  curves, rational points, exact torsion checks ......... EXACT
  L-derivatives, heights, independence threshold ........ NUMERIC (high
      precision, error estimated by recomputing at two precisions; not
      interval-certified)
  ellbsd constant Omega*prod c_p/|tors|^2 ............... NUMERIC
  saturation index bound for r >= 1 ..................... UNAVAILABLE
  |Sel_m| for m >= 2 .................................... UNAVAILABLE
"""
from __future__ import annotations

from functools import lru_cache
from itertools import count
from math import factorial

from .runtime import BEEP, STEP, PrimitiveUnavailable, untuple, zigzag

try:
    import cypari2
    pari = cypari2.Pari()
    pari.allocatemem(512 * 10 ** 6, silent=True)
except ImportError:  # pragma: no cover
    pari = None


# ------------------------------------------------------------ primitives

def curve_coeffs(i: int):
    """i -> (A, B) for y^2 = x^3 + A x + B; every E/Q has such a model."""
    a, b = untuple(i, 2)
    A, B = zigzag(a), zigzag(b)
    return (A, B) if 4 * A ** 3 + 27 * B ** 2 != 0 else None


@lru_cache(maxsize=256)
def _E(AB):
    return pari.ellinit(list(AB))


@lru_cache(maxsize=256)
def _Linit(AB):
    return pari.lfuninit(_E(AB), [1, 0, 0])   # L-data near s = 1


def points(AB, s: int):
    """Rational points with naive height <= s+1 (EXACT)."""
    return list(pari.ellratpoints(_E(AB), s + 1))


def L_derivative(AB, j: int, bits: int):
    """(value, error estimate) for L^(j)(E, 1). NUMERIC."""
    vals = []
    for b in (bits + 32, bits + 64):
        pari.set_real_precision_bits(b)
        vals.append(float(pari.lfun(_E(AB), 1, j)) if bits < 900
                    else pari.lfun(_E(AB), 1, j))
    v = vals[1]
    err = abs(vals[1] - vals[0]) + 2.0 ** -(bits + 16)
    return v, err


def nonzero_certified(AB, j: int, bits: int) -> bool:
    v, err = L_derivative(AB, j, bits)
    return abs(v) > 2.0 ** -bits + err


def is_torsion(AB, P) -> bool:
    return int(pari.ellorder(_E(AB), P)) > 0          # EXACT over Q


def independent(AB, pts) -> bool:
    """Decide independence mod torsion.

    Dependence is certified EXACTLY: an integer relation is guessed with LLL
    (lindep) and checked by exact point arithmetic. Independence is NUMERIC:
    the regulator is computed at two precisions and must exceed four times
    their difference plus a margin.
    """
    if not pts:
        return True
    n = len(pts)
    weights = [pari.sqrt(pari.prime(k + 1)) for k in range(n)]
    for bits in (128, 256, 512, 1024, 2048):
        dets, M = [], None
        for b in (bits + 64, 2 * bits + 64):
            pari.set_real_precision_bits(b)
            M = pari.ellheightmatrix(pari.ellinit(list(AB)), pts)
            dets.append(pari.matdet(M))
        if abs(dets[1]) > 4 * abs(dets[1] - dets[0]) + pari(2) ** -(bits // 2):
            return True
        v = [sum(weights[k] * M[k, i] for k in range(n)) for i in range(n)]
        rel = [int(c) for c in pari.lindep(v)]
        if any(rel):
            E = _E(AB)
            Q = [0]
            for c, P in zip(rel, pts):
                Q = pari.elladd(E, Q, pari.ellmul(E, P, c))
            if is_torsion(AB, Q):
                return False
    raise PrimitiveUnavailable("independence undecided at 2048 bits")


def independent_subset(AB, pts, n: int):
    """Greedy maximal independent subset, truncated to n points."""
    chosen = []
    for P in pts:
        if len(chosen) == n:
            break
        if not is_torsion(AB, P) and independent(AB, chosen + [P]):
            chosen.append(P)
    return chosen if len(chosen) == n else None


def saturated_regulator(AB, Q):
    """Reg_E from an independent r-tuple Q, assuming r = rank. Needs a proven
    bound on the index [E(Q) : <Q>] (Siksek / Cremona-Prickett-Siksek)."""
    if not Q:
        return 1.0
    raise PrimitiveUnavailable(
        "rigorous saturation index bound (needs a canonical-height lower "
        "bound; not in PARI)")


def bsd_constant(AB) -> float:
    """Omega * prod c_p / |tors|^2, so that BSD reads L^(r)/r! = c * Reg * |Sha|."""
    pari.set_real_precision_bits(128)
    return float(pari.ellbsd(_E(AB)))


def sha_m_order(AB, r: int, m: int) -> int:
    """|Sha[m]| = |Sel_m| / (m^r |tors[m]|), valid when r is the true rank."""
    if m == 1:
        return 1
    raise PrimitiveUnavailable(f"|Sel_{m}| for E = {AB} (m-Selmer groups, m >= 2)")


def S_an(AB, r: int, Q, bits: int):
    """(value, error) of the analytic order of Sha."""
    v, err = L_derivative(AB, r, bits)
    denom = factorial(r) * bsd_constant(AB) * saturated_regulator(AB, Q)
    return v / denom, err / denom + 2.0 ** -40


# ---------------------------------------------------------------- machine

def _instance(kind, rest):
    """One instance. Returns a halt reason, or None if it is verified (beep)."""
    if kind == 0:                                    # W1: rank >= n => ord >= n
        i, n, q, jj, p = untuple(rest, 5)
        AB = curve_coeffs(i)
        if AB is not None and n >= 1:
            j = jj % n
            if independent_subset(AB, points(AB, q), n) is not None:
                v, err = L_derivative(AB, j, p + 8)
                if abs(v) > 2.0 ** -(p + 8) + err:
                    return ("W1 refuted: rank >= n but L^(j)(1) != 0", AB, n, j)
        return None

    if kind == 1:                                    # W2: ord >= n => rank >= n
        i, n = untuple(rest, 2)
        AB = curve_coeffs(i)
        if AB is not None:
            for s in count():
                yield STEP
                if independent_subset(AB, points(AB, s), n) is not None:
                    break
                if any(nonzero_certified(AB, j, s + 8) for j in range(n)):
                    break
        return None

    if kind == 2:                                    # S1: |Sha[m!]| <= S_an
        i, r, q, m, p = untuple(rest, 5)
        AB = curve_coeffs(i)
        Q = independent_subset(AB, points(AB, q), r) if AB else None
        if Q is not None:
            h = sha_m_order(AB, r, factorial(m))
            val, err = S_an(AB, r, Q, p + 8)
            if not h <= val + err + 2.0 ** -p:
                for s in count():                    # escape: rank > r
                    yield STEP
                    if independent_subset(AB, points(AB, s), r + 1):
                        break
        return None

    i, r, q, e = untuple(rest, 4)                    # S2: sup |Sha[m!]| >= S_an - eps
    AB = curve_coeffs(i)
    Q = independent_subset(AB, points(AB, q), r) if AB else None
    if Q is not None:
        for s in count():
            yield STEP
            if independent_subset(AB, points(AB, s), r + 1):
                break
            val, err = S_an(AB, r, Q, e + s + 8)
            if any(sha_m_order(AB, r, factorial(m)) > val + err - 2.0 ** -e
                   for m in range(1, s + 1)):
                break
    return None


def machine(skip_unavailable: bool = False, skipped: list | None = None):
    """Beeps forever iff full BSD holds for every E/Q.

    With ``skip_unavailable=True`` an instance that needs a missing primitive is
    skipped *without* a beep and recorded in ``skipped``. That is a partial
    exploration for testing, not the encoding.
    """
    if pari is None:
        raise PrimitiveUnavailable("pip install cypari2")
    for idx in count():
        yield STEP
        try:
            res = yield from _instance(idx % 4, idx // 4)
        except PrimitiveUnavailable as exc:
            if not skip_unavailable:
                raise
            if skipped is not None:
                skipped.append((idx, str(exc)))
            continue
        if res is not None:
            return res
        yield BEEP
