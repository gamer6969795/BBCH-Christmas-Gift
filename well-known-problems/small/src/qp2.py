"""2-symbol hand-designed machine: halts iff some n >= 1 has sigma(n) = 2n + c
(quasiperfect: c = 1).

Tape (left to right):
    0.. [S] 0 1 0 [N_left] g [N_right] 0 [D_left] g [D_right] 0 F 0..
  S      = running sum of divisors of n found so far (grows to the left)
  1      = fixed anchor cell
  N      = n ones with one pointer gap g;  D = d ones with one pointer gap g
  F      = flag cell: 1 once D's pointer has wrapped at least once (=> d <= n)
Blocks are found by counting zeros from a known position.
For d = 1, 2, ...: walk N's gap through N while D's gap cycles through D.
When N is exhausted: D's gap back at D's start => d | n => S += d.
If D never wrapped then d > n: compare S with 2n + c (erase 2 per N cell, then c).
"""
from tmdsl import TM


def build(c=1, u=1, w=2, n0=1, credit=False, step=1):
    """halts iff some n >= n0 has u*sigma(n) = w*n + c."""
    m = TM('01', 'I0')
    R = m.rule
    # init (n = 1, d = 1):  1 0 g 1 0 g 1   written right to left
    R('I0', '0', '1', 'L', 'I1'); R('I1', '0', None, 'L', 'I2'); R('I2', '0', None, 'L', 'I3_0')
    for k in range(n0):
        R(f'I3_{k}', '0', '1', 'L', f'I3_{k+1}' if k + 1 < n0 else 'I4')
    R('I4', '0', None, 'L', 'I5'); R('I5', '0', None, 'L', 'I6')
    R('I6', '0', '1', 'R', 'I7'); R('I7', '0', None, 'R', 'A'); R('A', '0', None, 'R', 'A1')
    # ---- divisibility loop: advance N's gap, then D's gap
    R('A1', '1', '0', 'L', 'A2'); R('A1', '0', None, 'R', 'E1')     # N exhausted
    R('A2', '0', '1', 'R', 'A3')
    R('A3', '0', None, 'R', 'A4')
    R('A4', '1', None, 'R', 'A4'); R('A4', '0', None, 'R', 'A5')
    R('A5', '1', None, 'R', 'A5'); R('A5', '0', None, 'R', 'B1')
    R('B1', '1', '0', 'L', 'B2')
    R('B2', '0', '1', 'R', 'B3')
    R('B3', '0', None, 'R', 'B4')
    R('B4', '1', None, 'L', 'G1'); R('B4', '0', None, 'R', 'F1')     # D_right empty -> wrap
    R('F1', '01', '1', 'L', 'F2')
    R('F2', '0', None, 'L', 'W1')
    R('W1', '0', '1', 'L', 'W2')
    R('W2', '1', None, 'L', 'W2'); R('W2', '0', None, 'R', 'W3')
    R('W3', '1', '0', 'L', 'G2')
    R('G1', '0', None, 'L', 'G2')
    R('G2', '1', None, 'L', 'G2'); R('G2', '0', None, 'L', 'G3')
    R('G3', '1', None, 'L', 'G3'); R('G3', '0', None, 'R', 'A1')
    # ---- N exhausted
    R('E1', '0', None, 'R', 'P2')                                   # D's gap at start: d | n
    R('E1', '1', None, 'R', 'E2')
    R('E2', '1', None, 'R', 'E2'); R('E2', '0', None, 'R', 'E3')
    R('E3', '1', None, 'R', 'E3'); R('E3', '0', None, 'R', 'E4')
    R('E4', '1', None, 'L', 'V1')                                   # wrapped, d does not divide n
    R('E4', '0', None, 'L', 'Z1')                                   # never wrapped: d > n -> final
    R('V1', '0', None, 'L', 'V2')
    R('V2', '1', None, 'L', 'V2'); R('V2', '0', '1', 'L', 'Q2')
    # ---- spend: S += d  (walk D's gap once through D, one S cell per step)
    R('P2', '1', '0', 'L', 'P3'); R('P2', '0', None, 'L', 'Q1')     # D_right empty: done
    R('P3', '0', '1', 'L', 'P5')
    R('P5', '1', None, 'L', 'P5'); R('P5', '0', None, 'L', 'P6')
    R('P6', '0', None, 'L', 'P7')
    R('P7', '1', None, 'L', 'P7'); R('P7', '0', None, 'L', 'P7a')
    R('P7a', '1', None, 'L', 'P7b')
    R('P7b', '0', None, 'L', 'P8')
    R('P8', '1', None, 'L', 'P8')
    for k in range(u):
        R('P8' if k == 0 else f'P8_{k}', '0', '1', 'R' if k == u - 1 else 'L', 'P9' if k == u - 1 else f'P8_{k+1}')
    R('P9', '1', None, 'R', 'P9'); R('P9', '0', None, 'R', 'P9a')
    R('P9a', '1', None, 'R', 'P9b')
    R('P9b', '0', None, 'R', 'P10')
    R('P10', '1', None, 'R', 'P10'); R('P10', '0', None, 'R', 'P11')
    R('P11', '0', None, 'R', 'P12')
    R('P12', '1', None, 'R', 'P12'); R('P12', '0', None, 'R', 'P2')
    # ---- next d: D's gap to start, D += 1, clear flag, N's gap to start
    R('Q1', '0', '1', 'L', 'Q2')
    R('Q2', '1', None, 'L', 'Q2'); R('Q2', '0', None, 'R', 'Q3')
    R('Q3', '1', '0', 'R', 'Q4')
    R('Q4', '1', None, 'R', 'Q4'); R('Q4', '0', '1', 'R', 'Q5')
    R('Q5', '01', '0', 'L', 'Q6')
    R('Q6', '1', None, 'L', 'Q6'); R('Q6', '0', None, 'L', 'Q7')
    R('Q7', '0', None, 'L', 'Q8')
    R('Q8', '0', '1', 'L', 'Q9')
    R('Q9', '1', None, 'L', 'Q9'); R('Q9', '0', None, 'R', 'Q10')
    R('Q10', '1', '0', 'R', 'A1')
    # ---- final: is |S| = 2n + c ?  walk N's gap left, erasing 2 S cells per step
    R('Z1', '0', None, 'L', 'Z2')
    R('Z2', '1', None, 'L', 'Z2'); R('Z2', '0', None, 'L', 'Z3')
    R('Z3', '1', None, 'L', 'Z3'); R('Z3', '0', None, 'L', 'Z4')
    R('Z4', '0', None, 'L', 'Z5')
    R('Z5', '1', '0', 'R', 'Z6'); R('Z5', '0', None, 'L', 'ZL1')    # N_left empty
    R('Z6', '0', '1', 'L', 'Z7')
    R('Z7', '0', None, 'L', 'Z8')
    R('Z8', '1', None, 'L', 'Z8'); R('Z8', '0', None, 'L', 'Z8a')
    R('Z8a', '1', None, 'L', 'Z8b')
    R('Z8b', '0', None, 'L', 'Z9')
    R('Z9', '1', None, 'L', 'Z9'); R('Z9', '0', None, 'R', 'Z10')
    for k in range(w):
        st = 'Z10' if k == 0 else f'Z10_{k}'
        R(st, '1', '0', 'R', 'Z12' if k == w - 1 else f'Z10_{k+1}'); R(st, '0', None, 'R', 'X2')   # S too small
    R('Z12', '1', None, 'R', 'Z12'); R('Z12', '0', None, 'R', 'Z12a')
    R('Z12a', '1', None, 'R', 'Z12b')
    R('Z12b', '0', None, 'R', 'Z13')
    R('Z13', '1', None, 'R', 'Z13'); R('Z13', '0', None, 'L', 'Z5')
    R('ZL1', '1', None, 'L', 'ZL2')                                 # anchor
    prev = 'ZL2'
    R('ZL2', '0', None, 'L', 'ZE0')
    for k in range(c):                                              # erase c more (from the right)
        R(f'ZE{k}', '1', '0', 'L', f'ZE{k+1}'); R(f'ZE{k}', '0', None, 'R', 'X2')
    R(f'ZE{c}', '1', '0', 'L', 'X1')                               # S too big
    m.halt(f'ZE{c}', '0')                                           # |S| = 2n + c
    # ---- next n: erase S, fill N's gap (n+1), erase D and F, write D = 1
    R('X1', '1', '0', 'L', 'X1'); R('X1', '0', None, 'R', 'X2')
    if credit:
        R('X2', '0', None, 'R', 'X2'); R('X2', '1', None, 'L', 'Xc1')
        R('Xc1', '0', None, 'L', 'Xc2'); R('Xc2', '0', '1', 'R', 'Xc3')
        R('Xc3', '0', None, 'R', 'Xc4'); R('Xc4', '1', None, 'R', 'X3')
    else:
        R('X2', '0', None, 'R', 'X2'); R('X2', '1', None, 'R', 'X3')    # anchor
    R('X3', '0', None, 'R', 'X4')
    R('X4', '1', None, 'R', 'X4'); R('X4', '0', '1', 'R', 'X5')
    R('X5', '1', None, 'R', 'X5'); R('X5', '0', None, 'R', 'K1')
    R('K1', '1', '0', 'R', 'K1'); R('K1', '0', None, 'R', 'K2')
    R('K2', '1', '0', 'R', 'K2'); R('K2', '0', None, 'R', 'K3')
    R('K3', '01', '0', 'L', 'K4')
    R('K4', '0', None, 'L', 'K4'); R('K4', '1', None, 'R', 'K5')
    if step == 2:
        R('K5', '0', '1', 'R', 'K5b'); R('K5b', '0', '1', 'R', 'K6')
    else:
        R('K5', '0', '1', 'R', 'K6')
    R('K6', '0', None, 'R', 'K7')
    R('K7', '0', None, 'R', 'K8')
    R('K8', '0', '1', 'L', 'K9')
    R('K9', '0', None, 'L', 'K9'); R('K9', '1', None, 'L', 'K10')
    R('K10', '1', None, 'L', 'K10'); R('K10', '0', None, 'R', 'K11')
    R('K11', '1', '0', 'R', 'A1')
    return m


if __name__ == '__main__':
    m = build()
    print(m.n_states(), 'states, 2 symbols')
    print(m.text())
