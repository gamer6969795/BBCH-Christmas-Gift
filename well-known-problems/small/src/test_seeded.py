"""Tests for the seeded 5n+1 machines (run from this folder)."""
from collections import defaultdict
from sim import parse as P, run, sname
from seeded import build, ORIG
def accel(x): return x // 2 if x % 2 == 0 else (5 * x + 1) // 2
def reaches1(s, cap=10**4):
    x = s
    for _ in range(cap):
        if x == 1: return True
        x = accel(x)
    return False
# seed 7 reproduces the original machine's configuration after its 20-step start-up
_, t1, p1, _, _ = run(P(ORIG), 20); _, t2, p2, _, _ = run(P(build(7)), 7)
sh = lambda t: ''.join(str(t[i]) for i in range(min(k for k, v in t.items() if v), max(k for k, v in t.items() if v) + 1))
assert sh(t1) == sh(t2)
for s in [2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]:
    assert run(P(build(s)), 10**7)[-1] and reaches1(s), s
print('seeds that reach 1 (2,3,4,6,8,12,16,24,32,48,64) halt')
for s in [5, 13, 17, 21, 25, 37, 41, 45]:
    txt = build(s); m = P(txt); A = sname(s)
    tape, pos, st, vals = defaultdict(int), 0, 'A', []
    for n in range(2 * 10**6):
        t = m[(st, tape[pos])]
        assert t is not None, ('halted', s)
        tape[pos] = t[0]; pos += 1 if t[1] == 'R' else -1; st = t[2]
        if st == A:
            ones = [i for i, v in tape.items() if v]
            if ones and max(ones) - min(ones) + 1 == len(ones) and (not vals or vals[-1] != len(ones)):
                vals.append(len(ones))
    x, traj = s, [s]
    for _ in range(60): x = accel(x); traj.append(x)
    k = 0
    for v in vals:
        if k < len(traj) and v == traj[k]: k += 1
    assert k >= 5, s
    print(f'seed {s}: BB({len(txt.split("_"))}), no halt, tape follows {traj[:k]}')
