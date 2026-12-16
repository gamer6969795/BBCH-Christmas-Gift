"""Coset enumeration (HLT strategy with coincidence handling).

Used as a *certificate checker*: if enumerating the cosets of the trivial
subgroup closes with exactly one live coset, the presented group is trivial.
That conclusion is sound because the closed table is a permutation action of G
whose point stabiliser is trivial, so |G| = 1. It is complete in the limit: if
G is trivial, the enumeration closes for some finite coset limit. So "closes
within ``limit`` cosets" is a monotone, decidable family of checks, exactly
what a Sigma_1 certificate search needs.

Follows the HLT procedure in Holt, Eick & O'Brien, *Handbook of Computational
Group Theory*, section 5.1.
"""
from __future__ import annotations


class _Overflow(Exception):
    pass


def word_from_terms(terms) -> list[int]:
    """[(generator, exponent), ...] -> list of columns (2g = g, 2g+1 = g^-1)."""
    w = []
    for g, e in terms:
        w.extend([2 * g if e > 0 else 2 * g + 1] * abs(e))
    return w


def coset_count(ngens: int, rels: list[list[int]], limit: int):
    """Index of the trivial subgroup (= |G|), or None if ``limit`` is exceeded."""
    if ngens == 0:
        return 1
    ncol = 2 * ngens
    table: list[list] = [[None] * ncol]
    parent = [0]

    def rep(c):
        root = c
        while parent[root] != root:
            root = parent[root]
        while parent[c] != root:
            parent[c], c = root, parent[c]
        return root

    def define(c, x):
        if len(table) >= limit:
            raise _Overflow
        d = len(table)
        table.append([None] * ncol)
        parent.append(d)
        table[c][x] = d
        table[d][x ^ 1] = c
        return d

    def merge(k, l, queue):
        k, l = rep(k), rep(l)
        if k != l:
            k, l = min(k, l), max(k, l)
            parent[l] = k
            queue.append(l)

    def coincidence(a, b):
        queue: list[int] = []
        merge(a, b, queue)
        i = 0
        while i < len(queue):
            e = queue[i]
            i += 1
            for x in range(ncol):
                f = table[e][x]
                if f is None:
                    continue
                if table[f][x ^ 1] == e:
                    table[f][x ^ 1] = None
                e1, f1 = rep(e), rep(f)
                if table[e1][x] is not None:
                    merge(f1, table[e1][x], queue)
                elif table[f1][x ^ 1] is not None:
                    merge(e1, table[f1][x ^ 1], queue)
                else:
                    table[e1][x] = f1
                    table[f1][x ^ 1] = e1

    def scan_and_fill(c, w):
        f = b = c
        i, j = 0, len(w) - 1
        while True:
            while i <= j and table[f][w[i]] is not None:
                f = table[f][w[i]]
                i += 1
            if i > j:
                if f != b:
                    coincidence(f, b)
                return
            while j >= i and table[b][w[j] ^ 1] is not None:
                b = table[b][w[j] ^ 1]
                j -= 1
            if j < i:
                coincidence(f, b)
                return
            if i == j:
                table[f][w[i]] = b
                table[b][w[i] ^ 1] = f
                return
            define(f, w[i])

    try:
        c = 0
        while c < len(table):
            if parent[c] == c:
                for w in rels:
                    if parent[c] != c:
                        break
                    scan_and_fill(c, w)
                if parent[c] == c:
                    for x in range(ncol):
                        if parent[c] == c and table[c][x] is None:
                            define(c, x)
            c += 1
    except _Overflow:
        return None
    return sum(1 for c in range(len(table)) if parent[c] == c)


def certifies_trivial(ngens: int, rels: list[list[int]], limit: int) -> bool:
    """True iff coset enumeration closes with one coset within ``limit`` cosets."""
    return coset_count(ngens, rels, limit) == 1
