from abundancy_tm import build
from tmdsl import tape_str
s = lambda n: sum(d for d in range(1, n) if n % d == 0)
def ref(u, v, start):
    for n in range(start, 5000):
        if u * s(n) == v * n: return n
assert all(5 * s(n) != 4 * n for n in range(1, 10)), 'small n'
m = build(); print(m.n_states(), 'states,', len(m.sym), 'symbols  (real: 5 s(n) = 4n, n >= 11)')
for u, v, st, lab in [(1,1,1,'perfect'), (1,1,7,'perfect from 7'), (5,4,1,'abundancy 9/5 from 1 (finds 10)'),
                      (2,1,1,'sigma = 3n/2'), (1,2,1,'sigma = 3n'), (3,4,1,'3 s = 4 n'), (2,3,1,'2 s = 3 n')]:
    e = ref(u, v, st)
    if e is None or e > 200: print('skip', lab); continue
    r = build(u, v, st).run(3*10**8)
    n = sum(c not in '0bB' for c in tape_str(r['tape']).replace('0',''))
    assert r['halted'] and n == e, (lab, r['halted'], n, e)
    print(f'{lab:34s} halts at n={n} (reference {e}), {r["steps"]:,} steps')
seen = []
r = build().run(3*10**7, watch=lambda s_, t, tape, pos: seen.append(1) if (s_, t) == ('NR1', 'NXB') else None)
assert not r['halted']; print(f'real machine: rejects n = 11..{10+len(seen)} without halting')
