"""Poincaré conjecture as a Pi_1 halting machine.

Statement. Every closed, simply connected 3-manifold is homeomorphic to S^3.

Arithmetisation.
* Every closed 3-manifold has a triangulation, and homeomorphic triangulated
  3-manifolds are PL-homeomorphic (Moise), so it is enough to range over
  finite gluings of tetrahedra.
* "This gluing is a closed 3-manifold" is decidable (vertex links are spheres,
  no edge is glued to itself in reverse); Regina's ``isValid``/``isClosed``.
* "pi_1 is trivial" is Sigma_1: a certificate is coset enumeration of the
  trivial subgroup closing with one coset within some coset limit k.
* "is S^3" is decidable (Rubinstein; Thompson); Regina's ``isSphere``.

So the statement is  forall (T, k): [T closed and certificate(T, k)] -> S3(T),
a Pi_1 sentence. The machine halts iff a counterexample exists. Since Perelman
proved the conjecture, this machine provably never halts.
"""
from __future__ import annotations

from itertools import count

from .runtime import pi1, untuple
from .todd_coxeter import certifies_trivial, word_from_terms

try:
    import regina
except ImportError:  # pragma: no cover
    regina = None


def _face_matchings(faces):
    """All perfect matchings of a list of faces."""
    if not faces:
        yield []
        return
    first, rest = faces[0], faces[1:]
    for i, other in enumerate(rest):
        for m in _face_matchings(rest[:i] + rest[i + 1:]):
            yield [(first, other)] + m


def gluings():
    """Every gluing of n = 1, 2, 3, ... tetrahedra (duplicates allowed).

    Each item is (n, [(tet, face, adj_tet, perm), ...]). Every closed
    triangulated 3-manifold appears, up to isomorphism, at least once.
    """
    s4 = [regina.Perm4.S4[i] for i in range(24)]
    perms = {(f, g): [p for p in s4 if p[f] == g]
             for f in range(4) for g in range(4)}
    for n in count(1):
        faces = [(t, f) for t in range(n) for f in range(4)]
        for matching in _face_matchings(faces):
            choices = [perms[(a[1], b[1])] for a, b in matching]

            def assign(i, acc):
                if i == len(matching):
                    yield list(acc)
                    return
                (t, f), (u, g) = matching[i]
                for p in choices[i]:
                    acc.append((t, f, u, p))
                    yield from assign(i + 1, acc)
                    acc.pop()

            for g in assign(0, []):
                yield n, g


class _LazyList:
    """Index into an infinite generator, materialising items as needed."""

    def __init__(self, gen):
        self._gen, self._items = gen, []

    def __getitem__(self, i):
        while len(self._items) <= i:
            self._items.append(next(self._gen))
        return self._items[i]


def counterexample_check(tri, k: int) -> bool:
    """True unless (tri, k) witnesses a counterexample to Poincaré."""
    if not (tri.isValid() and tri.isClosed() and tri.isConnected()):
        return True
    # Sound shortcut: nontrivial H_1 forces nontrivial pi_1, so no certificate
    # could exist; skipping changes nothing about when the machine halts.
    if not tri.homology().isTrivial():
        return True
    g = tri.group()
    rels = [word_from_terms((t.generator, t.exponent) for t in g.relation(i).terms())
            for i in range(g.countRelations())]
    if not certifies_trivial(g.countGenerators(), rels, limit=max(2, k)):
        return True
    return tri.isSphere()


def machine():
    """The Pi_1 machine. Halts iff the Poincaré conjecture is false."""
    if regina is None:
        from .runtime import PrimitiveUnavailable
        raise PrimitiveUnavailable("pip install regina")
    tris = _LazyList(gluings())

    def instances():
        for idx in count():
            i, k = untuple(idx, 2)
            yield i, k

    def holds(x):
        i, k = x
        n, g = tris[i]
        return counterexample_check(regina.Triangulation3.fromGluings(n, g), 2 ** k)

    return pi1(instances(), holds)
