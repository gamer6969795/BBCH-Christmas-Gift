"""Hand-designed tape-native machine: halts iff some n >= 1 has
    s(n) := sum of proper divisors of n  =  n + k      (quasiperfect: k = 1).
Tape for current n:   ... 0 [D: d cells b/B] [N: n cells a/A/p/P] [E: k cells x/X] 0 ...
  N-cell flags: A/P = consumed by the current divisibility sweep; p/P = "spent".
  Budget = N cells + E cells (n + k).  Each proper divisor d spends d budget
  cells; overspending aborts n.  At d = n, halt iff every budget cell is spent.
Divisibility of n by d: copy D repeatedly onto N (zig-zag).  The first copy is
done by duplicate states (…F) so that "N used up exactly by the first copy"
means d = n (end of the divisor loop).
`extra` = symbol written for each E cell when n advances: 'x' (unspent) or
'X' (pre-spent, i.e. budget only n -> perfect numbers; used for testing)."""
from tmdsl import TM

N_CELLS = 'aApP'
END = 'xX'


def build(k=1, extra='x'):
    m = TM('0bBaApPxX', 'I0')
    # ---- init: n = 1 :  b a E^k
    for i in range(k):
        m.rule(f'I{i}', '0', extra, 'L', f'I{i+1}')
    m.rule(f'I{k}', '0', 'a', 'L', 'NXB')
    # ---- first divisibility copy (F) and later copies
    for F in ('F', ''):
        C1, C2, C3 = 'C1' + F, 'C2' + F, 'C3' + F
        m.rule(C1, 'b', 'B', 'R', C2)
        m.rule(C1, N_CELLS, None, 'R', 'CK' + F)        # copy of D finished
        m.rule(C2, 'bAP', None, 'R', C2)
        m.rule(C2, 'a', 'A', 'L', C3)
        m.rule(C2, 'p', 'P', 'L', C3)
        if not F:
            m.rule(C2, END, None, 'L', 'RN')            # N ran out mid-copy: d does not divide n
        m.rule(C3, 'aApPb', None, 'L', C3)
        m.rule(C3, 'B', None, 'R', C1)
    # after the first copy: N used up => d = n => check budget
    m.rule('CKF', 'AP', None, 'R', 'CKF')
    m.rule('CKF', 'ap', None, 'L', 'U1')
    m.rule('CKF', 'x', None, 'L', 'NXL')                 # extra cell unspent: fail
    m.rule('CKF', 'X', None, 'R', 'EX')
    m.rule('EX', 'X', None, 'R', 'EX')
    m.rule('EX', 'x', None, 'L', 'NXL')
    m.rule('EX', '0', None, 'L', 'ENDD')
    m.rule('ENDD', 'XP', None, 'L', 'ENDD')
    m.rule('ENDD', 'A', None, 'L', 'NXL')                # an N cell unspent: fail
    m.halt('ENDD', 'B')                                   # everything spent: s(n) = n + k
    # after a later copy
    m.rule('CK', 'AP', None, 'R', 'CK')
    m.rule('CK', 'ap', None, 'L', 'U1')
    m.rule('CK', END, None, 'L', 'RS')                   # d | n
    # unmark D, start next copy
    m.rule('U1', N_CELLS, None, 'L', 'U1')
    m.rule('U1', 'B', 'b', 'L', 'U1')
    m.rule('U1', '0', None, 'R', 'C1')
    # d does not divide n: clear flags, extend D, next d
    m.rule('RN', 'A', 'a', 'L', 'RN'); m.rule('RN', 'P', 'p', 'L', 'RN')
    m.rule('RN', 'apb', None, 'L', 'RN'); m.rule('RN', 'B', 'b', 'L', 'RN')
    m.rule('RN', '0', 'b', 'R', 'W')
    m.rule('W', 'ba', None, 'L', 'C1F')
    # d | n: clear copy flags, then spend d cells
    m.rule('RS', 'A', 'a', 'L', 'RS'); m.rule('RS', 'P', 'p', 'L', 'RS')
    m.rule('RS', 'ap', None, 'L', 'RS'); m.rule('RS', 'B', 'b', 'L', 'RS')
    m.rule('RS', '0', None, 'R', 'SP1')
    m.rule('SP1', 'b', 'B', 'R', 'SP2')
    m.rule('SP1', 'ap', None, 'L', 'RD')                 # spent all of d
    m.rule('SP2', 'bpX', None, 'R', 'SP2')
    m.rule('SP2', 'a', 'p', 'L', 'SP3')
    m.rule('SP2', 'x', 'X', 'L', 'SP3')
    m.rule('SP2', '0', None, 'L', 'NXL')                 # overspent: fail
    m.rule('SP3', 'apbX', None, 'L', 'SP3')
    m.rule('SP3', 'B', None, 'R', 'SP1')
    m.rule('RD', 'B', 'b', 'L', 'RD')
    m.rule('RD', '0', 'b', 'R', 'W')                     # extend D: d+1
    # next n: erase D, normalise N, turn first E cell into an N cell, append E cell
    m.rule('NXL', N_CELLS + END, None, 'L', 'NXL')
    m.rule('NXL', 'bB', '0', 'L', 'NXL')
    m.rule('NXL', '0', None, 'R', 'NXR')
    m.rule('NXR', '0', None, 'R', 'NXR')
    m.rule('NXR', N_CELLS, 'a', 'R', 'NXR')
    m.rule('NXR', END, 'a', 'R', 'NXW')
    m.rule('NXW', END, extra, 'R', 'NXW')
    m.rule('NXW', '0', extra, 'L', 'NXB')
    m.rule('NXB', 'a' + END, None, 'L', 'NXB')
    m.rule('NXB', '0', 'b', 'R', 'W')
    return m


if __name__ == '__main__':
    m = build()
    print(m.n_states(), 'states,', len(m.sym), 'symbols')
    print(m.text())
