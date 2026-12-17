"""2-symbol machine: halts iff the 5x+1 trajectory of s reaches 1
(map: x -> x/2 if x even, 5x+1 if x odd).

Tape: two unary blocks  [X] 0 [Y]  (everything left of X is blank).
Halving pass: erase X's cells two at a time from its left end, appending one
cell to Y per pair -> Y = h = floor(x/2).
  * x even: X is used up exactly.  If h = 1 the trajectory has reached 1: HALT.
    Otherwise Y becomes the new X.
  * x odd: one cell is left over (erased).  5x+1 = 10h + 6: consume Y from its
    left end appending 10 cells per cell to a new block Z, then 6 more; Z is the
    new X.
"""
from tmdsl import TM


def build(s):
    m = TM('01', 'I0')
    R = m.rule
    for i in range(s):
        R(f'I{i}', '0', '1', 'L', f'I{i+1}')
    R(f'I{s}', '0', None, 'R', 'H0')
    # halving
    R('H0', '1', '0', 'R', 'H1'); R('H0', '0', None, 'R', 'C1')        # X used up: even
    R('H1', '1', '0', 'R', 'A1'); R('H1', '0', None, 'R', 'Z0')        # odd: leftover cell erased
    R('A1', '1', None, 'R', 'A1'); R('A1', '0', None, 'R', 'A2')
    R('A2', '1', None, 'R', 'A2'); R('A2', '0', '1', 'L', 'B1')
    R('B1', '1', None, 'L', 'B1'); R('B1', '0', None, 'L', 'B2')
    R('B2', '1', None, 'L', 'B2'); R('B2', '0', None, 'R', 'H0')
    R('C1', '1', None, 'R', 'C2')
    R('C2', '1', None, 'L', 'H0'); m.halt('C2', '0')                  # h = 1: reached 1
    # odd: Z = 10*Y + 6
    R('Z0', '1', '0', 'R', 'Za'); R('Z0', '0', None, 'R', 'Zc')
    R('Za', '1', None, 'R', 'Za'); R('Za', '0', None, 'R', 'Zb')
    R('Zb', '1', None, 'R', 'Zb'); R('Zb', '0', '1', 'R', 'W2')
    for k in range(2, 11):
        R(f'W{k}', '0', '1', 'R' if k < 10 else 'L', f'W{k+1}' if k < 10 else 'ZB1')
    R('ZB1', '1', None, 'L', 'ZB1'); R('ZB1', '0', None, 'L', 'ZB2')
    R('ZB2', '1', None, 'L', 'ZB2'); R('ZB2', '0', None, 'R', 'Z0')
    R('Zc', '1', None, 'R', 'Zc'); R('Zc', '0', '1', 'R', 'V2')
    for k in range(2, 7):
        R(f'V{k}', '0', '1', 'R' if k < 6 else 'L', f'V{k+1}' if k < 6 else 'VB')
    R('VB', '1', None, 'L', 'VB'); R('VB', '0', None, 'R', 'H0')
    return m
