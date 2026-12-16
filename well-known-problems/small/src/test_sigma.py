from sigma_tm import build
from tmdsl import tape_str
def ref(k, pre):  # first n with s(n) = n + k  (pre-spent extra cells reduce needed spend)
    for n in range(1, 2000):
        s = sum(d for d in range(1, n) if n % d == 0)
        if s == n + k - pre: return n
cases = [(1, 'X', 'perfect: s(n)=n'), (2, 'x', 's(n)=n+2'), (3, 'x', 's(n)=n+3'), (4, 'x', 's(n)=n+4'),
         (2, 'X', 'perfect again (2 pre-spent)'), (8, 'x', 's(n)=n+8'), (12, 'x', 's(n)=n+12')]
for k, e, lab in cases:
    m = build(k, e); r = m.run(10**8)
    t = tape_str(r['tape']); n = sum(c in 'aApP' for c in t)
    exp = ref(k, k if e == 'X' else 0)
    assert r['halted'] and n == exp, (lab, r['halted'], n, exp)
    print(f'{lab:28s} halts at n={n} (reference {exp}), {r["steps"]:,} steps')
# real machine: count completed n values
seen = []
m = build(1, 'x')
r = m.run(3 * 10**7, watch=lambda s, t, tape, pos: seen.append(1) if (s, t) == ('NXR', 'NXW') else None)
assert not r['halted']
print(f'quasiperfect: no halt, rejected n = 1..{len(seen)} ({r["steps"]:,} steps)')
