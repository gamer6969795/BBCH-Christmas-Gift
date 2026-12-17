"""Sanity check for the conditional champions: parse every machine, confirm the
state/symbol counts, list the halting arms, and run a short direct simulation
from a blank tape to confirm nothing halts early.  Usage: python3 src/check.py [steps]"""
import re, sys, glob, os

def parse(s):
    rows = s.split('_'); n = len(rows); t = []
    for r in rows:
        row = []
        for w, m, nx, h in re.findall(r'([0-9])([LR])(\[\d+\]|[A-Za-z])|(---)', r):
            if h or (nx == 'Z' and n < 26): row.append(None)
            elif nx.startswith('['): row.append((int(w), m, int(nx[1:-1])))
            elif nx.isupper(): row.append((int(w), m, ord(nx) - 65))
            else: row.append((int(w), m, 26 + ord(nx) - 97))
        t.append(row)
    return t

def run(t, limit):
    tape, h, s = {}, 0, 0
    for step in range(1, limit + 1):
        x = t[s][tape.get(h, 0)]
        if x is None: return f'HALTED at step {step}'
        tape[h] = x[0]; h += 1 if x[1] == 'R' else -1; s = x[2]
    return f'still running after {limit} steps'

limit = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in sorted(glob.glob(os.path.join(here, '*', '*.txt'))):
    s = [l for l in open(f) if not l.startswith('#')][0].strip()
    t = parse(s)
    syms = {len(r) for r in t}
    halts = sum(x is None for r in t for x in r)
    print(f'{os.path.basename(f):24s} {len(t):4d} states x {syms} symbols, {halts} halt/unused arm(s): {run(t, limit)}')
