import os
from string import ascii_uppercase as U
import sigma_tm, landau_tm
name = lambda i: U[i] if i < 26 else U[i // 26 - 1] + U[i % 26]
out = '/home/claude/bbch-christmas-gift/well-known-problems/small'
os.makedirs(out, exist_ok=True)
rows = []
for fn, m, title, beh, beep in [
    ('quasiperfect', sigma_tm.build(), 'Quasiperfect numbers', 'Halts iff some n has σ(n) = 2n + 1', None),
    ('landau_n2p1', landau_tm.build(), "Landau's 4th problem", 'Beep state entered once per prime n²+1; beeps forever iff infinitely many', 'PR'),
    ('fibonacci_primes', landau_tm.build(fib=True), 'Fibonacci primes', 'Beep state entered once per prime Fibonacci number; beeps forever iff infinitely many', 'PR'),
]:
    open(f'{out}/{fn}.txt', 'w').write(m.text() + '\n')
    dom = f"{'BBB' if beep else 'BB'}({m.n_states()},{len(m.sym)})"
    if beep: dom += f', beep state {name(m.order.index(beep))}'
    rows.append((title, beh, dom, fn)); print(dom, fn)
import json; json.dump(rows, open(f'{out}/summary.json', 'w'), ensure_ascii=False, indent=1)
