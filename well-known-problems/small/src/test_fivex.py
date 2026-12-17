from fivex import build
from tmdsl import minimized
T = lambda x: x // 2 if x % 2 == 0 else 5 * x + 1
def ref(s, cap=10**4):
    x, k = s, 0
    while x != 1 and k < cap: x, k = T(x), k + 1
    return x == 1
def xs_seen(m, steps):
    """values of x at the start of each halving pass (state H0 entered from B2/C2/VB at X's left end)"""
    vals = []
    def w(s, t, tape, pos):
        if t == 'H0' and s in ('VB', 'C2', 'I' + str(m_s[0])):
            c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
            vals.append(len(c.split('0')[0]))
    r = m.run(steps, watch=w); return r, vals
for s in [2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]:          # seeds that reach 1
    m_s = [s]; r, v = xs_seen(build(s), 10**7)
    assert r['halted'] and ref(s), s
print('halts for seeds 2,3,4,6,8,12,16,24,32,48,64 (all reach 1)')
for s in [5, 13, 17, 21, 25, 37, 41, 45]:
    m_s = [s]; r, v = xs_seen(build(s), 3 * 10**6)
    assert not r['halted']
    x, exp = s, [s]
    while len(exp) < len(v): x = T(x); exp.append(x)
    assert v == exp, (s, v[:8], exp[:8])
    print(f'seed {s}: no halt; machine follows the 5x+1 trajectory exactly for {len(v)} values (up to {max(v)})')
for s in [21, 25, 37, 41, 45]:
    m = build(s); print(f'seed {s}: {m.n_states()} states, merged {minimized(m).n_states()}')
