"""Tests for the 2-symbol quasiperfect machine (qp2.py)."""
from qp2 import build
sig = lambda n: sum(d for d in range(1, n + 1) if n % d == 0)
def parse(tape):
    c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
    S = len(c) - len(c.lstrip('1'))
    N = c[S:][3:].split('00')[0] if S else c.lstrip('0')[2:].split('00')[0]
    return N.count('1'), S
def ref(c):
    for n in range(1, 3000):
        if sig(n) == 2 * n + c: return n
for c in (0, 2, 3, 4, 12):
    r = build(c).run(10**9)
    tape = r['tape']; cells = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
    n = len(cells[cells.index('1') + 1:].lstrip('0').split('0')[0])   # N is contiguous after the anchor at halt
    assert r['halted'] and n == ref(c), (c, n, ref(c))
    print(f'sigma(n) = 2n+{c}: halts at n={n} (reference {ref(c)}), {r["steps"]:,} steps')
m = build(1); rounds = []
m_r = m.run(6 * 10**7, watch=lambda s, t, tape, pos: rounds.append(parse(tape)) if t == 'Z1' else None)
assert not m_r['halted']
assert [n for n, _ in rounds] == list(range(1, len(rounds) + 1))
assert all(S == sig(n) for n, S in rounds)
print(f'quasiperfect (c=1): no halt; divisor sum S = sigma(n) verified at every n = 1..{len(rounds)}')
