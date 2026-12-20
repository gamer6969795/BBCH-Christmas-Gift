"""Compile an n-state, m-symbol machine into a 3-state machine (Shannon-style state transfer).

Machine states: A = "act" (the simulated head cell is being processed), B = travelling right,
C = travelling left.  Tape symbols:
  p(k)    0..m-1        plain simulated symbol k (p(0) is blank)
  i(k,u)                cell that is receiving a simulated state, counter u = 1..L
  o(w,v)                cell that has just been written with w and is sending label v
A simulated step from state s reading k writes o(w, lab(s')) and moves in direction d.  The head
then bounces between the two cells.  Each bounce lowers the sender's counter by one and raises
the receiver's counter by one.  When the sender reaches v = 1 it becomes p(w), and the head
returns to the receiver in state A.  The receiver then holds i(k, lab(s')), and A on it performs
s' on k.  So the compiled machine halts exactly when the source machine halts, it takes at least
as many steps, and its tape decodes to the source tape whenever it is in state A.

Usage: python3 three_state.py SOURCE.txt OUT.txt [lockstep_steps]
"""
import itertools, re, sys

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

def plan(t):
    m = len(t[0]); T = {w: set() for w in range(m)}
    for r in t:
        for x in r:
            if x: T[x[0]].add(x[2])
    best = None
    for order in itertools.permutations(range(m)):
        lab = {}; cost = 0
        for w in order:
            for s in sorted(T[w]): lab.setdefault(s, len(lab) + 1)
            if T[w]: cost += max(lab[s] for s in T[w])
        if best is None or cost < best[0]: best = (cost, dict(lab))
    return best[1], T

def compile3(t):
    lab, T = plan(t); m = len(t[0]); L = len(lab); inv = {l: s for s, l in lab.items()}
    sym = {('p', k): k for k in range(m)}
    for k in range(m):
        for u in range(1, L + 1): sym[('i', k, u)] = len(sym)
    for w in range(m):
        for v in range(1, max((lab[s] for s in T[w]), default=0) + 1): sym[('o', w, v)] = len(sym)
    A, B, C = 0, 1, 2
    tab = [[None] * len(sym) for _ in range(3)]
    def act(s, k):
        x = t[s][k]
        if x is None: return 'HALT'
        w, d, s2 = x
        return (sym[('o', w, lab[s2])], d, B if d == 'R' else C)
    for key, c in sym.items():
        if key[0] == 'p':
            k = key[1]
            tab[B][c] = (sym[('i', k, 1)], 'L', C); tab[C][c] = (sym[('i', k, 1)], 'R', B)
            if k == 0: tab[A][c] = act(0, 0)          # start: source state 1 on blank
        elif key[0] == 'i':
            _, k, u = key
            if u < L:
                tab[B][c] = (sym[('i', k, u + 1)], 'L', C); tab[C][c] = (sym[('i', k, u + 1)], 'R', B)
            tab[A][c] = act(inv[u], k)
        else:
            _, w, v = key
            if v > 1:
                tab[C][c] = (sym[('o', w, v - 1)], 'R', B); tab[B][c] = (sym[('o', w, v - 1)], 'L', C)
            else:
                tab[C][c] = (w, 'R', A); tab[B][c] = (w, 'L', A)
    return tab, sym, lab

def lockstep(t, tab, sym, lab, nsteps):
    """Run source and compiled machines together; compare state, symbol, head and decoded tape."""
    rs = {c: k for k, c in sym.items()}; inv = {l: s for s, l in lab.items()}
    ot, oh, os_ = {}, 0, 0; ct, ch, cs = {}, 0, 0; total = 0
    for step in range(nsteps):
        while cs != 0:
            x = tab[cs][ct.get(ch, 0)]
            assert x not in (None, 'HALT'), 'reached an unused arm'
            ct[ch] = x[0]; ch += 1 if x[1] == 'R' else -1; cs = x[2]; total += 1
        key = rs[ct.get(ch, 0)]
        sc = 0 if key[0] == 'p' else inv[key[2]]
        assert (sc, key[1], ch) == (os_, ot.get(oh, 0), oh), f'mismatch at source step {step}'
        if step % 5000 == 0:
            assert {p: rs[v][1] for p, v in ct.items() if rs[v][1]} == {p: v for p, v in ot.items() if v}
        ox = t[os_][ot.get(oh, 0)]; x = tab[0][ct.get(ch, 0)]
        if ox is None: assert x == 'HALT'; return step, total
        ct[ch] = x[0]; ch += 1 if x[1] == 'R' else -1; cs = x[2]; total += 1
        ot[oh] = ox[0]; oh += 1 if ox[1] == 'R' else -1; os_ = ox[2]
    return nsteps, total

def dump(tab):
    lines = []
    for i, row in enumerate(tab):
        ent = ['---' if x is None else '1R0' if x == 'HALT' else f'{x[0]}{x[1]}{x[2] + 1}' for x in row]
        lines.append(f'{i + 1} ' + ' '.join(ent))
    return '\n'.join(lines)

if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    hdr = [l for l in open(src) if l.startswith('#')]
    t = parse([l for l in open(src) if not l.startswith('#')][0].strip())
    tab, sym, lab = compile3(t)
    steps, total = lockstep(t, tab, sym, lab, n)
    print(f'{src}: {len(t)}x{len(t[0])} -> 3 states x {len(sym)} symbols; lockstep OK for {steps} source steps ({total} compiled steps)')
    if out != '-':
        open(out, 'w').write(f'# 3-state, {len(sym)}-symbol compilation of {src.split("/")[-1]} ({len(t)} states, {len(t[0])} symbols)\n'
            + ''.join('# source ' + l[2:] for l in hdr[:4])
            + '# Format: one row per state (1 = start); entry per symbol 0..K-1 as <write><L/R><next>; next 0 = halt; --- = never used\n'
            + f'# Lockstep-checked against the source for {steps} source steps (src/three_state.py)\n' + dump(tab) + '\n')
