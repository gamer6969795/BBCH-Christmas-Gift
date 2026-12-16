import os, subprocess, tempfile
from cm import Prog, to_cm, run_ir, run_cm, TEMPS
from tm import compile_cm, minimize, decode

HERE = os.path.dirname(os.path.abspath(__file__))


def build(p):
    cm = to_cm(p)
    M = compile_cm(cm)
    T = minimize(M)
    T['cm'] = cm
    T['raw_states'] = len(M['states'])
    return T


def run_tm_c(T, max_steps):
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as f:
        for row in T['table']:
            parts = []
            for t in row:
                parts += ['0', '0', '-1'] if t is None else [str(t[0]), '1' if t[1] == 'R' else '0', str(t[2])]
            f.write(' '.join(parts) + '\n')
        fn = f.name
    args = [os.path.join(HERE, 'sim'), fn, str(max_steps)]
    if T['beep']:
        assert len(T['beep']) == 1
        args.append(str(T['beep'][0]))
    out = subprocess.run(args, capture_output=True, text=True).stdout.split('\n')
    os.unlink(fn)
    h, steps, beeps = out[0].split()
    tape = {i: int(c) for i, c in enumerate(out[1])}
    regs = dict(zip(T['reg_order'], decode(tape, len(T['reg_order'])) or []))
    return dict(halted=h == '1', steps=int(steps), beeps=int(beeps), regs=regs)
