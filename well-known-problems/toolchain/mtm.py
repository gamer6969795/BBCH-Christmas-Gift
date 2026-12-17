"""IR -> multi-symbol TM, compiling each macro straight to a few TM states.

Tape: cell 0 holds a permanent tombstone '~'; data cells to its right form a
contiguous region.  Counter r = number of cells holding symbol r (any order).
Marked copies r' are used by zig-zag macros.  INC appends at the right end,
DEC turns one r cell into a tombstone.  Every IR instruction starts at cell 0.
"""
from collections import defaultdict
from cm import Prog

HALT = ('HALT',)


class MB:
    def __init__(self, p):
        self.p = p
        self.S = defaultdict(dict)
        self.n = 0
        regs = set()
        for ins in p.code:
            for a in ins[1:]:
                if isinstance(a, str) and (a in p.regs or a in p.ret_tables or a.startswith('T')):
                    regs.add(a)
        regs |= set(p.ret_tables) | {'TD', 'TM'}
        self.regs = sorted(regs)
        self.syms = ['_', '~'] + self.regs + [r + "'" for r in self.regs]
        self.NB = [s for s in self.syms if s != '_']

    def new(self, tag='s'):
        self.n += 1
        return (tag, self.n)

    def r(self, st, reads, write, move, nxt):
        for x in reads:
            assert x not in self.S[st], (st, x)
            if nxt == HALT:
                self.S[st][x] = None
            else:
                self.S[st][x] = (x if write is None else write, move, nxt)

    def others(self, *ex):
        return [s for s in self.NB if s not in ex]

    def ret(self, t):
        """state: walk left to cell 0, then continue at t (at cell 0)."""
        if t == HALT:
            return HALT
        st = ('RET', t)
        if st not in self.S:
            self.r(st, self.NB, None, 'L', st)
            self.r(st, '_', None, 'R', t)
        return st

    # ---------- macros: e = entry state (at cell 0), nx = continuation ----------
    def inc(self, e, r, nx):
        self.r(e, self.NB, None, 'R', e)
        self.r(e, '_', r, 'L', self.ret(nx))

    def dec(self, e, r, nz, z):
        self.r(e, [r], '~', 'L', self.ret(nz))
        self.r(e, self.others(r), None, 'R', e)
        self.r(e, '_', None, 'L', self.ret(z))

    def clr(self, e, r, nx, then_write=0, keep=False):
        if keep:
            self.r(e, self.NB, None, 'R', e)
        else:
            self.r(e, [r], '~', 'R', e)
            self.r(e, self.others(r), None, 'R', e)
        if then_write == 0:
            self.r(e, '_', None, 'L', self.ret(nx)); return
        cur = e
        for k in range(then_write):
            last = k == then_write - 1
            nxt = self.ret(nx) if last else self.new()
            self.r(cur, '_', r, 'L' if last else 'R', nxt)
            cur = nxt

    def test(self, e, r, nonzero, zero):
        self.r(e, [r], None, 'L', self.ret(nonzero))
        self.r(e, self.others(r), None, 'R', e)
        self.r(e, '_', None, 'L', self.ret(zero))

    def add(self, e, d, s, nx):
        assert d != s
        sm = s + "'"
        z2, z3, u = self.new(), self.new(), self.new()
        self.r(e, [s], sm, 'R', z2)
        self.r(e, self.others(s), None, 'R', e)
        self.r(e, '_', None, 'L', u)
        self.r(z2, self.NB, None, 'R', z2)
        self.r(z2, '_', d, 'L', self.ret(e))
        self.r(u, [sm], s, 'L', u)
        self.r(u, self.others(sm), None, 'L', u)
        self.r(u, '_', None, 'R', nx)

    def unmark_then(self, e, regs, nx):
        for x in regs:
            self.r(e, [x + "'"], x, 'R', e)
        self.r(e, self.others(*[x + "'" for x in regs]), None, 'R', e)
        self.r(e, '_', None, 'L', self.ret(nx))

    def sub(self, e, d, s, nx):
        assert d != s
        sm = s + "'"
        z2, u = self.new(), self.new()
        self.r(e, [s], sm, 'L', self.ret(z2))
        self.r(e, self.others(s), None, 'R', e)
        self.r(e, '_', None, 'L', self.ret(u))
        self.r(z2, [d], '~', 'L', self.ret(e))
        self.r(z2, self.others(d), None, 'R', z2)
        self.r(z2, '_', None, 'L', self.ret(e))
        self.unmark_then(u, [s], nx)

    def cmp(self, e, a, b, lt, eq, gt):
        assert a != b
        z2, y, ul, ue, ug = (self.new() for _ in range(5))
        self.r(e, [a], a + "'", 'L', self.ret(z2))
        self.r(e, self.others(a), None, 'R', e)
        self.r(e, '_', None, 'L', self.ret(y))
        self.r(z2, [b], b + "'", 'L', self.ret(e))
        self.r(z2, self.others(b), None, 'R', z2)
        self.r(z2, '_', None, 'L', self.ret(ug))
        self.r(y, [b], None, 'L', self.ret(ul))
        self.r(y, self.others(b), None, 'R', y)
        self.r(y, '_', None, 'L', self.ret(ue))
        self.unmark_then(ul, [a, b], lt)
        self.unmark_then(ue, [a, b], eq)
        self.unmark_then(ug, [a, b], gt)

    def mul(self, e, d, a, b, nx):
        if a == b:
            c, m2, c2 = self.new(), self.new(), self.new()
            self.clr(e, 'TM', None, keep=True) if False else None
            self.add(e, 'TM', b, m2)
            self.mul(m2, d, a, 'TM', c2)
            self.clr(c2, 'TM', nx)
            return
        assert d not in (a, b)
        m1, ad, ub = self.new(), self.new(), self.new()
        self.clr(e, d, m1)
        self.r(m1, [b], b + "'", 'L', self.ret(ad))
        self.r(m1, self.others(b), None, 'R', m1)
        self.r(m1, '_', None, 'L', self.ret(ub))
        self.add(ad, d, a, m1)
        self.unmark_then(ub, [b], nx)

    def divmod(self, e, q, rr, a, b, nx):
        assert len({q, rr, a, b}) == 4
        c1, c2, chk, mv, r1, r2, qa, s0, s1, s2 = (self.new() for _ in range(10))
        self.clr(e, q, c1)
        self.clr(c1, rr, c2)
        self.add(c2, 'TD', a, chk)
        self.test(chk, b, r1, mv)
        # b == 0: r <- TD (relabel in place)
        self.r(mv, ['TD'], rr, 'R', mv)
        self.r(mv, self.others('TD'), None, 'R', mv)
        self.r(mv, '_', None, 'L', self.ret(nx))
        # round: mark one b, consume one TD
        self.r(r1, [b], b + "'", 'L', self.ret(r2))
        self.r(r1, self.others(b), None, 'R', r1)
        self.r(r1, '_', None, 'L', self.ret(qa))           # all of b marked: q += 1
        self.r(r2, ['TD'], '~', 'L', self.ret(r1))
        self.r(r2, self.others('TD'), None, 'R', r2)
        self.r(r2, '_', None, 'L', self.ret(s0))           # TD exhausted
        self.r(qa, [b + "'"], b, 'R', qa)
        self.r(qa, self.others(b + "'"), None, 'R', qa)
        self.r(qa, '_', q, 'L', self.ret(r1))
        # remainder = (#marked) - 1
        self.r(s0, [b + "'"], b, 'L', self.ret(s1))
        self.r(s0, self.others(b + "'"), None, 'R', s0)
        self.r(s1, [b + "'"], b, 'R', s2)
        self.r(s1, self.others(b + "'"), None, 'R', s1)
        self.r(s1, '_', None, 'L', self.ret(nx))
        self.r(s2, self.NB, None, 'R', s2)
        self.r(s2, '_', rr, 'L', self.ret(s1))


