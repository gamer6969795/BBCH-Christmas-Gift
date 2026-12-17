"""(derived) 2-symbol beeping machine for Landau's 4th problem: the beep state PR is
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


def build():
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
    R('GE6', '0', None, 'L', 'GE7')                                  # keep N's gap (at N's end)
    R('GE7', '1', None, 'L', 'GE7'); R('GE7', '0', None, 'L', 'L0')
    # loop (from the anchor): move N's gap one left and append to T; once N is walked,
    # consume M from its left end and append to T.  T = F(k-1) + F(k).
    R('L0', '1', None, 'R', 'L1')
    R('L1', '0', None, 'R', 'L2')
    R('L2', '1', None, 'R', 'L3'); R('L2', '0', None, 'L', 'M0')
    R('L3', '1', None, 'R', 'L3'); R('L3', '0', '1', 'L', 'L4')
    R('L4', '1', '0', 'R', 'S1')
    R('S1', '1', None, 'R', 'S1'); R('S1', '0', None, 'R', 'S2')
    R('S2', '0', None, 'R', 'S3')
    R('S3', '0', None, 'R', 'S4')
    R('S4', '1', None, 'R', 'S4'); R('S4', '0', '1', 'L', 'R1')
    R('R1', '1', None, 'L', 'R1'); R('R1', '0', None, 'L', 'R2')
    R('R2', '0', None, 'L', 'R3')
    R('R3', '0', None, 'L', 'R4')
    R('R4', '1', None, 'L', 'R4'); R('R4', '0', None, 'L', 'R5')
    R('R5', '1', None, 'L', 'R5'); R('R5', '0', None, 'L', 'L0')
    R('M0', '0', None, 'L', 'M1')
    R('M1', '1', None, 'L', 'M2')
    R('M2', '0', None, 'L', 'M3')
    R('M3', '1', None, 'L', 'M3'); R('M3', '0', None, 'R', 'M4')
    R('M4', '1', '0', 'R', 'M5'); R('M4', '0', None, 'R', 'FZ1')     # M used up
    R('M5', '1', None, 'R', 'M5'); R('M5', '0', None, 'R', 'M6')
    R('M6', '1', None, 'R', 'M7')
    R('M7', '0', None, 'R', 'M8')
    R('M8', '0', None, 'R', 'S1')
    # move the anchor: old N becomes M, T becomes N
    R('FZ1', '1', '0', 'R', 'FZ2')
    R('FZ2', '0', None, 'R', 'FZ3')
    R('FZ3', '0', None, 'R', 'FZ4')
    R('FZ4', '1', None, 'R', 'FZ4'); R('FZ4', '0', None, 'R', 'FZ5')
    R('FZ5', '0', '1', 'R', 'FZ6')
    R('FZ6', '0', None, 'R', 'FZ7')
    R('FZ7', '1', None, 'R', 'FZ7'); R('FZ7', '0', '1', 'R', 'H19')
    R('H19', '0', None, 'R', 'H20')
    R('H20', '0', None, 'R', 'H21')
    R('H21', '0', '1', 'R', 'H22')
    R('H22', '0', '1', 'L', 'H23')
    R('H23', '1', None, 'L', 'H23'); R('H23', '0', None, 'L', 'H24')
    R('H24', '0', None, 'L', 'H25')
    R('H25', '1', None, 'L', 'H25'); R('H25', '0', None, 'R', 'H26')
    R('H26', '1', '0', 'R', 'A1')
    return m
