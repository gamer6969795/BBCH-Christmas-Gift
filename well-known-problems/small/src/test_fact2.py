from fact2 import build
from tmdsl import minimized
from math import factorial
isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
m = build(); mm = minimized(m, protect=('PR',))
print(m.n_states(), 'states ->', mm.n_states(), 'merged')
for mach, lab in ((m, 'design'), (mm, 'merged')):
    beeps, rounds = [], []
    def w(s, t, tape, pos):
        if t in ('PR', 'A1') :
            c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
            M = len(c) - len(c.lstrip('1')); rest = c[M + 3:]
            if t == 'PR': beeps.append(M)
            elif rest.startswith('0') and lab == 'design' and s == 'MG12':
                rounds.append((M, len(rest[1:].split('0')[0])))
    r = mach.run(6 * 10**7, watch=w)
    assert not r['halted']
    if lab == 'design':
        assert rounds == [(n, factorial(n) + 1) for n in range(2, 2 + len(rounds))], rounds[:6]
        print('design: rounds hold (n, n!+1) for n = 2 ..', 1 + len(rounds))
    exp = [n for n in range(1, (rounds[-1][0] if rounds else 7)) if isp(factorial(n) + 1)]
    assert beeps[:len(exp)] == exp, (lab, beeps, exp)
    print(f'{lab}: beeps at n = {beeps} (n!+1 = {[factorial(n)+1 for n in beeps]})')