def compile_ir(p):
    mb = MB(p)
    L = p.labels

    def entry(i):
        seen = set()
        while True:
            if i >= len(p.code) or p.code[i][0] == 'halt':
                return HALT
            if p.code[i][0] == 'jmp':
                assert i not in seen; seen.add(i)
                i = L[p.code[i][1]]; continue
            return ('E', i)

    lab = lambda name: entry(L[name])
    for i, ins in enumerate(p.code):
        op = ins[0]
        if op in ('jmp', 'halt'):
            continue
        e, nx = ('E', i), entry(i + 1)
        if op == 'inc': mb.inc(e, ins[1], nx)
        elif op == 'dec': mb.dec(e, ins[1], nx, lab(ins[2]))
        elif op == 'clr': mb.clr(e, ins[1], nx)
        elif op == 'set': mb.clr(e, ins[1], nx, then_write=ins[2])
        elif op == 'addc':
            if ins[2] == 0: raise ValueError
            mb.clr(e, ins[1], nx, then_write=ins[2], keep=True)
        elif op == 'subc':
            cur = e
            for k in range(ins[2]):
                n2 = nx if k == ins[2] - 1 else mb.new()
                mb.dec(cur, ins[1], n2, n2); cur = n2
        elif op == 'copy':
            c = mb.new(); mb.clr(e, ins[1], c); mb.add(c, ins[1], ins[2], nx)
        elif op == 'add': mb.add(e, ins[1], ins[2], nx)
        elif op == 'sub': mb.sub(e, ins[1], ins[2], nx)
        elif op == 'mul': mb.mul(e, ins[1], ins[2], ins[3], nx)
        elif op == 'divmod': mb.divmod(e, *ins[1:5], nx)
        elif op == 'cmp':
            t = [nx if x is None else lab(x) for x in ins[3:6]]
            mb.cmp(e, ins[1], ins[2], *t)
        elif op == 'jz': mb.test(e, ins[1], nx, lab(ins[2]))
        elif op == 'jnz': mb.test(e, ins[1], lab(ins[2]), nx)
        elif op == 'beep':
            b2 = mb.new()
            mb.r(e, '~', None, 'L', b2)
            mb.r(b2, '_', None, 'R', nx)
            mb.beep = e
        elif op == 'ret':
            ra = ins[1]
            tbl = [lab(x) for x in p.ret_tables[ra]]
            nodes = [mb.new() for _ in tbl]
            mb.dec(e, ra, nodes[0], tbl[0])
            for k in range(len(tbl)):
                last = k == len(tbl) - 1
                mb.dec(nodes[k], ra, tbl[k] if last else nodes[k + 1], tbl[k])
        else:
            raise ValueError(op)
    start = ('I', 0)
    mb.r(start, '_', '~', 'L', ('I', 1))
    mb.r(('I', 1), '_', None, 'R', entry(0))
    return mb, start


