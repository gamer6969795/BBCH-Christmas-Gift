"""Macro IR -> Minsky counter machine (CM).

IR programs are lists of instructions with fall-through.  Every macro has a
direct Python semantics (used by the fast IR interpreter) and an expansion into
primitive CM instructions:
    ('inc', r, nxt)          r += 1
    ('dec', r, nz, z)        if r>0: r -= 1, goto nz  else goto z
    ('halt',)
    ('beep', nxt)            no-op that marks a "beep" event
Temporaries T0..T3 are zero on entry and on exit of every macro.
"""
import itertools

TEMPS = ['T0', 'T1', 'T2', 'T3']


class Prog:
    def __init__(self, name):
        self.name = name
        self.code = []          # list of tuples
        self.labels = {}        # label -> index
        self.regs = []          # user registers (ordered)
        self.ret_tables = {}    # ra register -> list of return labels
        self._n = itertools.count()

    # ---------- construction helpers ----------
    def reg(self, *names):
        for n in names:
            assert n not in TEMPS
            if n not in self.regs:
                self.regs.append(n)
        return names[0] if len(names) == 1 else names

    def fresh(self, base='L'):
        return f'_{base}{next(self._n)}'

    def label(self, name):
        assert name not in self.labels, name
        self.labels[name] = len(self.code)
        return name

    def _e(self, *ins):
        for a in ins[1:]:
            pass
        self.code.append(tuple(ins))

    def __getattr__(self, op):
        if op.startswith('_') or op in ('code', 'labels', 'regs', 'name', 'ret_tables'):
            raise AttributeError(op)
        def f(*args):
            self.code.append((op,) + tuple(args))
        return f

    def call(self, sub, ra):
        """Call subroutine at label `sub`; `ra` is its return-address register."""
        tbl = self.ret_tables.setdefault(ra, [])
        back = self.fresh('ret')
        tbl.append(back)
        self.code.append(('set', ra, len(tbl)))
        self.code.append(('jmp', sub))
        self.label(back)

    def ret(self, ra):
        self.code.append(('ret', ra))

    def all_regs(self):
        regs = list(self.regs)
        for ins in self.code:
            for a in ins[1:]:
                if isinstance(a, str) and a in TEMPS and a not in regs:
                    pass
        for ra in self.ret_tables:
            if ra not in regs:
                regs.append(ra)
        return regs + TEMPS


# ---------------- IR interpreter (fast, macro-level) ----------------
class Halted(Exception):
    pass


def run_ir(p, max_steps=10**7, regs=None, on_beep=None, max_beeps=None, trace=None):
    R = {r: 0 for r in p.all_regs()}
    if regs:
        R.update(regs)
    code, L = p.code, p.labels
    pc, steps, beeps = 0, 0, 0
    while steps < max_steps:
        steps += 1
        ins = code[pc]
        op = ins[0]
        nxt = pc + 1
        if op == 'inc':
            R[ins[1]] += 1
        elif op == 'dec':
            if R[ins[1]] > 0:
                R[ins[1]] -= 1
            else:
                nxt = L[ins[2]]
        elif op == 'jmp':
            nxt = L[ins[1]]
        elif op == 'halt':
            return dict(halted=True, steps=steps, regs=R, beeps=beeps)
        elif op == 'beep':
            beeps += 1
            if on_beep:
                on_beep(R)
            if max_beeps and beeps >= max_beeps:
                return dict(halted=False, steps=steps, regs=R, beeps=beeps)
        elif op == 'clr':
            R[ins[1]] = 0
        elif op == 'set':
            R[ins[1]] = ins[2]
        elif op == 'addc':
            R[ins[1]] += ins[2]
        elif op == 'subc':
            R[ins[1]] = max(0, R[ins[1]] - ins[2])
        elif op == 'copy':
            R[ins[1]] = R[ins[2]]
        elif op == 'add':
            R[ins[1]] += R[ins[2]]
        elif op == 'sub':
            R[ins[1]] = max(0, R[ins[1]] - R[ins[2]])
        elif op == 'mul':
            R[ins[1]] = R[ins[2]] * R[ins[3]]
        elif op == 'divmod':
            q, r, a, b = ins[1:]
            if R[b] == 0:
                R[q], R[r] = 0, R[a]
            else:
                R[q], R[r] = divmod(R[a], R[b])
        elif op == 'cmp':  # cmp a b Llt Leq Lgt  (None = fall through)
            a, b = R[ins[1]], R[ins[2]]
            t = ins[3] if a < b else ins[4] if a == b else ins[5]
            if t is not None:
                nxt = L[t]
        elif op == 'jz':
            if R[ins[1]] == 0:
                nxt = L[ins[2]]
        elif op == 'jnz':
            if R[ins[1]] != 0:
                nxt = L[ins[2]]
        elif op == 'set_jmp':
            pass
        elif op == 'ret':
            v = R[ins[1]]
            R[ins[1]] = 0
            nxt = L[p.ret_tables[ins[1]][v - 1]]
        else:
            raise ValueError(op)
        if trace:
            trace(pc, ins, R)
        pc = nxt
    return dict(halted=False, steps=steps, regs=R, beeps=beeps)


