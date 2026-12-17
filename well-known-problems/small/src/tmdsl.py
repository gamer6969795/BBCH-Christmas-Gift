"""Tiny DSL for hand-written multi-symbol TMs + simulator + standard-format export."""
from collections import defaultdict


class TM:
    def __init__(self, symbols, start):
        self.sym = list(symbols)            # index 0 must be blank
        self.idx = {s: i for i, s in enumerate(self.sym)}
        self.start = start
        self.T = defaultdict(dict)          # state -> sym -> (write, move, next) ; next None = halt
        self.order = [start]

    def rule(self, state, reads, write=None, move='R', nxt=None):
        """write=None keeps the read symbol."""
        if state not in self.order:
            self.order.append(state)
        for r in reads:
            assert r not in self.T[state], (state, r)
            self.T[state][r] = (r if write is None else write, move, nxt)
            if nxt is not None and nxt not in self.order:
                self.order.append(nxt)

    def halt(self, state, reads):
        for r in reads:
            self.T[state][r] = None

    def run(self, max_steps, watch=None):
        tape, pos, s, steps = defaultdict(lambda: self.sym[0]), 0, self.start, 0
        while steps < max_steps:
            r = tape[pos]
            if r not in self.T[s]:
                raise KeyError(f'undefined transition {s} on {r} (unreachable by design)')
            t = self.T[s][r]
            if t is None:
                return dict(halted=True, steps=steps, tape=tape, pos=pos, state=s)
            tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1
            if watch:
                watch(s, t[2], tape, pos)
            s = t[2]; steps += 1
        return dict(halted=False, steps=steps, tape=tape, pos=pos, state=s)

    def n_states(self):
        return len(self.order)

    def text(self):
        from string import ascii_uppercase as U
        name = lambda i: U[i] if i < 26 else U[i // 26 - 1] + U[i % 26]
        sid = {s: i for i, s in enumerate(self.order)}
        rows = []
        for s in self.order:
            row = ''
            for k, sym in enumerate(self.sym):
                t = self.T[s].get(sym)
                if t is None:
                    row += '---'
                else:
                    row += f'{self.idx[t[0]]}{t[1]}{name(sid[t[2]])}'
            rows.append(row)
        return '_'.join(rows)


def tape_str(tape):
    ks = [k for k, v in tape.items() if v != '0']
    if not ks:
        return ''
    return ''.join(tape[i] for i in range(min(ks), max(ks) + 1))


def minimized(m, protect=()):
    """Moore-minimize a DSL TM; returns a new TM with merged states (start kept first)."""
    from collections import deque
    seen, q = {m.start}, deque([m.start])
    while q:
        s = q.popleft()
        for t in m.T[s].values():
            if t and t[2] not in seen:
                seen.add(t[2]); q.append(t[2])
    names = sorted(seen)
    shape = lambda s: (s if s in protect else None,) + tuple('u' if x not in m.T[s] else None if m.T[s][x] is None else m.T[s][x][:2] for x in m.sym)
    keys, cls = {}, {}
    for s in names:
        cls[s] = keys.setdefault(shape(s), len(keys))
    while True:
        k2, new = {}, {}
        for s in names:
            sig = (cls[s],) + tuple(cls[m.T[s][x][2]] if m.T[s].get(x) else None for x in m.sym)
            new[s] = k2.setdefault(sig, len(k2))
        if len(k2) == len(keys):
            break
        cls, keys = new, k2
    rep = {}
    for s in names:
        rep.setdefault(cls[s], s)
    out = TM(m.sym, rep[cls[m.start]])
    out.order = []
    q = deque([m.start])
    done = set()
    while q:
        s = rep[cls[q.popleft()]]
        if s in done: continue
        done.add(s); out.order.append(s)
        for x, t in m.T[s].items():
            if t is None:
                out.T[s][x] = None
            else:
                out.T[s][x] = (t[0], t[1], rep[cls[t[2]]]); q.append(t[2])
    return out
