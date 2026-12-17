"""2-symbol beeping machine for Landau's 4th problem: the beep state PR is
entered exactly once for each n >= 1 with n^2 + 1 prime.

Tape:  0.. [M] 0 1 0 [N_left] g [N_right] 0 [D_left] g [D_right] 0 F1 F2 0..
  M = n (ones; a gap walks through it during growth), 1 = anchor,
  N = X = n^2+1 ones with pointer gap, D = trial divisor d (from 2) with pointer gap,
  F1/F2 = "D's gap wrapped at least once / at least twice".
Trial division: when N's gap reaches N's end with D's gap at D's start, d | X.
Then exactly one wrap <=> d = X <=> X prime (no smaller divisor was found first).
Next n: X += 2n + 1 (fill N's gap, then two cells per cell of M), M += 1.
"""
from tmdsl import TM


def build(limit_test=False):
    m = TM('01', 'I0')
    R = m.rule
    # init: n=1: M=1, X=2, d=2.   M 0 1 0 g 11 0 g 11
    seq = [('1', 'L'), ('1', 'L'), ('0', 'L'), ('0', 'L'), ('1', 'L'), ('1', 'L'), ('0', 'L'),
           ('0', 'L'), ('1', 'L'), ('0', 'L'), ('1', 'R'), ('0', 'R'), ('1', 'R'), ('0', 'R')]
    for i, (w, d) in enumerate(seq):
        R(f'I{i}', '0' if i < 11 else w, w, d, f'I{i+1}' if i + 1 < len(seq) else 'A0')
    R('A0', '0', None, 'R', 'A1')
    # ---- divisibility loop (as in qp2)
    R('A1', '1', '0', 'L', 'A2'); R('A1', '0', None, 'R', 'E1')
    R('A2', '0', '1', 'R', 'A3')
    R('A3', '0', None, 'R', 'A4')
    R('A4', '1', None, 'R', 'A4'); R('A4', '0', None, 'R', 'A5')
    R('A5', '1', None, 'R', 'A5'); R('A5', '0', None, 'R', 'B1')
    R('B1', '1', '0', 'L', 'B2')
    R('B2', '0', '1', 'R', 'B3')
    R('B3', '0', None, 'R', 'B4')
    R('B4', '1', None, 'L', 'G1'); R('B4', '0', None, 'R', 'Fa')
    R('Fa', '0', '1', 'L', 'Fz'); R('Fa', '1', None, 'R', 'Fb')      # wrap counter, capped at 2
    R('Fb', '01', '1', 'L', 'Fc')
    R('Fc', '1', None, 'L', 'Fz')
    R('Fz', '0', None, 'L', 'W1')
    R('W1', '0', '1', 'L', 'W2')
    R('W2', '1', None, 'L', 'W2'); R('W2', '0', None, 'R', 'W3')
    R('W3', '1', '0', 'L', 'G2')
    R('G1', '0', None, 'L', 'G2')
    R('G2', '1', None, 'L', 'G2'); R('G2', '0', None, 'L', 'G3')
    R('G3', '1', None, 'L', 'G3'); R('G3', '0', None, 'R', 'A1')
    # ---- N exhausted
    R('E1', '1', None, 'R', 'Ev'); R('E1', '0', None, 'R', 'Ed1')
    R('Ev', '1', None, 'R', 'Ev'); R('Ev', '0', '1', 'L', 'Q2')     # not divisible: next d
    R('Ed1', '1', None, 'R', 'Ed1'); R('Ed1', '0', None, 'R', 'Ed2')
    R('Ed2', '1', None, 'R', 'Ed3')
    R('Ed3', '1', '0', 'L', 'GE')                                   # wrapped twice: composite
    R('Ed3', '0', None, 'L', 'PR')                                  # once: d = X, prime
    R('PR', '1', '0', 'L', 'GE3')                                   # BEEP STATE
    # ---- next d
    R('Q2', '1', None, 'L', 'Q2'); R('Q2', '0', None, 'R', 'Q3')
    R('Q3', '1', '0', 'R', 'Q4')
    R('Q4', '1', None, 'R', 'Q4'); R('Q4', '0', '1', 'R', 'Q5')
    R('Q5', '01', '0', 'R', 'Q5b')
    R('Q5b', '01', '0', 'L', 'Q5c')
    R('Q5c', '0', None, 'L', 'Q6')
    R('Q6', '1', None, 'L', 'Q6'); R('Q6', '0', None, 'L', 'Q7')
    R('Q7', '0', None, 'L', 'Q8')
    R('Q8', '0', '1', 'L', 'Q9')
    R('Q9', '1', None, 'L', 'Q9'); R('Q9', '0', None, 'R', 'Q10')
    R('Q10', '1', '0', 'R', 'A1')
    # ---- next n: erase D and flags, fill N's gap (X+1)
    R('GE', '1', '0', 'L', 'GE3')
    R('GE3', '0', None, 'L', 'GE4')
    R('GE4', '1', '0', 'L', 'GE4'); R('GE4', '0', None, 'L', 'GE5')
    R('GE5', '0', None, 'L', 'GE6')
    R('GE6', '0', '1', 'L', 'GL1')
    R('GL1', '1', None, 'L', 'GL1'); R('GL1', '0', None, 'L', 'GL2')
    R('GL2', '1', None, 'L', 'GL3')
    R('GL3', '0', None, 'L', 'GL4')
    R('GL4', '1', None, 'L', 'GL4'); R('GL4', '0', None, 'R', 'GL5')
    R('GL5', '1', '0', 'R', 'H2')                                   # gap at M's first cell
    # for each cell of M: append two cells to N
    R('H2', '1', None, 'R', 'H2'); R('H2', '0', None, 'R', 'H3')
    R('H3', '1', None, 'R', 'H4')
    R('H4', '0', None, 'R', 'H5')
    R('H5', '1', None, 'R', 'H5'); R('H5', '0', '1', 'R', 'H6')
    R('H6', '0', '1', 'L', 'H7')
    R('H7', '1', None, 'L', 'H7'); R('H7', '0', None, 'L', 'H8')
    R('H8', '1', None, 'L', 'H9')
    R('H9', '0', None, 'L', 'H10')
    R('H10', '1', None, 'L', 'H10'); R('H10', '0', None, 'R', 'H11')
    R('H11', '1', '0', 'L', 'H12'); R('H11', '0', None, 'L', 'H13')  # M walked through
    R('H12', '0', '1', 'R', 'H2b')
    R('H2b', '0', None, 'R', 'H2')
    R('H13', '0', '1', 'L', 'H14')                                  # restore M ...
    R('H14', '1', None, 'L', 'H14'); R('H14', '0', '1', 'R', 'H15')  # ... and M += 1
    R('H15', '1', None, 'R', 'H15'); R('H15', '0', None, 'R', 'H16')
    R('H16', '1', None, 'R', 'H17')
    R('H17', '0', None, 'R', 'H18')
    R('H18', '1', None, 'R', 'H18'); R('H18', '0', '1', 'R', 'H19')  # extra cell for N's gap
    R('H19', '0', None, 'R', 'H20')
    R('H20', '0', None, 'R', 'H21')
    R('H21', '0', '1', 'R', 'H22')
    R('H22', '0', '1', 'L', 'H23')                                  # D = 2
    R('H23', '1', None, 'L', 'H23'); R('H23', '0', None, 'L', 'H24')
    R('H24', '0', None, 'L', 'H25')
    R('H25', '1', None, 'L', 'H25'); R('H25', '0', None, 'R', 'H26')
    R('H26', '1', '0', 'R', 'A1')
    return m
