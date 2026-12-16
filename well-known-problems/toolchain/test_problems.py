"""Behavioural tests of every cryptid, at three levels:
  IR   (macro interpreter, fast)   – mutated instances that must halt at the
                                      exact witness the Python reference finds,
                                      and real instances run for a while;
  CM   (primitive counter machine) – small mutated instances;
  TM   (compiled Turing machine)   – small mutated instances, via sim.c."""
import sys, time
from cm import run_ir, to_cm, run_cm
from toolchain import build, run_tm_c
import problems as P

LOG = []


def log(s):
    print(s); LOG.append(s); sys.stdout.flush()


def ir_halts(p, expect_regs, max_steps=5 * 10**7):
    r = run_ir(p, max_steps=max_steps)
    assert r['halted'], (p.name, 'did not halt', r['steps'])
    for k, v in expect_regs.items():
        assert r['regs'][k] == v, (p.name, k, r['regs'][k], v)
    return r


def ir_runs(p, steps):
    r = run_ir(p, max_steps=steps)
    assert not r['halted'], (p.name, 'halted unexpectedly', r['regs'])
    return r


def tm_halts(p, expect_regs, max_steps=4 * 10**9):
    T = build(p)
    t0 = time.time()
    r = run_tm_c(T, max_steps)
    assert r['halted'], (p.name, 'TM did not halt within', max_steps)
    for k, v in expect_regs.items():
        assert r['regs'].get(k, 0) == v, (p.name, 'TM', k, r['regs'].get(k), v)
    log(f'  TM  {p.name}: halted after {r["steps"]:,} steps ({len(T["table"])} states, {time.time()-t0:.1f}s)')
    return r


def cm_halts(p, expect_regs, max_steps=2 * 10**8):
    r = run_cm(to_cm(p), max_steps=max_steps)
    assert r['halted'], (p.name, 'CM did not halt')
    for k, v in expect_regs.items():
        assert r['regs'].get(k, 0) == v, (p.name, 'CM', k)
    log(f'  CM  {p.name}: halted after {r["steps"]:,} steps')


# 1. aliquot --------------------------------------------------------------
log('aliquot')
for s in [12, 25, 95, 220, 6, 28, 30, 10]:
    ref = P.aliquot_ref(s)
    r = ir_halts(P.aliquot(s), {'t': ref[2], 'h': ref[3]})
    log(f'  IR  start={s}: halts, tortoise={ref[2]} hare={ref[3]}  (matches reference)')
r = ir_runs(P.aliquot(276), 3 * 10**6)
log(f'  IR  start=276: still running after {r["steps"]:,} macro steps (t={r["regs"]["t"]}, h={r["regs"]["h"]})')
cm_halts(P.aliquot(12), {'h': 1})
tm_halts(P.aliquot(12), {'h': 1})

# 2. three cubes ----------------------------------------------------------
log('three cubes')
for k in [3, 6, 29, 9, 2, 7, 35, 10, 16, 64]:
    ref = P.three_cubes_ref(k)
    ir_halts(P.three_cubes(k), dict(zip('Nabc', ref)))
    log(f'  IR  k={k}: halts at (N,a,b,c)={ref}  (matches reference)')
for k in [4, 5, 13, 114]:
    r = ir_runs(P.three_cubes(k), 2 * 10**6)
    log(f'  IR  k={k}: still running at N={r["regs"]["N"]}')
cm_halts(P.three_cubes(6), {'N': 2})

# 3. magic squares --------------------------------------------------------
log('magic square of squares')
for checks in [('e+a', 'e-a'), ('e+a', 'e-a', 'e+b'), ('e+a+b', 'e-a-b'), ('e+a-b', 'e-a+b')]:
    ref = P.magic_ref(checks)
    ir_halts(P.magic_squares(checks), dict(zip(('m', 'a', 'b'), ref)))
    log(f'  IR  squares required at {checks}: halts at (m,a,b)={ref}  (matches reference)')
r = ir_runs(P.magic_squares(), 3 * 10**6)
log(f'  IR  full problem: still running at m={r["regs"]["m"]}')
assert P.magic_ref(maxm=12) is None

# 4. union-closed ---------------------------------------------------------
log('union-closed sets')
for args in [dict(strict=True), dict(num=3, den=4), dict(num=2, den=3), dict(num=3, den=5)]:
    ref = P.union_closed_ref(**args)
    ir_halts(P.union_closed(**args), {'n': ref[0], 'F': ref[1]})
    log(f'  IR  threshold {args}: halts at (n,F)={ref}  (matches reference)')
assert P.union_closed_ref(maxn=3) is None
r = ir_runs(P.union_closed(), 3 * 10**6)
log(f'  IR  real (1/2): no counterexample, n reached {r["regs"]["n"]}, F={r["regs"]["F"]}')
cm_halts(P.union_closed(strict=True), {'n': 1, 'F': 3})
tm_halts(P.union_closed(strict=True), {'n': 1, 'F': 3})

# 5. quasiperfect ---------------------------------------------------------
log('quasiperfect')
for c in [0, 2, 3, 4]:
    if c < 0:
        continue
    ref = P.quasiperfect_ref(c)
    ir_halts(P.quasiperfect(c), {'n': ref})
    log(f'  IR  sigma(n)=2n+{c}: halts at n={ref}  (matches reference)')
r = ir_runs(P.quasiperfect(), 2 * 10**6)
log(f'  IR  sigma(n)=2n+1: still running at n={r["regs"]["n"]}')
tm_halts(P.quasiperfect(0), {'n': 6})

# 6. Erdős–Gyárfás --------------------------------------------------------
log('Erdős–Gyárfás')
ref = P.erdos_gyarfas_ref(kmin=3)
ir_halts(P.erdos_gyarfas(kmin=3), {'n': ref[0], 'm': ref[1]})
log(f'  IR  only cycles of length 8,16,...: halts at (n,mask)={ref} = K4  (matches reference)')
assert P.erdos_gyarfas_ref(kmin=2, nmax=6) is None
r = run_ir(P.erdos_gyarfas(nmax=4), max_steps=10**8)
assert r['halted'] and r['regs']['n'] == 4
log(f'  IR  real conjecture, all graphs n=4: no counterexample (reached STOP), {r["steps"]:,} steps')

# 7. Landau ---------------------------------------------------------------
log('Landau n^2+1 (beeping)')
for lim in [10, 40, 100]:
    r = run_ir(P.landau(lim), max_steps=10**8)
    assert r['halted'] and r['beeps'] == P.landau_ref(lim)
    log(f'  IR  n<=%d: %d beeps (= #primes n^2+1)' % (lim, r['beeps']))
T = build(P.landau(12))
r = run_tm_c(T, 10**10)
assert r['halted'] and r['beeps'] == P.landau_ref(12), r
log(f'  TM  n<=12: halted, beep state visited {r["beeps"]} times (= {P.landau_ref(12)})')

# lockstep co-simulation of every REAL compiled machine
from lockstep import lockstep, same_trajectory
log('lockstep TM vs CM (real machines)')
for name, f in P.REAL.items():
    cm = to_cm(f())
    r = lockstep(cm, 10**4)
    n = same_trajectory(cm, 2*10**5)
    log(f'  {name}: TM matched CM registers after each of {r["cm_steps"]:,} CM steps '
        f'({r["tm_steps"]:,} TM steps); minimized TM identical to unminimized for {n:,} steps')

open('test_log.txt', 'w').write('\n'.join(LOG) + '\n')
print('ALL PROBLEM TESTS PASSED')
