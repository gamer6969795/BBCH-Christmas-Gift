"""Lockstep: unminimized multi-symbol TM vs IR interpreter. At every IR
instruction entry state the tape's symbol counts must equal the IR registers."""
from collections import defaultdict
from mtm import compile_ir, minimize, regs_of, HALT
from cm import run_ir
def lockstep(p, ir_steps, tm_cap=2*10**6):
    mb, st = compile_ir(p); S = mb.S
    trace = []
    run_ir(p, max_steps=ir_steps * 3, trace=lambda pc, ins, R: None)
    # IR reference: record (pc, regs) at each non-jmp instruction start
    R = None
    refs = []
    def tr(pc, ins, Rg): pass
    # re-run manually step by step
    from cm import run_ir as _r
    states = []
    code = p.code
    regs0 = {r: 0 for r in p.all_regs()}
    # simple stepping using run_ir one step at a time is slow; instead capture pre-states via trace of previous
    snaps = []
    def t2(pc, ins, Rg): snaps.append(dict(Rg))
    _r(p, max_steps=ir_steps, trace=t2)
    pcs = []
    def t3(pc, ins, Rg): pcs.append(pc)
    _r(p, max_steps=ir_steps, trace=t3)
    pre = [regs0] + snaps[:-1]
    seq = [(pcs[i], pre[i]) for i in range(len(pcs)) if code[pcs[i]][0] != 'jmp']
    tape, pos, s, k, n = defaultdict(lambda: '_'), 0, st, 0, 0
    cur = None
    while k < len(seq) and n < tm_cap:
        t = S[s][tape[pos]]
        if t is None: break
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; s = t[2]; n += 1
        if isinstance(s, tuple) and s[0] == 'E' and s[1] != cur:
            cur = s[1]
            pc, Rg = seq[k]
            assert s[1] == pc, ('control', k, s, pc)
            got = regs_of(tape)
            for r, v in Rg.items():
                if r in mb.regs:
                    assert got.get(r, 0) == v, ('data', k, pc, r, got.get(r, 0), v)
            k += 1
    return k, n
def same(p, steps):
    mb, st = compile_ir(p); M = minimize(mb, st); S = mb.S; T = M['table']
    ta, tb = defaultdict(lambda: '_'), defaultdict(lambda: '_'); pa = pb = 0; sa, sb = st, 0
    for i in range(steps):
        x, y = S[sa][ta[pa]], T[sb][tb[pb]]
        assert (x is None) == (y is None)
        if x is None: return i
        assert x[:2] == y[:2]
        ta[pa] = x[0]; tb[pb] = y[0]; pa += 1 if x[1] == 'R' else -1; pb += 1 if y[1] == 'R' else -1
        sa, sb = x[2], y[2]
    return steps
if __name__ == '__main__':
    import problems as P, sys
    for name, f in P.REAL.items():
        p = f(); k, n = lockstep(p, 3000); m = same(p, 2 * 10**5)
        print(f'{name}: {k} IR instructions matched ({n:,} TM steps); minimized == unminimized for {m:,} steps'); sys.stdout.flush()
    for p in [P.magic_squares(('e+a+b','e-a-b')), P.union_closed(strict=True)]:
        k, n = lockstep(p, 10**6, tm_cap=10**8); print(f'{p.name}: {k} IR instructions matched, {n:,} TM steps')
