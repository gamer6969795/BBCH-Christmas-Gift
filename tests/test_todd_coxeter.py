from millennium.todd_coxeter import certifies_trivial, coset_count, word_from_terms as W


def binary_polyhedral(l, m, n):
    # <r, s, t | r^l = s^m = t^n = rst>
    return [W([(0, l), (1, -m)]), W([(1, m), (2, -n)]), W([(2, n), (2, -1), (1, -1), (0, -1)])]


def test_orders():
    assert coset_count(1, [W([(0, 3)])], 100) == 3
    assert coset_count(2, [W([(0, 2)]), W([(1, 3)]), W([(0, 1), (1, 1)] * 5)], 2000) == 60   # A5
    assert coset_count(3, binary_polyhedral(2, 3, 3), 5000) == 24
    assert coset_count(3, binary_polyhedral(2, 3, 5), 20000) == 120  # pi_1 of Poincaré sphere


def test_trivial_and_infinite():
    # <a, b | b^-1 a b = a^2, a^-1 b a = b^2> is trivial
    rels = [W([(1, -1), (0, 1), (1, 1), (0, -2)]), W([(0, -1), (1, 1), (0, 1), (1, -2)])]
    assert certifies_trivial(2, rels, 1000)
    assert coset_count(2, [W([(0, 1), (1, 1), (0, -1), (1, -1)])], 200) is None              # Z^2
    assert certifies_trivial(0, [], 1)
