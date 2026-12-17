from landau2 import build
from tmdsl import minimized
isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
def blocks(tape):
    c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
    M = len(c) - len(c.lstrip('1'))
    rest = c[M + 3:]                  # after 'M 0 1 0'
    N = rest.split('00')[0] if '00' in rest else rest
    return M, rest
m = build(); print(m.n_states(), 'states before merging')
rounds, beeps = [], []
def watch(s, t, tape, pos):
    if t == 'PR': beeps.append(len(rounds) + 1)
    if s == 'H26':
        c = ''.join(tape[i] for i in range(min(tape), max(tape) + 1)).strip('0')
        M = len(c) - len(c.lstrip('1')); rest = c[M + 3:]
        X = len(rest[1:].split('0')[0]); rounds.append((M, X))
r = m.run(6 * 10**7, watch=watch)
assert not r['halted']
exp_rounds = [(n, n * n + 1) for n in range(2, len(rounds) + 2)]
assert rounds == exp_rounds, (rounds[:6], exp_rounds[:6])
done = len(rounds)
exp = [n for n in range(1, done + 1) if isp(n * n + 1)]
assert beeps[:len(exp)] == exp, (beeps, exp)
print(f'tape holds (n, n^2+1) correctly for n = 2..{done+1}; beeps exactly at n = {beeps[:len(exp)]} (all n <= {done} with n^2+1 prime)')
mm = minimized(m); print('merged:', mm.n_states(), 'states')
