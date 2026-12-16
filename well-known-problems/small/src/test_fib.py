from landau_tm import build
m = build(fib=True); print(m.n_states(), 'states,', len(m.sym), 'symbols')
isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
F = [0, 1]
while len(F) < 40: F.append(F[-1] + F[-2])
beeps, Xs = [], []
def watch(s, t, tape, pos):
    if t == 'PR': beeps.append(sum(v in 'aAcC' for v in tape.values()))
    if s == 'W' and t == 'C1F' and sum(v in 'bB' for v in tape.values()) == 2:
        Xs.append((sum(v in 'aAcC' for v in tape.values()), sum(v in 'cC' for v in tape.values())))
r = m.run(5 * 10**7, watch=watch)
assert not r['halted']
assert Xs == [(F[k], F[k-1]) for k in range(3, 3 + len(Xs))], Xs
exp = [F[k] for k in range(3, 2 + len(Xs)) if isp(F[k])]
assert beeps[:len(exp)] == exp, (beeps, exp)
print('tested F_k for k=3..%d; beeps at' % (1 + len(Xs)), beeps)
print(m.text())
