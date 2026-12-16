import pytest

regina = pytest.importorskip("regina")
from millennium import poincare
from millennium.runtime import run


def test_examples():
    assert poincare.counterexample_check(regina.Example3.threeSphere(), 8)
    # Poincaré homology sphere: H_1 = 0 but pi_1 has order 120, so no certificate
    phs = regina.Example3.poincare()
    assert phs.homology().isTrivial()
    assert poincare.counterexample_check(phs, 4096)
    assert poincare.counterexample_check(regina.Example3.lens(5, 2), 64)


def test_enumeration_reaches_closed_manifolds():
    from itertools import islice
    closed = spheres = 0
    for n, g in islice(poincare.gluings(), 3000):
        t = regina.Triangulation3.fromGluings(n, g)
        if t.isValid() and t.isClosed() and t.isConnected():
            closed += 1
            spheres += t.isSphere()
    assert closed > 0 and spheres > 0


def test_machine_does_not_halt_early():
    assert not run(poincare.machine(), 20_000).halted
