"""Tests for the 2-symbol 'is N solitary?' machines: qp2.build(c=0, u, w, n0=N+1)
halts iff some n >= N+1 has u*sigma(n) = w*n, where sigma(N)/N = w/u in lowest terms."""
from qp2 import build
from tmdsl import minimized
from fractions import Fraction
sig = lambda n: sum(d for d in range(1, n + 1) if n % d == 0)
def n_at_halt(r):
    t = r['tape']; c = ''.join(t[i] for i in range(min(t), max(t) + 1)).strip('0')
    return len(c[c.index('1') + 1:].lstrip('0').split('0')[0])
for N in (10, 14, 15, 20):
    I = Fraction(sig(N), N); u, w = I.denominator, I.numerator
    assert all(Fraction(sig(n), n) != I for n in range(1, N))
    r = minimized(build(0, u, w, 1)).run(10**9)
    assert r['halted'] and n_at_halt(r) == N, (N, n_at_halt(r) if r['halted'] else None)
    m = build(0, u, w, N + 1); rounds = []
    def watch(s, t, tape, pos):
        if t == 'Z1':
            c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
            S = len(c) - len(c.lstrip('1')); rounds.append((c[S:][3:].split('00')[0].count('1'), S))
    r = m.run(4 * 10**7, watch=watch)
    assert not r['halted']
    assert [n for n, _ in rounds] == list(range(N + 1, N + 1 + len(rounds)))
    assert all(S == u * sig(n) for n, S in rounds)
    mm = minimized(m); assert not mm.run(10**7)['halted']
    print(f'{N}: {u}*sigma(n) = {w}*n; BB({mm.n_states()}); from n=1 halts at {N}; '
          f'real: n = {N+1}..{N+len(rounds)} in order with S = {u}*sigma(n), no halt')
