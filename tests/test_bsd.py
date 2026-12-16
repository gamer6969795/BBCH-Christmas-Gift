import pytest

pytest.importorskip("cypari2")
from millennium import bsd
from millennium.runtime import run

E37 = (-16, 16)          # 37a1, rank 1
E389 = (-3024, 46224)    # 389a1, rank 2
E32 = (-1, 0)            # 32a2, rank 0, trivial Sha


def test_independence():
    assert bsd.independent_subset(E37, bsd.points(E37, 3), 1)
    assert bsd.independent_subset(E37, bsd.points(E37, 10), 2) is None
    assert bsd.independent_subset(E389, bsd.points(E389, 30), 2)


def test_L_values():
    assert abs(bsd.L_derivative(E37, 0, 64)[0]) < 1e-20
    assert abs(bsd.L_derivative(E37, 1, 64)[0] - 0.3059997738340523) < 1e-12
    assert abs(bsd.L_derivative(E389, 1, 64)[0]) < 1e-20


def test_rank0_analytic_sha_is_one():
    val, err = bsd.S_an(E32, 0, [], 64)
    assert abs(val - 1) < 1e-9


def test_partial_run_beeps_without_halting():
    skipped = []
    r = run(bsd.machine(True, skipped), 3000)
    assert not r.halted and r.beeps > 500
