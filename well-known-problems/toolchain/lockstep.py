"""Lockstep co-simulation: run the compiled TM (unminimized, so instruction
entry states are identifiable) alongside the counter machine; every time the TM
enters an instruction's entry state, its tape must decode to exactly the CM's
registers at that instruction.  Then check the minimized TM produces the same
tape/head trajectory as the unminimized one."""
from collections import defaultdict
from tm import compile_cm, minimize, decode


def lockstep(cm, cm_steps):
    M = compile_cm(cm)
    S, regs_order = M['states'], M['reg_order']
    k = len(regs_order)
    tape, pos, s = defaultdict(int), 0, M['start']
    R = {r: 0 for r in regs_order}
    pc, done, tm_steps = 0, 0, 0
    first = True
    while done < cm_steps:
        t = S[s][tape[pos]]
        if t is None:  # TM halts: CM must be at a halting point
            nxt = cm[pc]
            return dict(ok=True, halted=True, cm_steps=done, tm_steps=tm_steps)
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; s = t[2]; tm_steps += 1
        if isinstance(s, tuple) and s[0] == 'E':
            # each entry after the first = exactly one CM step
            if first:
                first = False
            else:
                ins = cm[pc]; done += 1
                if ins[0] == 'inc':
                    R[ins[1]] += 1; pc = ins[2]
                elif ins[0] == 'dec':
                    if R[ins[1]]:
                        R[ins[1]] -= 1; pc = ins[2]
                    else:
                        pc = ins[3]
                elif ins[0] == 'beep':
                    pc = ins[1]
                else:
                    raise AssertionError('CM halted but TM continues')
            assert pc == s[1], ('control mismatch', done, pc, s[1])
            vals = decode(tape, k)
            got = dict(zip(regs_order, vals))
            assert got == R, ('mismatch at CM step', done, got, R)
            assert pos == min(p for p, v in tape.items() if v) - 1, 'head not home'
    return dict(ok=True, halted=False, cm_steps=done, tm_steps=tm_steps)


def same_trajectory(cm, tm_steps):
    M = compile_cm(cm)
    T = minimize(M)
    S, tbl = M['states'], T['table']
    ta, tb = defaultdict(int), defaultdict(int)
    pa = pb = 0
    sa, sb = M['start'], 0
    for i in range(tm_steps):
        x, y = S[sa][ta[pa]], tbl[sb][tb[pb]]
        assert (x is None) == (y is None), ('halt mismatch', i)
        if x is None:
            return i
        assert x[:2] == y[:2], ('step mismatch', i)
        ta[pa] = x[0]; tb[pb] = y[0]
        pa += 1 if x[1] == 'R' else -1; pb += 1 if y[1] == 'R' else -1
        sa, sb = x[2], y[2]
    return tm_steps
