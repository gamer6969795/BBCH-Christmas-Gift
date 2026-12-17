import os, json
import problems as P
from mtm import compile_ir, minimize
from tm import state_name
out = '/home/claude/bbch-christmas-gift/well-known-problems/multisymbol'
os.makedirs(out, exist_ok=True)
rows = []
for name, f in P.REAL.items():
    mb, st = compile_ir(f()); M = minimize(mb, st)
    syms = M['syms']; sid = {x: i for i, x in enumerate(syms)}
    lines = ['state,read,write,move,next']
    for i, row in enumerate(M['table']):
        for x in syms:
            if x not in row: continue
            t = row[x]
            lines.append(f'{state_name(i)},{sid[x]},' + ('-,-,HALT' if t is None else f'{sid[t[0]]},{t[1]},{state_name(t[2])}'))
    open(f'{out}/{name}.csv', 'w').write('\n'.join(lines) + '\n')
    legend = {i: x for i, x in enumerate(syms)}
    dom = f"{'BBB' if M['beep'] is not None else 'BB'}({len(M['table'])},{len(syms)})"
    if M['beep'] is not None: dom += f", beep state {state_name(M['beep'])}"
    rows.append(dict(name=name, domain=dom, symbols=legend))
    print(dom, name)
json.dump(rows, open(f'{out}/summary.json', 'w'), indent=1)
