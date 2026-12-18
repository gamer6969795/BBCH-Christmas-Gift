S="ABCDEFGHIJKLMNOPQRSTUVWXY"
def parse(tm): return [[r[3*i:3*i+3] for i in range(len(r)//3)] for r in tm.split('_')]
def fmt(T): return '_'.join(''.join(r) for r in T)
def bump(tm, extra):
    """Redirect the unique halt (x?Z) to new state I. extra=1: I sweeps right over nonzeros,
    writes 1 on first blank, halts. extra=2: then J sweeps left over nonzeros, writes 1 on first blank, halts."""
    T=parse(tm); n,m=len(T),len(T[0])
    halts=[(q,s) for q in range(n) for s in range(m) if T[q][s][2]=='Z']
    assert len(halts)==1; q,s=halts[0]
    I,J=S[n],S[n+1]
    T[q][s]=T[q][s][:2]+I
    if extra==1: T.append(['1RZ']+[f'{k}R{I}' for k in range(1,m)])
    else:
        T.append([f'1L{J}']+[f'{k}R{I}' for k in range(1,m)])
        T.append(['1RZ']+[f'{k}L{J}' for k in range(1,m)])
    return fmt(T)
def run(tm,cap=10**7):
    T=parse(tm); tape={}; h=q=0
    for i in range(cap):
        t=T[q][tape.get(h,0)]
        if t[2]=='Z':
            tape[h]=int(t[0]); return i+1, sum(1 for v in tape.values() if v)
        tape[h]=int(t[0]); h+=1 if t[1]=='R' else -1; q=S.index(t[2])
    return None
tests={'BB4':'1RB1LB_1LA0LC_1RZ1LD_1RD0RA','BB5':'1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA',
       'BB(2,4)':'1RB2LA1RA1RA_1LB1LA3RB1RZ','BB(2,3)':'1RB2LB1RZ_2LA2RB1LB'}
for k,tm in tests.items():
    a=run(tm); b=run(bump(tm,1)); c=run(bump(tm,2))
    print(k,'orig',a,'+1state',b,'+2states',c)
src={'BB(8)':'0RB0RC_0LC1RZ_0RD1RH_1RE1RC_1RF1RD_1RG0LF_1LH1LF_1RA0LG',
 'BB(21)':'1LB1RZ_1RC0RC_1LD1RB_0RE1RF_0RG1LH_0LI0LJ_0RK1RL_1LE0LE_1LA0LM_0LN1LF_0LD0RO_0RO0RB_0LB1RP_0LG0LQ_1RR0RR_0LS1RM_1RT1LN_1LP1RO_1LQ1LU_0LG1RG_1LS0LS'}
print('BB(9) :',bump(src['BB(8)'],1)); print('BB(10):',bump(src['BB(8)'],2)); print('BB(22):',bump(src['BB(21)'],1))
