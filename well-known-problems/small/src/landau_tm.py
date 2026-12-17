"""Hand-designed beeping machine for Landau's 4th problem.
Tape for current n:  0 [D: d cells b/B] [X: n^2+1 cells] 0
X-cell symbols: a/A unflagged, c/C flagged (the first n cells; flag = counter n),
q = flagged cell during growth.  A/C = consumed by the divisibility copy.
For d = 2, 3, ...: copy D onto X repeatedly.  If d | X with d < X -> composite.
If the first copy exactly uses X up (d = X) -> X prime -> enter beep state PR.
Next n: X += 2n + 1 (two cells per flagged cell, plus one), flag one more cell.
`poly`: test hook – 'n2+1' (real).  `stop`: optional bound (halts after that
many beeps) used only for testing."""
from tmdsl import TM

XC = 'aAcC'


def build(fib=False, fact=False):
    m = TM('0bBaAcCq' + ('n' if fib else '') + ('nxyz' if fact else ''), 'I0')
    m.rule('I0', '0', 'a', 'L', 'I1')
    m.rule('I1', '0', 'c', 'L', 'G7')          # tape: c a   (n = 1, X = 2)
    for F in ('F', ''):
        C1, C2, C3 = 'C1' + F, 'C2' + F, 'C3' + F
        m.rule(C1, 'b', 'B', 'R', C2)
        m.rule(C1, XC, None, 'R', 'CK' + F)
        m.rule(C2, 'bAC', None, 'R', C2)
        m.rule(C2, 'a', 'A', 'L', C3)
        m.rule(C2, 'c', 'C', 'L', C3)
        if not F:
            m.rule(C2, '0', None, 'L', 'RN')   # d does not divide X
        m.rule(C3, 'aAcCb', None, 'L', C3)
        m.rule(C3, 'B', None, 'R', C1)
    m.rule('CKF', 'AC', None, 'R', 'CKF')
    m.rule('CKF', 'ac', None, 'L', 'U1')
    m.rule('CKF', '0', None, 'L', 'PR')        # d = X : X is prime
    m.rule('PR', 'A', 'a', 'L', 'NXL'); m.rule('PR', 'C', 'c', 'L', 'NXL')   # BEEP STATE
    m.rule('CK', 'AC', None, 'R', 'CK')
    m.rule('CK', 'ac', None, 'L', 'U1')
    m.rule('CK', '0', None, 'L', 'NXL')        # 1 < d < X divides X : composite
    m.rule('U1', XC, None, 'L', 'U1')
    m.rule('U1', 'B', 'b', 'L', 'U1')
    m.rule('U1', '0', None, 'R', 'C1')
    m.rule('RN', 'A', 'a', 'L', 'RN'); m.rule('RN', 'C', 'c', 'L', 'RN')
    m.rule('RN', 'acb', None, 'L', 'RN'); m.rule('RN', 'B', 'b', 'L', 'RN')
    m.rule('RN', '0', 'b', 'R', 'W')
    m.rule('W', 'b', None, 'L', 'C1F')
    # next n
    m.rule('NXL', 'A', 'a', 'L', 'NXL'); m.rule('NXL', 'C', 'c', 'L', 'NXL')
    m.rule('NXL', 'ac', None, 'L', 'NXL')
    m.rule('NXL', 'bB', '0', 'L', 'NXL')
    m.rule('NXL', '0', None, 'R', 'G1')
    if fact:   # X = n!+1, n flagged cells.  per flagged cell: append a copy of all old cells but the first
        m.rule('G1', '0q', None, 'R', 'G1')
        m.rule('G1', 'c', 'q', 'L', 'PB')
        m.rule('G1', 'a', 'c', 'R', 'FZ')
        m.rule('PB', 'aqc', None, 'L', 'PB'); m.rule('PB', '0', None, 'R', 'P1F')
        m.rule('P1F', 'q', 'z', 'L', 'PB1')                    # first cell: mark, no copy
        m.rule('PB1', 'aqcxyzn', None, 'L', 'PB1'); m.rule('PB1', '0', None, 'R', 'P1')
        m.rule('P1', 'xyz', None, 'R', 'P1')
        m.rule('P1', 'a', 'x', 'R', 'P2'); m.rule('P1', 'c', 'y', 'R', 'P2'); m.rule('P1', 'q', 'z', 'R', 'P2')
        m.rule('P1', 'n0', None, 'L', 'UM')                    # pass done
        m.rule('P2', 'aqcxyzn', None, 'R', 'P2'); m.rule('P2', '0', 'n', 'L', 'PB1')
        m.rule('UM', 'x', 'a', 'L', 'UM'); m.rule('UM', 'y', 'c', 'L', 'UM'); m.rule('UM', 'z', 'q', 'L', 'UM')
        m.rule('UM', '0', None, 'R', 'G1')
        m.rule('FZ', 'a', None, 'R', 'FZ'); m.rule('FZ', 'n', 'a', 'R', 'FZ'); m.rule('FZ', '0', None, 'L', 'G7')
    elif not fib:
        m.rule('G1', '0q', None, 'R', 'G1')
        m.rule('G1', 'c', 'q', 'R', 'G2')      # for each flagged cell: append 2 cells
        m.rule('G1', 'a', 'c', 'R', 'G6')      # then flag one more cell, append 1 cell
        m.rule('G2', 'ac', None, 'R', 'G2')
        m.rule('G2', '0', 'a', 'R', 'G3')
        m.rule('G3', '0', 'a', 'L', 'G4')
        m.rule('G4', 'ac', None, 'L', 'G4')
        m.rule('G4', 'q', None, 'R', 'G1')
        m.rule('G6', 'a', None, 'R', 'G6')
        m.rule('G6', '0', 'a', 'L', 'G7')
    else:  # X = F_k, flagged = F_(k-1):  append one new cell (n) per flagged cell
        m.rule('G1', 'c', 'q', 'R', 'G2')
        m.rule('G1', '0q', None, 'R', 'G1')
        m.rule('G1', 'a', 'c', 'R', 'FZ')      # then flag all old cells, n -> a
        m.rule('G2', 'acn', None, 'R', 'G2')
        m.rule('G2', '0', 'n', 'L', 'G4')
        m.rule('G4', 'acn', None, 'L', 'G4')
        m.rule('G4', 'q', None, 'R', 'G1')
        m.rule('FZ', 'a', 'c', 'R', 'FZ')
        m.rule('FZ', 'n', 'a', 'R', 'FZ')
        m.rule('FZ', '0', None, 'L', 'G7')
    m.rule('G7', 'ac', None, 'L', 'G7')
    m.rule('G7', 'q', 'c', 'L', 'G7')
    m.rule('G7', '0', 'b', 'L', 'G8')          # D = 2 cells
    m.rule('G8', '0', 'b', 'R', 'W')
    return m


if __name__ == '__main__':
    from tmdsl import tape_str
    m = build()
    print(m.n_states(), 'states,', len(m.sym), 'symbols')
    isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
    beeps, ns = [], []
    def watch(s, t, tape, pos):
        if t == 'PR':
            X = sum(v in 'aAcC' for v in tape.values()); n = sum(v in 'cC' for v in tape.values())
            beeps.append((n, X))
        if t == 'C1F' and s == 'W' and sum(v in 'bB' for v in tape.values()) == 2:
            ns.append(sum(v in 'cC' for v in tape.values()))
    r = m.run(4 * 10**7, watch=watch)
    assert not r['halted']
    exp = [(n, n * n + 1) for n in range(1, ns[-1]) if isp(n * n + 1)]
    assert beeps[:len(exp)] == exp, (beeps[:10], exp[:10])
    assert all(v == list(range(1, len(ns) + 1))[i] for i, v in enumerate(ns))
    print(f'beeps for n = {[b[0] for b in beeps]}  (all n<={ns[-1]-1} with n^2+1 prime, exactly)')
    print(m.text())
