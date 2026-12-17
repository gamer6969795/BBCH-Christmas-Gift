from fib2 import build
from tmdsl import minimized
isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
F = [0, 1]
while len(F) < 40: F.append(F[-1] + F[-2])
m = build(); mm = minimized(m, protect=('PR',))
print(m.n_states(), 'states ->', mm.n_states(), 'merged')
for mach, lab in ((m, 'design'), (mm, 'merged')):
    beeps = []
    def w(s, t, tape, pos):
        if t == 'PR':
            c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
            M = len(c) - len(c.lstrip('1')); rest = c[M + 3:]
            beeps.append((M, rest.replace('0', '', 1).split('0')[0].count('1') + 0))
    r = mach.run(8 * 10**7, watch=w)
    assert not r['halted']
    Ms = [b[0] for b in beeps]
    exp = [F[k - 1] for k in range(3, 40) if isp(F[k])]
    assert Ms == exp[:len(Ms)] and len(Ms) >= 5, (lab, Ms, exp[:8])
    print(f'{lab}: beeps with M = F(k-1) = {Ms}, i.e. at F(k) = {[F[F.index(x) + 1] if x != 1 else (2 if i == 0 else 3) for i, x in enumerate(Ms)]}')
rounds = []
def w2(s, t, tape, pos):
    if s == 'H26':
        c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
        M = len(c) - len(c.lstrip('1')); rest = c[M + 3:]
        rounds.append((M, len(rest[1:].split('0')[0])))
build().run(8 * 10**7, watch=w2)
assert rounds == [(F[k - 1], F[k]) for k in range(4, 4 + len(rounds))]
print('every round holds (F(k-1), F(k)) for k = 4 ..', 3 + len(rounds))
