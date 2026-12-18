import sys
S="ABCDEFGHIJKLMNOPQRSTUVWXY"
def parse(tm):
    rows=tm.split('_'); m=len(rows[0])//3
    assert all(len(r)==3*m for r in rows), "ragged"
    return [[r[3*i:3*i+3] for i in range(m)] for r in rows]
def pad(tm, n2, m2):
    T=parse(tm); n,m=len(T),len(T[0])
    for r in T:
        for t in r:
            if t!='---': assert int(t[0])<m and (t[2]=='Z' or S.index(t[2])<n)
    T=[r+['---']*(m2-m) for r in T]+[['---']*m2 for _ in range(n2-n)]
    return '_'.join(''.join(r) for r in T)
def run(tm,steps):
    T=parse(tm); tape={}; h=0; q=0
    for i in range(steps):
        t=T[q][tape.get(h,0)]
        if t=='---' or t[2]=='Z': return ('halt',i)
        tape[h]=int(t[0]); h+=1 if t[1]=='R' else -1; q=S.index(t[2])
    return (q,h,tuple(sorted(tape.items())))
src={
 'BB(8)':'0RB0RC_0LC1RZ_0RD1RH_1RE1RC_1RF1RD_1RG0LF_1LH1LF_1RA0LG',
 'BB(20)':'0LR1RT_1LQ1RR_0RN0LI_0RF1LG_0LH0LI_0RJ1RK_1LD0LD_1LL0LL_0LM1LE_1RZ0RN_1LO0RR_1LP1LH_0LQ0LP_1RS0RS_0LQ1RF_1RO1LM_0RD1RC_1RB0RB_1LT1RN_0LL1RA',
 'BB(21)':'1LB1RZ_1RC0RC_1LD1RB_0RE1RF_0RG1LH_0LI0LJ_0RK1RL_1LE0LE_1LA0LM_0LN1LF_0LD0RO_0RO0RB_0LB1RP_0LG0LQ_1RR0RR_0LS1RM_1RT1LN_1LP1RO_1LQ1LU_0LG1RG_1LS0LS',
 'BB(23)':'1RB1LG_0LC1LH_0LE1RD_1RC0RC_0LN1LF_1LR0LG_1LA0LA_0RJ0RI_0RW1RH_1RK0RK_1RL1RJ_1LM1RW_1RQ1LE_0LO0LS_1RZ0LP_0LQ0LL_0LF1LN_1RO1RD_1LT0LT_1RU1LS_0RK1LV_0RG1LU_1RQ0RL',
 'BB(5,8)':'3RC4LA5LA4RB3RE4LA1RE3RB_2RD5LA5LC3LA5RB2RB7RB0RE_4RD5RB5LC2LC4RE4LC6RE7LE_3LA4LA6LD3LA5RD2RD1LE1RZ_0RD0LC4RD1LE6RD4RB0LC7RB',
 'BB(7,8)':'3LF4LF1RZ3LF2RA5RA6LF7LE_6LF7RB0RB6RD4RA7RG6RB3RC_5RB6RC0RE1LC4RA7RE6RD2LE_5RE3RA0LC1LD1RA3RE1LB1LD_5RA5LG7LB3LG2RE5RE6LG3LB_2RE2RD4LF3RD2RC5LF6LF1LD_4LC4RG4LG3RD4RC5LG3LE7RC',
}
jobs=[('BB(9)','BB(8)',9,2),('BB(10)','BB(8)',10,2),('BB(22)','BB(21)',22,2),
 ('BB(20,3)','BB(20)',20,3),('BB(21,3)','BB(21)',21,3),('BB(22,3)','BB(21)',22,3),('BB(23,3)','BB(23)',23,3),
 ('BB(5,9)','BB(5,8)',5,9),('BB(7,9)','BB(7,8)',7,9)]
for name,s,n,m in jobs:
    p=pad(src[s],n,m)
    ok = run(p,200000)==run(src[s],200000)
    print(f"{name} <- {s}  same-200k-steps={ok}\n  {p}")
