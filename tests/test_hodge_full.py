from itertools import count

from millennium import hodge_full
from millennium.runtime import STEP, Oracle, run_on_input, untuple


def well_founded(g):
    """Toy Pi^1_1 truth: no infinite strictly decreasing sequence in N.
    Halts once g(i+1) >= g(i)."""
    for i in count():
        yield STEP
        if g(i + 1) >= g(i):
            return i


def hits_zero(g):
    """Toy Pi^1_1 falsehood: 'every sequence hits 0'."""
    for i in count():
        yield STEP
        if g(i) == 0:
            return i


def test_all_inputs_semantics_on_toys():
    inputs = [lambda i: 7, lambda i: max(100 - i, 0), lambda i: i * i, lambda i: (i * 37) % 11]
    assert all(run_on_input(well_founded, Oracle(g), 1000).halted for g in inputs)
    # a single input that never halts refutes an all-inputs statement
    assert not run_on_input(hits_zero, Oracle(lambda i: 1), 1000).halted


def test_hodge_full_rejects_invalid_names_exactly():
    # header 0 decodes to P^1, one linear equation (N = 2 complex coefficients)
    H = hodge_full.header(Oracle(lambda i: 0))
    assert H["n"] == 1 and H["degrees"] == [1] and H["N"] == 2
    # successive approximations that jump by more than the Cauchy bound
    jumpy = Oracle(lambda i: 0 if i == 0 else i * 1000)
    r = run_on_input(hodge_full.machine, jumpy, 100)
    assert r.halted and r.halt_value == "invalid name"


def test_hodge_full_blocks_on_valid_names():
    constant = Oracle(lambda i: 0)            # every approximation equal: a valid name
    r = run_on_input(hodge_full.machine, constant, 100)
    assert r.blocked and "discriminant" in r.blocked
