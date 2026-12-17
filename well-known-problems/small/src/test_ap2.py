"""Tests for the 2-symbol odd almost perfect machine: halts iff some odd n >= 3 has sigma(n) = 2n - 1.
build(c=0, n0=3, credit=True, step=2): S starts each round (after the first) with one free cell,
so the final check is sigma(n) + 1 = w*n + c over odd n."""
from qp2 import build
from tmdsl import minimized
sig = lambda n: sum(d for d in range(1, n + 1) if n % d == 0)
def n_at_halt(r):
    t = r['tape']; cells = ''.join(t[i] for i in range(min(t), max(t) + 1)).strip('0')
    return len(cells[cells.index('1') + 1:].lstrip('0').split('0')[0])
def ref(w, c):
    for n in range(3, 400, 2):
        extra = 0 if n == 3 else 1                         # no free cell in the very first round
        if sig(n) + extra == w * n + c: return n
cases = [(1, 2), (1, 5), (1, 7), (1, 10), (1, 12)]          # sigma(n) (+1) = n + c
for w, c in cases:
    e = ref(w, c)
    for mach, lab in ((build(c=c, w=w, n0=3, credit=True, step=2), 'design'),
                      (minimized(build(c=c, w=w, n0=3, credit=True, step=2)), 'merged')):
        r = mach.run(2 * 10**8)
        assert r['halted'] and n_at_halt(r) == e, (w, c, lab, n_at_halt(r) if r['halted'] else None, e)
    print(f'target sigma(n)+1 = {w}n+{c} over odd n: halts at n={e} (reference), design and merged')
m = build(c=0, n0=3, credit=True, step=2); rounds = []
def watch(s, t, tape, pos):
    if t == 'Z1':
        c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
        S = len(c) - len(c.lstrip('1')); N = c[S:][3:].split('00')[0].count('1') if S else None
        rounds.append((N, S))
r = m.run(6 * 10**7, watch=watch)
assert not r['halted']
ns = [n for n, _ in rounds]
assert ns == list(range(3, 3 + 2 * len(rounds), 2)), ns[:10]
assert all(S == sig(n) + (0 if n == 3 else 1) for n, S in rounds)
print(f'real machine ({minimized(m).n_states()} states merged): odd n = 3..{ns[-1]} tested in order, S = sigma(n)+1 each time, no halt')
