import json,sys
man=json.load(open(sys.argv[1]))
def stampP(u,v): return v**u+u+1
def stampD(j,v):
    n=v**j+j+3; return v**n+n+1
def cond(h,x):
    t=(x+1).bit_length(); return h-2-t>=x+2 and 2+(1<<t)>=x+4
def maxx(h):
    x=h
    while not cond(h,x): x-=1
    return x
def sh(n):
    s=str(n); return s if len(s)<22 else f"{s[:8]}…×10^{len(s)-8} ({len(s)} digits)"
for c in man['variants']:
    if not c.get('diagonal_trade'): continue
    kind,u,v=c['printer']; s=c['S']; trim=c.get('boot_trim',0)
    S=stampP(u,v) if kind=='power' else stampD(u,v)
    Hc=S-(2+trim) if c.get('parity') else S-4
    assert S==s and Hc==c['H'], c['file']
    old,new=c['x'],maxx(c['H'])
    assert cond(c['H'],old) and cond(c['H'],new) and not cond(c['H'],new+1)
    print(f"{c['file']:22s} H={sh(c['H'])}\n   claimed x={sh(old)}\n   max x   ={sh(new)}  (gain {sh(new-old)})")
