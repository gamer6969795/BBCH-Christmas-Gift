from abundancy_tm import build
from tmdsl import tape_str
from fractions import Fraction
sig = lambda n: sum(d for d in range(1, n + 1) if n % d == 0)
s = lambda n: sig(n) - n
out = []
for N in (10, 14, 15, 20):
    I = Fraction(s(N), N); u, v = I.denominator, I.numerator     # u*s(n) = v*n
    assert all(Fraction(sig(n), n) != Fraction(sig(N), N) for n in range(1, N)), N
    m = build(u, v, N + 1)
    r = build(u, v, 1).run(3 * 10**8)                       # from n = 1 it must find N itself
    n = sum(c not in '0bB' for c in tape_str(r['tape']).replace('0', ''))
    assert r['halted'] and n == N, (N, n)
    seen = []
    r2 = m.run(2 * 10**7, watch=lambda a, t, tape, pos: seen.append(1) if (a, t) == ('NR1', 'NXB') else None)
    assert not r2['halted']
    print(f'{N}: {u}*s(n) = {v}*n, machine {m.n_states()} states x {len(m.sym)} symbols; '
          f'start-at-1 version halts at n={N}; real rejects n={N+1}..{N+len(seen)}')
    out.append((N, m))
