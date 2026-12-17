"""2-symbol beeping machine for Artin's primitive root conjecture (base 2):
the beep state BP is entered once for each odd p >= 3 for which the
multiplicative order of 2 mod p equals p - 1.  Such p are exactly the primes
having 2 as a primitive root (a composite odd p has order < p - 1), so the
machine beeps forever iff 2 is a primitive root of infinitely many primes.

Tape:  0.. [Y] 0 A 0 [KF] 0 [X] 0 [Z] 0..
  A  = anchor cell
  KF = p ones + one gap; gap position = k (iteration counter)
  X  = p ones + one gap; gap position = v = 2^k mod p  (positions 0..p-1)
  Y, Z = plain unary blocks (Y grows/shrinks at its left end, Z at its right end)
One iteration, v -> 2v mod p, starting with Y = v:
  A: move Y into X's gap (+1 each, wrapping at p)      X = 2v mod p, Y = 0
  B: move X's gap down to 0, adding 1 to both Y and Z  Y = Z = v'
  C: move Z into X's gap                               X = v', Y = v'
Then: if v' = 1, the order is the current iteration number, and the machine
beeps iff that is p - 1.  Otherwise k += 1 and repeat.
Next p: every footprint grows by 2, X = Y = 1, Z = 0, k = 0.
"""
from tmdsl import TM


