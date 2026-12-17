import sys
from collections import defaultdict
import re
def sname(i):
    from string import ascii_uppercase as U
    return U[i] if i < 26 else U[i // 26 - 1] + U[i % 26]
def parse(s):
    rows = s.split('_'); T = {}
    for i, r in enumerate(rows):
        toks = re.findall(r'---|[0-9][LR][A-Z]+', r)
        for sym, t in enumerate(toks):
            T[(sname(i), sym)] = None if t == '---' else (int(t[0]), t[1], t[2:])
    return T
def run(T, steps, watch=None):
    tape, pos, s = defaultdict(int), 0, 'A'
    for n in range(steps):
        t = T[(s, tape[pos])]
        if t is None: return n, tape, pos, s, True
        if watch: watch(n, s, tape, pos)
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; s = t[2]
    return steps, tape, pos, s, False
def show(tape, pos=None):
    ks = [k for k, v in tape.items() if v]
    if not ks: return ''
    return ''.join(str(tape[i]) for i in range(min(ks), max(ks) + 1))
