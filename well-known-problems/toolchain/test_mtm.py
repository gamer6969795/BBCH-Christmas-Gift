import sys, time
import problems as P
from cm import run_ir
from mtm import compile_ir, minimize, run, regs_of
t0=time.time()
def check(p, expect, steps=3*10**8):
    mb, st = compile_ir(p); M = minimize(mb, st)
    r = run(M['table'], steps, M['beep'])
    ref = run_ir(p, max_steps=10**8)
    assert r['halted'] and ref['halted'], (p.name, r['halted'], ref['halted'])
    got = regs_of(r['tape'])
    for k in expect:
        assert got.get(k, 0) == ref['regs'][k] == expect[k], (p.name, k, got.get(k), ref['regs'][k], expect[k])
    return M, r
cases = [
 (P.aliquot(12), {'h':1}), (P.aliquot(6), {'t':6,'h':6}), (P.aliquot(25), {'t':6,'h':6}),
 (P.three_cubes(3), {'N':1}), (P.three_cubes(6), {'N':2,'a':2,'b':1,'c':1}), (P.three_cubes(9), {'N':2,'a':0,'b':1,'c':2}),
 (P.magic_squares(('e+a+b','e-a-b')), {'m':5,'a':13,'b':11}),
 (P.union_closed(strict=True), {'n':1,'F':3}),
 (P.quasiperfect(0), {'n':6}), (P.quasiperfect(4), {'n':12}),
 (P.erdos_gyarfas(kmin=3), {'n':4,'m':63}),
]
for p, e in cases:
    M, r = check(p, e)
    print(f'{p.name:28s} halts correctly: {e}  ({len(M["table"])} states, {len(M["syms"])} symbols, {r["steps"]:,} steps, {time.time()-t0:.0f}s)'); sys.stdout.flush()
# landau bounded
p = P.landau(12); mb, st = compile_ir(p); M = minimize(mb, st); r = run(M['table'], 10**9, M['beep'])
assert r['halted'] and r['beeps'] == P.landau_ref(12); print('landau_upto12 beeps', r['beeps'])
