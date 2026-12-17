"""Tests for the 2-symbol Artin machine: beeps exactly at odd p where ord_p(2) = p - 1."""
from artin2 import build
from tmdsl import minimized
def isp(x): return x >= 2 and all(x % d for d in range(2, x))
def order2(p):
    k, r = 1, 2 % p
    while r != 1: r, k = 2 * r % p, k + 1
    return k
m = build(); mm = minimized(m, protect=('BP',))
for mach, lab in ((m, 'design'), (mm, 'merged')):
    beeps = []
    def w(s, t, tape, pos):
        if t == 'BP':                       # tape: Y=1 0 A 0 KF(=p+1 ones, gap just filled) 0 X ...
            c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
            beeps.append(len(c.split('0')[2]) - 1)
    r = mach.run(3 * 10**7, watch=w)
    assert not r['halted']
    exp = [p for p in range(3, beeps[-1] + 1, 2) if isp(p) and order2(p) == p - 1]
    assert beeps == exp, (lab, beeps, exp)
    print(f'{lab}: {mach.n_states()} states; beeps at p = {beeps} (all primes <= {beeps[-1]} with 2 as primitive root)')
