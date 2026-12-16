from itertools import count

from millennium.runtime import BEEP, STEP, Beep, bbbb, pi1, pi2, run, unpair, untuple, zigzag


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def test_unpair_is_bijective_on_prefix():
    seen = {unpair(n) for n in range(5000)}
    assert len(seen) == 5000
    assert {(a, b) for a in range(30) for b in range(30) if a + b < 30} <= seen
    assert len({untuple(n, 3) for n in range(3000)}) == 3000
    assert [zigzag(n) for n in range(5)] == [0, -1, 1, -2, 2]


def test_pi1_halts_exactly_on_counterexample():
    goldbach = pi1(count(2), lambda n: any(is_prime(p) and is_prime(2 * n - p) for p in range(2, 2 * n)))
    assert not run(goldbach, 2000).halted
    r = run(pi1(count(), lambda n: n < 50), 2000)
    assert r.halted and r.halt_value == ("counterexample", 50)


def test_pi2_beeps_forever_iff_true():
    primes = pi2(count(), lambda n, s: is_prime(n + s))          # infinitely many primes
    assert run(primes, 5000).beeps > 500
    even_primes = pi2(count(), lambda n, s: is_prime(n + 2 * s) and (n + 2 * s) % 2 == 0 and n + 2 * s > 2)
    r = run(even_primes, 5000)                                   # x = 0 never finds a witness
    assert r.beeps == 0 and not r.halted


def finite_beeper(x):
    """Beeps x times, then runs forever silently."""
    def m():
        for _ in range(x):
            yield STEP
            yield BEEP
        while True:
            yield STEP
    return m()


def forever_beeper_at(bad):
    def inner(x):
        if x != bad:
            return finite_beeper(x)

        def m():
            while True:
                yield BEEP
        return m()
    return inner


def test_bbbb_true_case_every_cell_finite():
    r = run(bbbb(finite_beeper), 200_000)
    # cell c only receives beeps from stages where the least beeper is c,
    # and M_c beeps c times, so cell c gets at most c beeps
    assert r.cell_beeps and all(n <= c for c, n in r.cell_beeps.items())


def test_bbbb_false_case_a_cell_grows():
    small = run(bbbb(forever_beeper_at(3)), 20_000).cell_beeps
    big = run(bbbb(forever_beeper_at(3)), 200_000).cell_beeps
    assert big[3] > small[3] > 10
