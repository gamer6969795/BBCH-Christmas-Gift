"""Checks each macro expansion against its IR semantics, and the CM->TM compiler
against the CM interpreter, on many small inputs."""
import random, itertools
from cm import Prog, to_cm, run_ir, run_cm, TEMPS
from toolchain import build, run_tm_c

random.seed(1)


def check(p, init, tm=False):
    a = run_ir(p, regs=init, max_steps=10**6)
    cm = to_cm(p)
    b = run_cm(cm, regs_init=init, max_steps=10**7)
    assert a['halted'] and b['halted'], (p.name, init)
    for r in p.all_regs():
        assert a['regs'][r] == b['regs'].get(r, 0), (p.name, init, r, a['regs'][r], b['regs'].get(r, 0))
    for t in TEMPS:
        assert b['regs'].get(t, 0) == 0, (p.name, 'temp dirty', t)
    return a


n_checks = 0
# single-macro programs on random inputs (CM level)
for op in ['copy', 'add', 'sub', 'mul', 'divmod', 'cmp', 'jz', 'jnz', 'set', 'addc', 'subc', 'clr']:
    for trial in range(120):
        p = Prog(op)
        p.reg('a', 'b', 'c', 'd', 'out')
        init = {r: random.randint(0, 9) for r in 'abcd'}
        if op in ('copy', 'add', 'sub'):
            getattr(p, op)('c', 'a')
        elif op == 'mul':
            p.mul('c', 'a', random.choice(['a', 'b']))
        elif op == 'divmod':
            p.divmod('c', 'd', 'a', random.choice(['a', 'b']))
        elif op == 'cmp':
            p.cmp('a', 'b', 'LT', 'EQ', None)
            p.set('out', 3); p.halt()
            p.label('LT'); p.set('out', 1); p.halt()
            p.label('EQ'); p.set('out', 2); p.halt()
        elif op in ('jz', 'jnz'):
            getattr(p, op)('a', 'Y'); p.set('out', 1); p.halt()
            p.label('Y'); p.set('out', 2); p.halt()
        elif op in ('set', 'addc', 'subc'):
            getattr(p, op)('a', random.randint(0, 5))
        elif op == 'clr':
            p.clr('a')
        p.halt()
        check(p, init); n_checks += 1

# subroutine call/ret
p = Prog('call')
p.reg('x', 'y')
p.call('dbl', 'RA'); p.call('dbl', 'RA'); p.call('dbl', 'RA'); p.halt()
p.label('dbl'); p.copy('y', 'x'); p.add('x', 'y'); p.ret('RA')
r = check(p, {'x': 3}); assert r['regs']['x'] == 24
n_checks += 1

# CM -> TM: random programs on small register files, compared against CM
def rand_prog(seed):
    rnd = random.Random(seed)
    p = Prog('rand')
    regs = ['a', 'b', 'c', 'd']
    p.reg(*regs)
    for i in range(rnd.randint(3, 10)):
        op = rnd.choice(['inc', 'dec', 'copy', 'add', 'sub', 'mul', 'divmod', 'addc', 'cmp'])
        x, y, z = rnd.sample(regs, 3)
        if op == 'inc': p.inc(x)
        elif op == 'dec': p.dec(x, f'K{i}'); p.inc(y); p.label(f'K{i}')
        elif op in ('copy', 'add', 'sub'): getattr(p, op)(x, y)
        elif op == 'mul': p.mul(x, y, z)
        elif op == 'divmod':
            w = [r for r in regs if r not in (x, y, z)][0]
            p.divmod(x, w, y, z)
        elif op == 'addc': p.addc(x, rnd.randint(1, 3))
        elif op == 'cmp':
            p.cmp(x, y, f'K{i}', None, f'K{i}'); p.inc(z); p.label(f'K{i}')
    p.halt()
    return p


tm_checks = 0
for seed in range(150):
    p = rand_prog(seed)
    init = {r: random.Random(seed).randint(0, 4) for r in 'abcd'}
    ref = run_ir(p, regs=init)
    # prepend initialisation so the TM (blank tape) starts from `init`
    q = Prog('wrapped'); q.reg('a', 'b', 'c', 'd')
    for r in 'abcd':
        q.addc(r, init[r])
    off = len(q.code)
    for ins in p.code:
        q.code.append(ins)
    for k, v in p.labels.items():
        q.labels[k] = v + off
    T = build(q)
    out = run_tm_c(T, 10**8)
    assert out['halted'], seed
    for r in 'abcd':
        assert out['regs'].get(r, 0) == ref['regs'][r], (seed, r, out['regs'], ref['regs'])
    for t in TEMPS:
        if t in out['regs']:
            assert out['regs'][t] == 0
    tm_checks += 1

# beep counting on the TM
p = Prog('beeps'); p.reg('n')
p.addc('n', 5); p.label('L'); p.dec('n', 'E'); p.beep(); p.jmp('L'); p.label('E'); p.halt()
T = build(p); out = run_tm_c(T, 10**6)
assert out['halted'] and out['beeps'] == 5, out
print(f'OK: {n_checks} macro-level CM checks, {tm_checks} random CM->TM checks, beep check passed')
