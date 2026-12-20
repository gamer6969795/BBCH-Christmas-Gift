"""Checks for the 46-state nested machine (BB(37) + a second counter). Usage: python3 verify46.py bb46_transitions.txt PATH_TO_hzyhhzy_bb37_verify.py [trials]
classes (Tape, laver, square, block) and replaces the preparation and blank-trial checks."""
import sys, importlib.util
spec = importlib.util.spec_from_file_location('v37', sys.argv[2]); v37 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v37)
from collections import Counter
Tape, laver, square, block = v37.Tape, v37.laver, v37.square, v37.block
DISPATCH, COPY = 2, 6
def read(p):
    T = {}
    for l in open(p):
        s, a, b = l.split()
        for bit, c in enumerate((a, b)):
            if c != '---': T[int(s), bit] = (int(c[0]), 1 if c[1] == 'R' else -1, int(c[2:]))
    return T
table = read(sys.argv[1])
assert len({s for s, _ in table}) == 46
assert {e for e, i in table.items() if i[2] == 0} == {(32, 0)}

def prep(tape, b):
    assert tape.state == DISPATCH and tape.ones == block(tape.pos - b, b)
    p = b + 3; g0 = tape.pos - 9 - b            # COPY position (right end of visible active run)
    c1, c2, bank = g0 + 6, g0 + 12, g0 + 18
    ready = block(g0 - (p - 2), p - 1) | block(c1, 2) | block(c2, 2) | block(bank, p - 1)
    tape.reach(COPY, g0, ready, 200_000)
    return p, g0 + 2, c1, c2, bank

def level(tape, rows, x, gap, counter, rest):
    """Active value x right-aligned before gap; counter (length 2) at `counter`; rest = everything right."""
    k, positives = 2, 0
    while True:
        x = square(rows, x); suffix = block(counter, k) | rest
        if not x:
            tape.reach(DISPATCH, counter + k, suffix, 2_000_000); return k, counter
        positives += 1; gap += 1
        tape.reach(DISPATCH, gap, block(gap - x, x) | suffix, 2_000_000)
        if counter - gap == 2: k += 2; counter -= 2; gap -= 3
        assert counter - gap == 3

def blank_trials(n):
    rows = laver(64); tape = Tape(table); tape.step(); logs = []
    for b in range(1, 2 * n, 2):
        p, gap, c1, c2, bank = prep(tape, b); start = tape.steps
        saved = block(bank, p - 1)
        k1, c1 = level(tape, rows, p, gap, c1, block(c2, 2) | saved)          # active -> counter 1
        k2, c2 = level(tape, rows, k1, c1 + k1, c2, saved)                     # counter 1 -> counter 2
        y = k2
        for j in (1, 2):                                                       # counter 2 vs odd spare
            y = square(rows, y)
            if not y: tape.reach(DISPATCH, bank + p - 1, saved, 2_000_000); break
            end = c2 + k2 + j; tape.reach(DISPATCH, end, block(end - y, y) | saved, 2_000_000)
        assert not y
        logs.append((p, start, k1, k2, tape.steps))
    print('Blank tape (p, entry, counter1, counter2, retry):', logs)

def injected():
    for b in range(1, 42, 2): prep(Tape(table, DISPATCH, block(-b, b)), b)
    for x in (2, 4, 6, 12, 32, 66):                          # even next run: increment by two
        for k in (2, 4, 8, 60, 130):
            tail = block(2 + k + 4, 2) | block(2 + k + 10, 17)  # a further counter and spare behind
            tape = Tape(table, DISPATCH, block(-x, x) | block(2, k) | tail)
            tape.reach(COPY, -5, block(-x - 3, x - 1) | block(0, k + 2) | tail, 2000)
        for b in (1, 3, 9, 43, 127):                          # odd next run: halt
            tape = Tape(table, DISPATCH, block(-x, x) | block(2, b))
            tape.reach(0, 3 + b, block(-x, x + 2) | block(3, b - 1), 500)
    for b in (3, 7, 63):
        tape = Tape(table, DISPATCH, block(-6, 6) | block(3, b))
        tape.reach(0, 4 + b, block(-3, 6) | block(4, b - 1), 100_000)
    print('21 preparation, 30 even (with a second counter behind), 30 odd and 3 final-square cases passed.')

v37.check_finite_tables()
injected()
blank_trials(int(sys.argv[3]) if len(sys.argv) > 3 else 6)