# ---------------- expansion to CM ----------------
class Emitter:
    def __init__(self):
        self.ins = {}       # label -> instr (with symbolic labels)
        self.alias = {}     # label -> label
        self.order = []
        self._n = itertools.count()

    def new(self):
        return ('c', next(self._n))

    def put(self, lab, ins):
        assert lab not in self.ins and lab not in self.alias
        self.ins[lab] = ins
        self.order.append(lab)

    def link(self, lab, target):
        self.alias[lab] = target

    # primitive builders. each takes entry label and continuation label
    def clr(self, e, r, nxt):
        self.put(e, ('dec', r, e, nxt))

    def incs(self, e, r, c, nxt):
        if c == 0:
            self.link(e, nxt); return
        cur = e
        for i in range(c):
            n = nxt if i == c - 1 else self.new()
            self.put(cur, ('inc', r, n)); cur = n

    def decs(self, e, r, c, nxt):
        if c == 0:
            self.link(e, nxt); return
        cur = e
        for i in range(c):
            n = nxt if i == c - 1 else self.new()
            self.put(cur, ('dec', r, n, n)); cur = n

    def add(self, e, d, s, nxt, clear=False):
        assert d != s and 'T0' not in (d, s)
        L1, L2, L3, L4, L5 = (self.new() for _ in range(5))
        if clear:
            self.put(e, ('dec', d, e, L1))
        else:
            self.link(e, L1)
        self.put(L1, ('dec', s, L2, L4))
        self.put(L2, ('inc', d, L3))
        self.put(L3, ('inc', 'T0', L1))
        self.put(L4, ('dec', 'T0', L5, nxt))
        self.put(L5, ('inc', s, L4))

    def sub(self, e, d, s, nxt):
        assert d != s and 'T0' not in (d, s)
        L2, L4, L5, L6 = (self.new() for _ in range(4))
        self.put(e, ('dec', s, L2, L4))
        self.put(L2, ('inc', 'T0', e))
        self.put(L4, ('dec', 'T0', L5, nxt))
        self.put(L5, ('inc', s, L6))
        self.put(L6, ('dec', d, L4, L4))

    def mul(self, e, d, a, b, nxt):
        assert d not in (a, b) and not {'T0', 'T1'} & {d, a, b}
        c1, loop, body = self.new(), self.new(), self.new()
        self.put(e, ('dec', d, e, c1))
        self.add(c1, 'T1', b, loop)
        self.put(loop, ('dec', 'T1', body, nxt))
        self.add(body, d, a, loop)

    def divmod(self, e, q, r, a, b, nxt):
        assert len({q, r, a, b}) == 4 or (a == b and len({q, r, a}) == 3)
        assert not set(TEMPS) & {q, r, a, b}
        c1, c2, chk, bz0, bz1, cpy, out, inn, in2, in3, subok, short, s1, s2 = \
            (self.new() for _ in range(14))
        self.put(e, ('dec', q, e, c1))
        self.put(c1, ('dec', r, c1, chk))
        # jz b
        self.put(chk, ('dec', b, bz1, bz0))
        self.put(bz1, ('inc', b, cpy))
        self.add(bz0, r, a, nxt)                  # b == 0 : r = a
        self.add(cpy, 'T1', a, out)
        self.add(out, 'T2', b, inn)
        self.put(inn, ('dec', 'T2', in2, subok))
        self.put(in2, ('dec', 'T1', in3, short))
        self.put(in3, ('inc', 'T3', inn))
        self.put(subok, ('dec', 'T3', subok, s2))
        self.put(s2, ('inc', q, out))
        self.put(short, ('dec', 'T2', short, s1))
        self.put(s1, ('dec', 'T3', c2, nxt))
        self.put(c2, ('inc', r, s1))

    def cmp(self, e, a, b, lt, eq, gt):
        c1, loop, x, y, gtl, ltl = (self.new() for _ in range(6))
        assert not {'T0', 'T1', 'T2'} & {a, b}
        self.add(e, 'T1', a, c1)
        self.add(c1, 'T2', b, loop)
        self.put(loop, ('dec', 'T1', x, y))
        self.put(x, ('dec', 'T2', loop, gtl))
        self.put(y, ('dec', 'T2', ltl, eq))
        self.put(gtl, ('dec', 'T1', gtl, gt))
        self.put(ltl, ('dec', 'T2', ltl, lt))


