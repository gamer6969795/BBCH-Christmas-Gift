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
