import os, json
import problems as P
from toolchain import build
from tm import to_text, to_csv
from cm import to_cm
os.makedirs('machines', exist_ok=True)
DESC = {
 'aliquot_276': ('Catalan–Dickson conjecture for 276', 'Halts iff the aliquot sequence of 276 is bounded (reaches 1 or becomes periodic).', 'BB'),
 'three_cubes_114': ('Sum of three cubes: 114', 'Halts iff 114 = x³ + y³ + z³ for some integers x, y, z.', 'BB'),
 'magic_square_of_squares': ('Magic square of squares (Gardner/LaBar)', 'Halts iff a 3×3 magic square of nine distinct positive perfect squares exists.', 'BB'),
 'union_closed_sets': ('Frankl union-closed sets conjecture', 'Halts iff some finite union-closed family (≠ ∅, {∅}) has no element in at least half its sets.', 'BB'),
 'quasiperfect': ('Quasiperfect numbers', 'Halts iff some n has σ(n) = 2n + 1.', 'BB'),
 'erdos_gyarfas': ('Erdős–Gyárfás conjecture', 'Halts iff some finite graph with minimum degree ≥ 3 has no cycle of power-of-2 length.', 'BB'),
 'landau_n2p1_bbb': ("Landau's 4th problem (n² + 1 primes)", 'Beep state is entered once per n with n² + 1 prime; beeps forever iff infinitely many such primes.', 'BBB'),
}
rows=[]
for name, f in P.REAL.items():
    p=f(); T=build(p); n=len(T['table'])
    with open(f'machines/{name}.txt','w') as fh: fh.write(to_text(T['table'])+'\n')
    with open(f'machines/{name}.csv','w') as fh: fh.write(to_csv(T['table'])+'\n')
    title, beh, dom = DESC[name]
    beep = f" (beep state {__import__('tm').state_name(T['beep'][0])})" if T['beep'] else ''
    rows.append(dict(name=name,title=title,behavior=beh,domain=f'{dom}({n})'+beep,states=n,cm_instructions=len(T['cm']),counters=len(T['reg_order'])))
json.dump(rows, open('machines/summary.json','w'), indent=1, ensure_ascii=False)
for r in rows: print(r['domain'], r['name'], r['cm_instructions'], r['counters'])