def to_cm(p):
    """Expand IR program into a resolved CM instruction list (index 0 = start)."""
    em = Emitter()
    lab = {i: ('ir', i) for i in range(len(p.code) + 1)}
    L = lambda name: ('ir', p.labels[name])
    for i, ins in enumerate(p.code):
        e, nxt = ('ir', i), ('ir', i + 1)
        op = ins[0]
        if op == 'inc':
            em.put(e, ('inc', ins[1], nxt))
        elif op == 'dec':
            em.put(e, ('dec', ins[1], nxt, L(ins[2])))
        elif op == 'jmp':
            em.link(e, L(ins[1]))
        elif op == 'halt':
            em.put(e, ('halt',))
        elif op == 'beep':
            em.put(e, ('beep', nxt))
        elif op == 'clr':
            em.clr(e, ins[1], nxt)
        elif op == 'set':
            if ins[2] == 0:
                em.clr(e, ins[1], nxt)
            else:
                c = em.new(); em.clr(e, ins[1], c); em.incs(c, ins[1], ins[2], nxt)
        elif op == 'addc':
            em.incs(e, ins[1], ins[2], nxt)
        elif op == 'subc':
            em.decs(e, ins[1], ins[2], nxt)
        elif op == 'copy':
            em.add(e, ins[1], ins[2], nxt, clear=True)
        elif op == 'add':
            em.add(e, ins[1], ins[2], nxt)
        elif op == 'sub':
            em.sub(e, ins[1], ins[2], nxt)
        elif op == 'mul':
            em.mul(e, ins[1], ins[2], ins[3], nxt)
        elif op == 'divmod':
            em.divmod(e, *ins[1:5], nxt)
        elif op == 'cmp':
            t = [nxt if x is None else L(x) for x in ins[3:6]]
            em.cmp(e, ins[1], ins[2], *t)
        elif op == 'jz':
            c = em.new()
            em.put(e, ('dec', ins[1], c, L(ins[2])))
            em.put(c, ('inc', ins[1], nxt))
        elif op == 'jnz':
            c = em.new()
            em.put(e, ('dec', ins[1], c, nxt))
            em.put(c, ('inc', ins[1], L(ins[2])))
        elif op == 'ret':
            ra = ins[1]
            tbl = [L(x) for x in p.ret_tables[ra]]
            cur = e
            # first dec: v>=1 guaranteed
            nodes = [em.new() for _ in tbl]
            em.put(cur, ('dec', ra, nodes[0], tbl[0]))
            for k in range(len(tbl)):
                last = k == len(tbl) - 1
                em.put(nodes[k], ('dec', ra, nodes[k + 1] if not last else tbl[k], tbl[k]))
        else:
            raise ValueError(op)
    end = ('ir', len(p.code))
    if end not in em.ins:
        em.put(end, ('halt',))   # falling off the end halts

    def res(x):
        seen = set()
        while x in em.alias:
            assert x not in seen, 'jump loop'
            seen.add(x); x = em.alias[x]
        return x
    start = res(('ir', 0))
    # BFS order from start
    order, idx, q = [], {}, [start]
    while q:
        x = q.pop(0)
        if x in idx:
            continue
        idx[x] = len(order); order.append(x)
        ins = em.ins[x]
        for t in ins[2:] if ins[0] == 'dec' else ins[2:3] if ins[0] == 'inc' else ins[1:2] if ins[0] == 'beep' else ():
            q.append(res(t))
    out = []
    for x in order:
        ins = em.ins[x]
        if ins[0] == 'inc':
            out.append(('inc', ins[1], idx[res(ins[2])]))
        elif ins[0] == 'dec':
            out.append(('dec', ins[1], idx[res(ins[2])], idx[res(ins[3])]))
        elif ins[0] == 'beep':
            out.append(('beep', idx[res(ins[1])]))
        else:
            out.append(('halt',))
    return out


def run_cm(cm, regs_init=None, max_steps=10**7, max_beeps=None):
    R = dict(regs_init or {})
    pc, steps, beeps = 0, 0, 0
    while steps < max_steps:
        ins = cm[pc]; steps += 1
        if ins[0] == 'inc':
            R[ins[1]] = R.get(ins[1], 0) + 1; pc = ins[2]
        elif ins[0] == 'dec':
            v = R.get(ins[1], 0)
            if v:
                R[ins[1]] = v - 1; pc = ins[2]
            else:
                pc = ins[3]
        elif ins[0] == 'beep':
            beeps += 1; pc = ins[1]
            if max_beeps and beeps >= max_beeps:
                return dict(halted=False, steps=steps, regs=R, beeps=beeps, pc=pc)
        else:
            return dict(halted=True, steps=steps, regs=R, beeps=beeps, pc=pc)
    return dict(halted=False, steps=steps, regs=R, beeps=beeps, pc=pc)
