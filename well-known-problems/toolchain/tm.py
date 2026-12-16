"""Counter machine -> 2-symbol, 1-tape Turing machine.

Tape layout: counters c_1..c_k as blocks 1^(c_j+1) separated by single 0s,
nothing but 0s left of block 1 / right of block k.  "home" = cell just left of
block 1 (always 0).  Each CM instruction's code starts at home.

A transition is None (undefined => halt, written '---') or (write, move, next).
"""
from collections import defaultdict, deque


def compile_cm(cm, reg_order=None):
    regs = []
    freq = defaultdict(int)
    for ins in cm:
        if ins[0] in ('inc', 'dec'):
            freq[ins[1]] += 1
    if reg_order is None:
        reg_order = sorted(freq, key=lambda r: -freq[r])
    blk = {r: j + 1 for j, r in enumerate(reg_order)}
    k = len(reg_order)

    S = {}            # name -> [t0, t1]
    beep_states = set()
    halt_idx = {i for i, ins in enumerate(cm) if ins[0] == 'halt'}

    def E(i):
        return None if i in halt_idx else ('E', i)

    def T(w, m, nxt):
        return None if nxt is None else (w, m, nxt)

    def ret(i, tag):
        """states that walk back home then go to instruction i. returns entry name"""
        nxt = E(i)
        if nxt is None:
            return None
        r0, r1 = ('R0', i), ('R1', i)
        S[r0] = [(0, 'L', r1), (1, 'L', r0)]
        S[r1] = [(0, 'R', nxt), (1, 'L', r0)]
        return r0

    def nav(i, j, last):
        """j states from home; the j-th, reading the separator before block j,
        moves onto block j's first cell into `last`."""
        names = [('N', i, t) for t in range(1, j + 1)]
        for t, n in enumerate(names):
            nx = names[t + 1] if t + 1 < len(names) else last
            S[n] = [(0, 'R', nx), (1, 'R', n)]
        return names[0]

    for i, ins in enumerate(cm):
        if ins[0] == 'halt':
            continue
        if ins[0] == 'beep':
            b0, b1 = ('E', i), ('Bq', i)
            S[b0] = [(0, 'L', b1), None]
            S[b1] = [T(0, 'R', E(ins[1])), None]
            beep_states.add(b0)
            continue
        j = blk[ins[1]]
        if ins[0] == 'inc':
            X, Y = ('X', i), ('Y', i)
            r0 = ret(ins[2], 'n')
            names = [('E', i)] + [('N', i, t) for t in range(2, j + 2)]
            for t, n in enumerate(names):
                if t + 1 < len(names):
                    S[n] = [(0, 'R', names[t + 1]), (1, 'R', n)]
                else:
                    S[n] = [(1, 'R', X), (1, 'R', n)]
            S[X] = [T(0, 'L', r0), (0, 'R', Y)]
            S[Y] = [(1, 'R', X), (1, 'R', Y)]
        else:  # dec
            nz, z = ins[2], ins[3]
            rA, rB = ret(nz, 'nz'), ret(z, 'z')
            D = [('D', i, t) for t in range(8)]
            names = [('E', i)] + [('N', i, t) for t in range(2, j + 1)]
            for t, n in enumerate(names):
                nx = names[t + 1] if t + 1 < len(names) else D[0]
                S[n] = [(0, 'R', nx), (1, 'R', n)]
            S[D[0]] = [None, (1, 'R', D[1])]
            S[D[1]] = [T(0, 'L', rB), (1, 'R', D[2])]
            S[D[2]] = [(0, 'R', D[3]), (1, 'R', D[2])]
            S[D[3]] = [(0, 'L', D[4]), (1, 'L', D[6])]
            S[D[4]] = [(0, 'L', D[5]), None]
            S[D[5]] = [None, T(0, 'L', rA)]
            S[D[6]] = [(1, 'L', D[7]), None]
            S[D[7]] = [None, (0, 'R', D[2])]
    # init: write blocks right-to-left, end at home
    init = [('Z', t) for t in range(2 * k - 1)]
    for t, n in enumerate(init):
        nx = init[t + 1] if t + 1 < len(init) else E(0)
        w = 1 if t % 2 == 0 else 0
        S[n] = [T(w, 'L', nx), None]
    start = init[0]
    return dict(states=S, start=start, beep=beep_states, reg_order=reg_order)


def minimize(M):
    S, start, beep = M['states'], M['start'], M['beep']
    # reachable
    seen, q = {start}, deque([start])
    while q:
        s = q.popleft()
        for t in S[s]:
            if t and t[2] not in seen:
                seen.add(t[2]); q.append(t[2])
    names = sorted(seen, key=repr)
    shape = lambda s: (s in beep,) + tuple(None if t is None else t[:2] for t in S[s])
    cls = {}
    keys = {}
    for s in names:
        cls[s] = keys.setdefault(shape(s), len(keys))
    while True:
        keys2, new = {}, {}
        for s in names:
            sig = (cls[s],) + tuple(None if t is None else cls[t[2]] for t in S[s])
            new[s] = keys2.setdefault(sig, len(keys2))
        if len(keys2) == len(keys):
            break
        cls, keys = new, keys2
    # build quotient, BFS renumber from start
    rep = {}
    for s in names:
        rep.setdefault(cls[s], s)
    order, idx, q = [], {}, deque([cls[start]])
    while q:
        c = q.popleft()
        if c in idx:
            continue
        idx[c] = len(order); order.append(c)
        for t in S[rep[c]]:
            if t:
                q.append(cls[t[2]])
    table = []
    for c in order:
        row = []
        for t in S[rep[c]]:
            row.append(None if t is None else (t[0], t[1], idx[cls[t[2]]]))
        table.append(row)
    beep_idx = sorted({idx[cls[s]] for s in beep if s in cls})
    return dict(table=table, beep=beep_idx, reg_order=M['reg_order'])


def state_name(i):
    """Spreadsheet-style names: A..Z, AA..AZ, BA.. (bijective base 26)."""
    s, i = '', i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def to_text(table, numeric=False):
    nm = (lambda i: str(i)) if numeric else state_name
    rows = []
    for row in table:
        rows.append(''.join('---' if t is None else f'{t[0]}{t[1]}{nm(t[2])}' for t in row))
    return '_'.join(rows)


def to_csv(table, beep=()):
    out = ['state,read,write,move,next']
    for i, row in enumerate(table):
        for r, t in enumerate(row):
            if t is None:
                out.append(f'{state_name(i)},{r},-,-,HALT')
            else:
                out.append(f'{state_name(i)},{r},{t[0]},{t[1]},{state_name(t[2])}')
    return '\n'.join(out)


def run_tm_py(table, max_steps, beep=()):
    tape, pos, s, steps, beeps = defaultdict(int), 0, 0, 0, 0
    bs = set(beep)
    while steps < max_steps:
        t = table[s][tape[pos]]
        if t is None:
            return dict(halted=True, steps=steps, tape=tape, pos=pos, beeps=beeps)
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; s = t[2]; steps += 1
        if s in bs:
            beeps += 1
    return dict(halted=False, steps=steps, tape=tape, pos=pos, beeps=beeps)


def decode(tape, k):
    """read the k counters from a tape dict/array"""
    cells = sorted(p for p, v in tape.items() if v)
    if not cells:
        return None
    p = cells[0]
    vals = []
    for _ in range(k):
        n = 0
        while tape.get(p, 0):
            n += 1; p += 1
        vals.append(n - 1)
        p += 1
    return vals
