import sys; sys.set_int_max_str_digits(0)
# Uncapped final amplification for hzyhhzy multicolor-e0 forest tables.
# W_p(h) = 2p - 30 + ceil(30 (5/4)^floor((h-2p)/6))   (growth.zh-CN.md 2.1, needs z>=8)
# Tri:  W = 3p + 63((7/6)^k - 1), k = floor((h-3p)/9)   (forest.zh-CN.md sec. Tri; authors cap k at 420)
# Simulation (growth 2.2): need h >= max(2048, 32(t+2)(m+4)); authors use t = 10^24 (and t-1).
import math
def ceil_div(a,b): return -(-a//b)
def W(p,h):
    z=h-2*p; assert z>=8; k=z//6
    return 2*p-30+ceil_div(30*5**k,4**k), k
def Wtri(p,h):
    k=(h-3*p)//9; assert k>=1
    return 3*p+(63*7**k)//6**k-63, k      # floor: valid lower bound
def run(name,h,ps,chain,cap,claimed,tri=False,shift=0):
    ks=[]; h-=shift
    for i,p in enumerate(ps):
        last=i==len(ps)-1
        if tri: 
            hn,k=Wtri(p,h)
        else:
            hn,k=W(p,h)
        if not last: k=min(k,cap) if tri else k
        ks.append(k); h=hn
    m=chain
    t=h//(32*(m+4))-3            # t and t-1 both satisfy the lemma
    N=len(str(t))-1
    print(f"{name:10s} k={ks[:-1]}+[{ks[-1]}] (authors: {claimed}, last capped)  final width ~10^{len(str(h))-1}  t>=10^{N}")
    return N
R={}
R['Forest6x5']=run('Forest6x5',158,range(73,67,-1),29,0,'2,3,5,10,42,512')
R['Forest5x6']=run('Forest5x6',127,range(57,51,-1),10,0,'2,3,5,10,42,512')
R['Forest4x7']=run('Forest4x7',126,range(57,51,-1),7,0,'2,3,5,10,42,512')
R['Forest4x8']=run('Forest4x8',132,range(60,54,-1),15,0,'2,3,5,10,42,512')
R['Forest4x9']=run('Forest4x9',141,range(64,58,-1),22,0,'2,3,5,10,42,512')
R['Forest3x10']=run('Forest3x10',84,[35,26,25,20,19],5,0,'2,5,10,43,512')
R['Forest7x4']=run('Forest7x4',132,range(60,54,-1),13,0,'2,3,5,10,42,512')
R['Forest8x4']=run('Forest8x4',136,range(62,56,-1),17,0,'2,3,5,10,42,512')
R['Long8x4']=run('Long8x4',170,range(79,73,-1),37,0,'2,3,5,10,42,512',shift=2)
R['Long3x10']=run('Long3x10',116,range(48,43,-1),25,0,'3,5,10,42,512')
R['Carry7x4']=run('Carry7x4',143,range(65,59,-1),22,0,'2,3,5,10,42,512')
R['Carry8x4']=run('Carry8x4',180,range(84,78,-1),61,0,'2,3,5,10,42,512')
R['Tri12x3']=run('Tri12x3',197,[18,17,16],12+3,420,'15,64,420',tri=True)
R['Tri13x3']=run('Tri13x3',198,[18,17,16],13+3,420,'16,75,420',tri=True)