def minimize(mb, start):
    S = mb.S
    beep = getattr(mb, 'beep', None)
    seen, q = {start}, [start]
    while q:
        s = q.pop()
        for t in S[s].values():
            if t and t[2] not in seen:
                seen.add(t[2]); q.append(t[2])
    names = sorted(seen, key=repr)
    syms = mb.syms
    shape = lambda s: (s == beep,) + tuple('u' if x not in S[s] else None if S[s][x] is None else S[s][x][:2] for x in syms)
    keys, cls = {}, {}
    for s in names:
        cls[s] = keys.setdefault(shape(s), len(keys))
    while True:
        k2, new = {}, {}
        for s in names:
            sig = (cls[s],) + tuple(cls[S[s][x][2]] if S[s].get(x) else None for x in syms)
            new[s] = k2.setdefault(sig, len(k2))
        if len(k2) == len(keys):
            break
        cls, keys = new, k2
    rep = {}
    for s in names:
        rep.setdefault(cls[s], s)
    order, idx, qq = [], {}, [cls[start]]
    while qq:
        c = qq.pop(0)
        if c in idx: continue
        idx[c] = len(order); order.append(c)
        for x in syms:
            t = S[rep[c]].get(x)
            if t: qq.append(cls[t[2]])
    used = set()
    for c in order:
        for x, t in S[rep[c]].items():
            used.add(x)
            if t: used.add(t[0])
    usyms = [x for x in syms if x in used or x == '_']
    table = [{x: (None if S[rep[c]].get(x) is None else (S[rep[c]][x][0], S[rep[c]][x][1], idx[cls[S[rep[c]][x][2]]]))
              for x in usyms if x in S[rep[c]]} for c in order]
    return dict(table=table, syms=usyms, beep=None if beep is None else idx[cls[beep]], cls=cls, idx=idx)


def run(table, max_steps, beep=None):
    tape, pos, s, steps, beeps = defaultdict(lambda: '_'), 0, 0, 0, 0
    while steps < max_steps:
        x = tape[pos]
        if x not in table[s]:
            raise KeyError(('unreachable transition reached', s, x))
        t = table[s][x]
        if t is None:
            return dict(halted=True, steps=steps, tape=tape, beeps=beeps)
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; s = t[2]; steps += 1
        if s == beep: beeps += 1
    return dict(halted=False, steps=steps, tape=tape, beeps=beeps)


def regs_of(tape):
    c = defaultdict(int)
    for v in tape.values():
        if v not in ('_', '~'):
            c[v.rstrip("'")] += 1
    return c


def to_text(M):
    from tm import state_name
    syms = M['syms']
    sid = {x: i for i, x in enumerate(syms)}
    rows = []
    for row in M['table']:
        cells = []
        for x in syms:
            t = row.get(x)
            cells.append('---' if t is None else f'{sid[t[0]]}{t[1]}{state_name(t[2])}')
        rows.append(' '.join(cells))
    return rows
