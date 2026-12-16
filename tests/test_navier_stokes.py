from fractions import Fraction

from millennium import navier_stokes as ns
from millennium.runtime import run


def test_data_is_divergence_free_and_rational():
    for i in range(400):
        for k, (a, b) in ns.initial_datum(i).items():
            assert sum(x * y for x, y in zip(a, k)) == 0
            assert sum(x * y for x, y in zip(b, k)) == 0
            assert all(isinstance(x, Fraction) for x in a + b)


def test_modes_cover_half_space():
    modes = {ns._mode(i) for i in range(200)}
    assert len(modes) == 200
    assert all(m > (0, 0, 0) for m in modes)
    assert (1, 0, 0) in modes and (0, 0, 1) in modes


def test_norm_is_exact():
    d = {(1, 0, 0): ((0, Fraction(1, 2), 0), (0, 0, 0))}
    assert ns.norm_sq(d) == Fraction(2) * Fraction(1, 4)


def test_machine_blocks_on_the_missing_integrator():
    r = run(ns.machine(), 1000)
    assert r.blocked and "Navier-Stokes integrator" in r.blocked
