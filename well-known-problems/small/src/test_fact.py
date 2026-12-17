from landau_tm import build
from math import factorial
isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
m = build(fact=True); print(m.n_states(), 'states,', len(m.sym), 'symbols')
beeps, Xs = [], []
def watch(s, t, tape, pos):
    if t == 'PR': beeps.append(sum(v in 'aAcC' for v in tape.values()))
    if s == 'W' and t == 'C1F' and sum(v in 'bB' for v in tape.values()) == 2:
        Xs.append((sum(v in 'aAcC' for v in tape.values()), sum(v in 'cC' for v in tape.values())))
r = m.run(4 * 10**7, watch=watch)
assert not r['halted']
assert Xs == [(factorial(n) + 1, n) for n in range(1, len(Xs) + 1)], Xs
exp = [factorial(n) + 1 for n in range(1, len(Xs)) if isp(factorial(n) + 1)]
assert beeps[:len(exp)] == exp, (beeps, exp)
print('rounds (X, n):', Xs, ' beeps at', beeps)
