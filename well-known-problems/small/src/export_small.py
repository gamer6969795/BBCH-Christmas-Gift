import os
from string import ascii_uppercase as U
import sigma_tm, landau_tm, abundancy_tm
name = lambda i: U[i] if i < 26 else U[i // 26 - 1] + U[i % 26]
out = '/home/claude/bbch-christmas-gift/well-known-problems/small'
os.makedirs(out, exist_ok=True)
rows = []
for fn, m, title, beh, beep in [
    ('quasiperfect', sigma_tm.build(), 'Quasiperfect numbers', 'Halts iff some n has σ(n) = 2n + 1', None),
    ('landau_n2p1', landau_tm.build(), "Landau's 4th problem", 'Beep state entered once per prime n²+1; beeps forever iff infinitely many', 'PR'),
    ('fibonacci_primes', landau_tm.build(fib=True), 'Fibonacci primes', 'Beep state entered once per prime Fibonacci number; beeps forever iff infinitely many', 'PR'),
    ('factorial_primes', landau_tm.build(fact=True), 'Factorial primes n!+1', 'Beep state entered once per prime n!+1; beeps forever iff infinitely many', 'PR'),
    ('solitary_10', abundancy_tm.build(5, 4, 11), 'Is 10 solitary?', 'Halts iff some n != 10 has sigma(n)/n = 9/5', None),
    ('solitary_14', abundancy_tm.build(7, 5, 15), 'Is 14 solitary?', 'Halts iff some n != 14 has sigma(n)/n = 12/7', None),
    ('solitary_15', abundancy_tm.build(5, 3, 16), 'Is 15 solitary?', 'Halts iff some n != 15 has sigma(n)/n = 8/5', None),
    ('solitary_20', abundancy_tm.build(10, 11, 21), 'Is 20 solitary?', 'Halts iff some n != 20 has sigma(n)/n = 21/10', None),
]:
    open(f'{out}/{fn}.txt', 'w').write((m.text() if len(m.sym) <= 10 else '') + '\n')
    lines = ['state,read,write,move,next']
    for st in m.order:
        for x in m.sym:
            if x in m.T[st]:
                t = m.T[st][x]
                lines.append(f"{name(m.order.index(st))},{m.idx[x]}," + ('-,-,HALT' if t is None else f"{m.idx[t[0]]},{t[1]},{name(m.order.index(t[2]))}"))
    open(f'{out}/{fn}.csv', 'w').write('\n'.join(lines) + '\n')
    dom = f"{'BBB' if beep else 'BB'}({m.n_states()},{len(m.sym)})"
    if beep: dom += f', beep state {name(m.order.index(beep))}'
    rows.append((title, beh, dom, fn)); print(dom, fn)
import json; json.dump(rows, open(f'{out}/summary.json', 'w'), ensure_ascii=False, indent=1)
