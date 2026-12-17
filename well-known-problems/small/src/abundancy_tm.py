"""Hand-designed machine: halts iff some n >= start has  u * s(n) = v * n,
where s(n) = sum of proper divisors.  Real instance ("is 10 solitary?"):
u = 5, v = 4 (i.e. sigma(n)/n = 9/5), start = 11.  No n < 10 has abundancy
9/5 (checked in the test), so halting <=> 10 has a friend, i.e. 10 is not solitary.
Tape:  0 [D: d cells b/B] [N: n cells] 0.  Each N cell stores a spend level
0..v and a 'consumed by the current divisibility copy' flag.  Budget = v*n
units; each proper divisor d spends u*d units (u per D cell)."""
from tmdsl import TM

LOW, UP = 'acdefghijkmn', 'ACDEFGHIJKMN'   # level 0..11, unconsumed / consumed


def build(u=5, v=4, start=11):
    lo, up = LOW[:v + 1], UP[:v + 1]
    N = lo + up
    m = TM('0bB' + lo + up, 'I0')
    for i in range(start):
        m.rule(f'I{i}', '0', 'a', 'L', f'I{i+1}' if i + 1 < start else 'NXB')
    for F in ('F', ''):
        C1, C2, C3 = 'C1' + F, 'C2' + F, 'C3' + F
        m.rule(C1, 'b', 'B', 'R', C2)
        m.rule(C1, N, None, 'R', 'CK' + F)
        m.rule(C2, 'b' + up, None, 'R', C2)
        for l in range(v + 1):
            m.rule(C2, lo[l], up[l], 'L', C3)
        if not F:
            m.rule(C2, '0', None, 'L', 'RN')
        m.rule(C3, N + 'b', None, 'L', C3)
        m.rule(C3, 'B', None, 'R', C1)
    m.rule('CKF', up, None, 'R', 'CKF'); m.rule('CKF', lo, None, 'L', 'U1')
    m.rule('CKF', '0', None, 'L', 'ENDD')            # d = n : check budget
    m.rule('ENDD', up[v], None, 'L', 'ENDD')
    m.rule('ENDD', up[:v], None, 'L', 'NXL')          # under-spent
    m.halt('ENDD', 'B')                               # exactly spent: u*s(n) = v*n
    m.rule('CK', up, None, 'R', 'CK'); m.rule('CK', lo, None, 'L', 'U1')
    m.rule('CK', '0', None, 'L', 'RS')                # d | n
    m.rule('U1', N, None, 'L', 'U1'); m.rule('U1', 'B', 'b', 'L', 'U1'); m.rule('U1', '0', None, 'R', 'C1')
    for l in range(v + 1):
        m.rule('RN', up[l], lo[l], 'L', 'RN'); m.rule('RS', up[l], lo[l], 'L', 'RS')
    m.rule('RN', lo + 'b', None, 'L', 'RN'); m.rule('RN', 'B', 'b', 'L', 'RN'); m.rule('RN', '0', 'b', 'R', 'W')
    m.rule('W', 'ba', None, 'L', 'C1F')
    m.rule('RS', lo, None, 'L', 'RS'); m.rule('RS', 'B', 'b', 'L', 'RS'); m.rule('RS', '0', None, 'R', 'SP1')
    # spend u units per D cell
    m.rule('SP1', 'b', 'B', 'R', 'S1')
    m.rule('SP1', lo, None, 'L', 'RD')
    for k in range(1, u + 1):
        S = f'S{k}'
        m.rule(S, 'bB' + lo[v], None, 'R', S)
        for l in range(v):
            m.rule(S, lo[l], lo[l + 1], 'L', f'S{k+1}' if k < u else 'SR')
        m.rule(S, '0', None, 'L', 'NXL')              # over-spent
    m.rule('SR', lo + 'b', None, 'L', 'SR'); m.rule('SR', 'B', None, 'R', 'SP1')
    m.rule('RD', 'B', 'b', 'L', 'RD'); m.rule('RD', '0', 'b', 'R', 'W')
    # next n
    m.rule('NXL', N, None, 'L', 'NXL'); m.rule('NXL', 'bB', '0', 'L', 'NXL'); m.rule('NXL', '0', None, 'R', 'NR0')
    m.rule('NR0', '0', None, 'R', 'NR0'); m.rule('NR0', N, 'a', 'R', 'NR1')
    m.rule('NR1', N, 'a', 'R', 'NR1'); m.rule('NR1', '0', 'a', 'L', 'NXB')
    m.rule('NXB', 'a', None, 'L', 'NXB'); m.rule('NXB', '0', 'b', 'R', 'W')
    return m