def build():
    m = TM('01', 'I0')
    R = m.rule
    # init p = 3:  Y=1 | A | KF = g111 | X = 1g11 | Z empty   (written right to left)
    cells = list('1010011101011')[::-1]
    for i, w in enumerate(cells):
        last = i == len(cells) - 1
        R(f'I{i}', '0', w, 'R' if last else 'L', f'I{i+1}')
    R(f'I{len(cells)}', '0', None, 'R', 'SA')
    # ---- pass A
    R('SA', '1', None, 'L', 'SA1')
    R('SA1', '0', None, 'L', 'SA2')
    R('SA2', '1', None, 'L', 'SA2'); R('SA2', '0', None, 'R', 'SA3')
    R('SA3', '1', '0', 'R', 'SA4'); R('SA3', '0', None, 'R', 'SB')      # Y empty -> pass B
    R('SA4', '1', None, 'R', 'SA4'); R('SA4', '0', None, 'R', 'SA5')
    R('SA5', '1', None, 'R', 'SA6')
    R('SA6', '0', None, 'R', 'SA7')
    R('SA7', '1', None, 'R', 'SA7'); R('SA7', '0', None, 'R', 'SA8')
    R('SA8', '1', None, 'R', 'SA8'); R('SA8', '0', None, 'R', 'SA9')
    R('SA9', '1', None, 'R', 'SA9'); R('SA9', '0', None, 'R', 'SA10')
    R('SA10', '1', '0', 'L', 'SA11')
    R('SA11', '0', '1', 'R', 'SA12')
    R('SA12', '0', None, 'R', 'SA13')
    R('SA13', '1', None, 'L', 'RTA1'); R('SA13', '0', None, 'L', 'SW1')  # gap reached p: wrap
    R('RTA1', '0', None, 'L', 'RTA2')
    R('RTA2', '1', None, 'L', 'RTA2'); R('RTA2', '0', None, 'L', 'RTA3')
    R('RTA3', '1', None, 'L', 'RTA3'); R('RTA3', '0', None, 'L', 'RTA4')
    R('RTA4', '1', None, 'L', 'RTA4'); R('RTA4', '0', None, 'L', 'SA')
    R('SW1', '0', '1', 'L', 'SW2')
    R('SW2', '1', None, 'L', 'SW2'); R('SW2', '0', None, 'R', 'SW3')
    R('SW3', '1', '0', 'L', 'RTA2')
    # ---- pass B
    R('SB', '1', None, 'R', 'SB1')
    R('SB1', '0', None, 'R', 'SB2')
    R('SB2', '1', None, 'R', 'SB2'); R('SB2', '0', None, 'R', 'SB3')
    R('SB3', '1', None, 'R', 'SB3'); R('SB3', '0', None, 'R', 'SB4')
    R('SB4', '1', None, 'R', 'SB4'); R('SB4', '0', None, 'L', 'SB5')
    R('SB5', '1', '0', 'R', 'SB6'); R('SB5', '0', None, 'L', 'RTC3')    # X at 0 -> pass C
    R('SB6', '0', '1', 'R', 'SB7')
    R('SB7', '1', None, 'R', 'SB7'); R('SB7', '0', None, 'R', 'SB8')
    R('SB8', '1', None, 'R', 'SB8'); R('SB8', '0', '1', 'L', 'SB9')     # Z += 1
    R('SB9', '1', None, 'L', 'SB9'); R('SB9', '0', None, 'L', 'SB10')
    R('SB10', '1', None, 'L', 'SB10'); R('SB10', '0', None, 'L', 'SB11')
    R('SB11', '1', None, 'L', 'SB11'); R('SB11', '0', None, 'L', 'SB12')
    R('SB12', '1', None, 'L', 'SB12'); R('SB12', '0', None, 'L', 'SB13')
    R('SB13', '1', None, 'L', 'SB13'); R('SB13', '0', None, 'L', 'SB14')
    R('SB14', '1', None, 'L', 'SB15')
    R('SB15', '0', None, 'L', 'SB16')
    R('SB16', '1', None, 'L', 'SB16'); R('SB16', '0', '1', 'R', 'SB17')  # Y += 1
    R('SB17', '1', None, 'R', 'SB17'); R('SB17', '0', None, 'R', 'SB')
    R('RTC3', '1', None, 'L', 'RTC3'); R('RTC3', '0', None, 'L', 'RTC4')
    R('RTC4', '1', None, 'L', 'RTC4'); R('RTC4', '0', None, 'L', 'SC')
    # ---- pass C
    R('SC', '1', None, 'R', 'SC1')
    R('SC1', '0', None, 'R', 'SC2')
    R('SC2', '1', None, 'R', 'SC2'); R('SC2', '0', None, 'R', 'SC3')
    R('SC3', '1', None, 'R', 'SC3'); R('SC3', '0', None, 'R', 'SC4')
    R('SC4', '1', None, 'R', 'SC4'); R('SC4', '0', None, 'R', 'SC5')
    R('SC5', '1', None, 'R', 'SC5'); R('SC5', '0', None, 'R', 'SC6')
    R('SC6', '1', None, 'R', 'SC7'); R('SC6', '0', None, 'L', 'PI1')     # Z empty: iteration done
    R('SC7', '1', None, 'R', 'SC7'); R('SC7', '0', None, 'L', 'SC8')
    R('SC8', '1', '0', 'L', 'SC9')                                       # Z -= 1
    R('SC9', '1', None, 'L', 'SC9'); R('SC9', '0', None, 'L', 'SC10')
    R('SC10', '1', None, 'L', 'SC10'); R('SC10', '0', None, 'R', 'SC11')
    R('SC11', '1', '0', 'L', 'SC12')
    R('SC12', '0', '1', 'L', 'RTS1')
    R('RTS1', '1', None, 'L', 'RTS1'); R('RTS1', '0', None, 'L', 'RTC3')
    # ---- after an iteration: v' = 1 ?
    R('PI1', '0', None, 'L', 'PI2')
    R('PI2', '1', None, 'L', 'PI2'); R('PI2', '0', None, 'L', 'PI3')
    R('PI3', '1', None, 'L', 'PI4')
    R('PI4', '1', None, 'L', 'PI5'); R('PI4', '0', None, 'L', 'PD1')     # X_left = 1: v' = 1
    R('PI5', '1', None, 'L', 'PI5'); R('PI5', '0', None, 'L', 'PI6')
    R('PI6', '1', None, 'L', 'PI6'); R('PI6', '0', None, 'R', 'PI7')
    R('PI7', '1', '0', 'L', 'PI8')                                       # k += 1
    R('PI8', '0', '1', 'L', 'RTA4')
    # order found: beep iff k + 1 = p - 1, i.e. KF has exactly 2 cells right of its gap
    R('PD1', '1', None, 'L', 'PD2'); R('PD1', '0', '1', 'L', 'NG1')
    R('PD2', '1', None, 'L', 'PD3'); R('PD2', '0', '1', 'L', 'NG1')
    R('PD3', '0', '1', 'L', 'BP'); R('PD3', '1', None, 'L', 'NGs')
    R('NGs', '1', None, 'L', 'NGs'); R('NGs', '0', '1', 'L', 'NG1')
    R('BP', '1', None, 'L', 'NG1'); R('BP', '0', '1', 'L', 'NG2')         # BEEP STATE
    # ---- next p (p += 2)
    R('NG1', '1', None, 'L', 'NG1'); R('NG1', '0', '1', 'L', 'NG2')
    R('NG2', '1', '0', 'L', 'NG3')
    R('NG3', '0', None, 'L', 'NG4')
    R('NG4', '01', '1', 'L', 'NG5')
    R('NG5', '01', '0', 'L', 'NG6')
    R('NG6', '01', '1', 'L', 'NG7')
    R('NG7', '1', '0', 'L', 'NG7'); R('NG7', '0', None, 'R', 'NG8')
    R('NG8', '0', None, 'R', 'NG8'); R('NG8', '1', None, 'R', 'NG9')
    R('NG9', '0', None, 'R', 'NG10')
    R('NG10', '1', None, 'R', 'NG11')
    R('NG11', '0', None, 'R', 'NG12')
    R('NG12', '0', None, 'R', 'NG13')
    R('NG13', '1', None, 'R', 'NG13'); R('NG13', '0', None, 'R', 'NG14')
    R('NG14', '1', None, 'R', 'NG14'); R('NG14', '0', '1', 'R', 'NG15')
    R('NG15', '1', None, 'R', 'NG15'); R('NG15', '0', None, 'R', 'NG16')
    R('NG16', '1', '0', 'R', 'NG16'); R('NG16', '0', None, 'L', 'NG17')
    R('NG17', '0', None, 'L', 'NG17'); R('NG17', '1', None, 'R', 'NG18')
    R('NG18', '0', '1', 'R', 'NG19')
    R('NG19', '0', '1', 'L', 'NG20')
    R('NG20', '1', None, 'L', 'NG20'); R('NG20', '0', None, 'R', 'NG21')
    R('NG21', '1', None, 'R', 'NG22')
    R('NG22', '1', '0', 'L', 'RTA2')
    return m
