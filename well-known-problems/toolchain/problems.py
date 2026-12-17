"""Cryptid programs.  Each builder returns an IR Prog.  Default arguments give
the real cryptid; other arguments give mutated instances used only for testing.
Each has a pure-Python reference with the same search order."""
from cm import Prog


# ------------------------------------------------------------------ shared
def sub_sigma(p, X='x', OUT='sg', RA='RAs'):
    """OUT = sigma(X) (sum of divisors), X >= 1. Clobbers d,q,r."""
    p.reg(X, OUT, 'd', 'q', 'r')
    p.label('SIGMA')
    p.clr(OUT); p.set('d', 1)
    p.label('SG_L')
    p.cmp('d', X, None, None, 'SG_D')
    p.divmod('q', 'r', X, 'd')
    p.jnz('r', 'SG_S')
    p.add(OUT, 'd')
    p.label('SG_S')
    p.inc('d'); p.jmp('SG_L')
    p.label('SG_D')
    p.clr('d'); p.clr('q'); p.clr('r')
    p.ret(RA)


def sub_issquare(p):
    """SQF = 1 if SQX is a perfect square else 0. Clobbers sqr, sqp."""
    p.reg('SQX', 'SQF', 'sqr', 'sqp')
    p.label('ISSQ')
    p.clr('sqr')
    p.label('SQ_L')
    p.mul('sqp', 'sqr', 'sqr')
    p.cmp('sqp', 'SQX', 'SQ_I', 'SQ_Y', None)
    p.clr('SQF'); p.jmp('SQ_E')
    p.label('SQ_I'); p.inc('sqr'); p.jmp('SQ_L')
    p.label('SQ_Y'); p.set('SQF', 1)
    p.label('SQ_E'); p.clr('sqr'); p.clr('sqp')
    p.ret('RAq')


def sub_getbit(p):
    """GB = floor(GX / 2^GI) mod 2. Clobbers gp, gj, gq, gr; needs TWO == 2."""
    p.reg('GX', 'GI', 'GB', 'gp', 'gj', 'gq', 'gr', 'TWO')
    p.label('GETBIT')
    p.set('gp', 1); p.copy('gj', 'GI')
    p.label('GB_L')
    p.dec('gj', 'GB_D')
    p.copy('gq', 'gp'); p.add('gp', 'gq'); p.jmp('GB_L')
    p.label('GB_D')
    p.divmod('gq', 'gr', 'GX', 'gp')
    p.divmod('gp', 'GB', 'gq', 'TWO')
    p.clr('gp'); p.clr('gq'); p.clr('gr')
    p.ret('RAg')


def getbit(p, x, i, out=None):
    p.copy('GX', x); p.copy('GI', i)
    p.call('GETBIT', 'RAg')
    if out:
        p.copy(out, 'GB')


def setbig(p, r, c):
    """r = c, built as f1*f2 (+rest) so the constant costs few states."""
    p.reg('k1', 'k2')
    f = int(c ** 0.5)
    while f > 1 and c % f: f -= 1
    if f <= 2:
        p.set(r, c); return
    p.set('k1', f); p.set('k2', c // f); p.mul(r, 'k1', 'k2'); p.clr('k1'); p.clr('k2')


# ------------------------------------------------------------------ 1. aliquot 276
def aliquot(start=276):
    """Halts iff the aliquot sequence of `start` is bounded (reaches 1 or
    becomes periodic).  Floyd cycle detection; hare is checked for 1."""
    p = Prog(f'aliquot_{start}')
    p.reg('t', 'h', 'x', 'one', 'k1', 'k2')
    setbig(p, 't', start); p.copy('h', 't'); p.set('one', 1)
    p.label('MAIN')
    p.copy('x', 't'); p.call('ALIQ', 'RAa'); p.copy('t', 'x')
    p.copy('x', 'h'); p.call('ALIQ', 'RAa'); p.copy('h', 'x')
    p.cmp('h', 'one', None, 'HALT', None)
    p.call('ALIQ', 'RAa'); p.copy('h', 'x')
    p.cmp('h', 'one', None, 'HALT', None)
    p.cmp('t', 'h', None, 'HALT', None)
    p.jmp('MAIN')
    p.label('HALT'); p.halt()
    # ALIQ: x <- sigma(x) - x
    p.label('ALIQ')
    p.call('SIGMA', 'RAs')
    p.sub('sg', 'x'); p.copy('x', 'sg'); p.clr('sg')
    p.ret('RAa')
    sub_sigma(p)
    return p


def aliquot_ref(start, max_iter=10**6):
    s = lambda n: sum(d for d in range(1, n) if n % d == 0)
    t = h = start
    for it in range(max_iter):
        t = s(t)
        h = s(h)
        if h == 1: return ('halt', it, t, h)
        h = s(h)
        if h == 1: return ('halt', it, t, h)
        if t == h: return ('halt', it, t, h)
    return ('run',)


# ------------------------------------------------------------------ 2. three cubes
def three_cubes(k=114):
    """Halts iff k = x^3 + y^3 + z^3 for some integers x, y, z.
    With a,b,c >= 0 and all orderings searched, the sign patterns are
    a^3+b^3+c^3 = k,  a^3+b^3 = k+c^3,  a^3 = k+b^3+c^3."""
    p = Prog(f'three_cubes_{k}')
    p.reg('N', 'a', 'b', 'c', 'A', 'B', 'C', 'S1', 'S2', 'K', 'w')
    setbig(p, 'K', k)
    p.label('OUT'); p.clr('a')
    p.label('LA'); p.mul('w', 'a', 'a'); p.mul('A', 'w', 'a'); p.clr('b')
    p.label('LB'); p.mul('w', 'b', 'b'); p.mul('B', 'w', 'b'); p.clr('c')
    p.label('LC'); p.mul('w', 'c', 'c'); p.mul('C', 'w', 'c')
    p.copy('S1', 'A'); p.add('S1', 'B'); p.add('S1', 'C')
    p.cmp('S1', 'K', None, 'HALT', None)
    p.copy('S1', 'A'); p.add('S1', 'B'); p.copy('S2', 'K'); p.add('S2', 'C')
    p.cmp('S1', 'S2', None, 'HALT', None)
    p.copy('S2', 'K'); p.add('S2', 'B'); p.add('S2', 'C')
    p.cmp('A', 'S2', None, 'HALT', None)
    p.inc('c'); p.cmp('c', 'N', 'LC', 'LC', None)
    p.inc('b'); p.cmp('b', 'N', 'LB', 'LB', None)
    p.inc('a'); p.cmp('a', 'N', 'LA', 'LA', None)
    p.inc('N'); p.jmp('OUT')
    p.label('HALT'); p.halt()
    return p


def three_cubes_ref(k, maxN=60):
    for N in range(maxN):
        for a in range(N + 1):
            for b in range(N + 1):
                for c in range(N + 1):
                    A, B, C = a**3, b**3, c**3
                    if A + B + C == k or A + B == k + C or A == k + B + C:
                        return (N, a, b, c)
    return None


# ------------------------------------------------------------------ 3. magic square of squares
MAGIC_ALL = ('e+a', 'e-a', 'e+b', 'e-b', 'e+a+b', 'e-a-b', 'e+a-b', 'e-a+b')


def magic_squares(checks=MAGIC_ALL):
    """Halts iff a 3x3 magic square of nine distinct positive squares exists.
    Every 3x3 magic square is  e+a  e-a-b  e+b / e-a+b  e  e+a-b / e-b  e+a+b  e-a
    (magic sum 3e).  The multiset of entries depends only on {|a|,|b|}, so it
    suffices to take a > b > 0; distinctness <=> a != 2b; positivity <=> a+b < e.
    Center e = m^2."""
    p = Prog('magic_squares' + ('' if checks == MAGIC_ALL else '_mut'))
    p.reg('m', 'e', 'a', 'b', 'w')
    p.set('m', 1)
    p.label('M'); p.mul('e', 'm', 'm'); p.set('a', 2)
    p.label('LA'); p.cmp('a', 'e', None, 'NEXTM', 'NEXTM'); p.set('b', 1)
    p.label('LB'); p.cmp('b', 'a', None, 'NEXTA', 'NEXTA')
    p.copy('w', 'a'); p.add('w', 'b'); p.cmp('w', 'e', None, 'NEXTA', 'NEXTA')
    p.copy('w', 'b'); p.add('w', 'b'); p.cmp('w', 'a', None, 'NEXTB', None)
    for v in checks:
        p.copy('SQX', 'e')
        sign = '+'
        for tok in v[1:]:
            if tok in '+-':
                sign = tok
            else:
                (p.add if sign == '+' else p.sub)('SQX', tok)
        p.call('ISSQ', 'RAq')
        p.jz('SQF', 'NEXTB')
    p.halt()
    p.label('NEXTB'); p.inc('b'); p.jmp('LB')
    p.label('NEXTA'); p.inc('a'); p.jmp('LA')
    p.label('NEXTM'); p.inc('m'); p.jmp('M')
    sub_issquare(p)
    return p


def magic_ref(checks=MAGIC_ALL, maxm=40):
    import math
    sq = lambda x: x >= 0 and math.isqrt(x) ** 2 == x
    for m in range(1, maxm):
        e = m * m
        for a in range(2, e):
            for b in range(1, a):
                if a + b >= e: break
                if 2 * b == a: continue
                if all(sq(eval(v, {'e': e, 'a': a, 'b': b})) for v in checks):
                    return (m, a, b)
    return None


# ------------------------------------------------------------------ 4. union-closed sets
def union_closed(num=1, den=2, strict=False):
    """Halts iff some union-closed family F != {}, {emptyset} on ground set
    {0..n-1} has no element lying in at least half (num/den) of its sets.
    Families are bitmasks F over the 2^n subsets."""
    p = Prog('union_closed' + ('' if (num, den, strict) == (1, 2, False) else '_mut'))
    p.reg('n', 'U', 'FMAX', 'F', 'A', 'B', 'C', 'e', 'cnt', 'size', 'bt', 'x', 'y',
          'pw', 'i', 'w', 'w2', 'NUM', 'DEN')
    p.set('TWO', 2); p.set('NUM', num); p.set('DEN', den); p.set('n', 1)
    p.label('NL')
    # U = 2^n ; FMAX = 2^U
    p.set('U', 1); p.copy('i', 'n')
    p.label('U_L'); p.dec('i', 'U_D'); p.copy('w', 'U'); p.add('U', 'w'); p.jmp('U_L')
    p.label('U_D'); p.set('FMAX', 1); p.copy('i', 'U')
    p.label('F_L'); p.dec('i', 'F_D'); p.copy('w', 'FMAX'); p.add('FMAX', 'w'); p.jmp('F_L')
    p.label('F_D'); p.set('F', 2)
    p.label('FL'); p.cmp('F', 'FMAX', None, 'NEXTN', 'NEXTN')
    # ---- closedness
    p.clr('A')
    p.label('AL'); p.cmp('A', 'U', None, 'CLOSED', 'CLOSED')
    getbit(p, 'F', 'A'); p.jz('GB', 'NEXTA')
    p.clr('B')
    p.label('BL'); p.cmp('B', 'U', None, 'NEXTA', 'NEXTA')
    getbit(p, 'F', 'B'); p.jz('GB', 'NEXTB')
    # C = A | B over n bits
    p.clr('C'); p.set('pw', 1); p.clr('i')
    p.label('OR_L'); p.cmp('i', 'n', None, 'OR_D', 'OR_D')
    getbit(p, 'A', 'i', 'x'); getbit(p, 'B', 'i', 'y')
    p.add('x', 'y'); p.jz('x', 'OR_N'); p.add('C', 'pw')
    p.label('OR_N'); p.copy('w', 'pw'); p.add('pw', 'w'); p.inc('i'); p.jmp('OR_L')
    p.label('OR_D')
    getbit(p, 'F', 'C'); p.jz('GB', 'NEXTF')
    p.label('NEXTB'); p.inc('B'); p.jmp('BL')
    p.label('NEXTA'); p.inc('A'); p.jmp('AL')
    # ---- closed: size = |F|
    p.label('CLOSED')
    p.clr('size'); p.clr('A')
    p.label('SZ_L'); p.cmp('A', 'U', None, 'SZ_D', 'SZ_D')
    getbit(p, 'F', 'A'); p.add('size', 'GB'); p.inc('A'); p.jmp('SZ_L')
    p.label('SZ_D'); p.clr('e')
    p.label('EL'); p.cmp('e', 'n', None, 'HALT', 'HALT')
    p.clr('cnt'); p.clr('A')
    p.label('CT_L'); p.cmp('A', 'U', None, 'CT_D', 'CT_D')
    getbit(p, 'F', 'A'); p.jz('GB', 'CT_N')
    getbit(p, 'A', 'e'); p.add('cnt', 'GB')
    p.label('CT_N'); p.inc('A'); p.jmp('CT_L')
    p.label('CT_D')
    p.mul('w', 'cnt', 'DEN'); p.mul('w2', 'size', 'NUM')
    if strict:
        p.cmp('w', 'w2', None, None, 'NEXTF')
    else:
        p.cmp('w', 'w2', None, 'NEXTF', 'NEXTF')
    p.inc('e'); p.jmp('EL')
    p.label('NEXTF'); p.inc('F'); p.jmp('FL')
    p.label('NEXTN'); p.inc('n'); p.jmp('NL')
    p.label('HALT'); p.halt()
    sub_getbit(p)
    return p


def union_closed_ref(num=1, den=2, strict=False, maxn=3):
    for n in range(1, maxn + 1):
        U = 1 << n
        for F in range(2, 1 << U):
            sets = [A for A in range(U) if F >> A & 1]
            if any(not (F >> (A | B) & 1) for A in sets for B in sets):
                continue
            ok = False
            for e in range(n):
                cnt = sum(1 for A in sets if A >> e & 1)
                if (cnt * den > num * len(sets)) if strict else (cnt * den >= num * len(sets)):
                    ok = True; break
            if not ok:
                return (n, F)
    return None


# ------------------------------------------------------------------ 5. quasiperfect
def quasiperfect(c=1):
    """Halts iff some n >= 1 has sigma(n) = 2n + c  (c = 1: quasiperfect number)."""
    p = Prog(f'quasiperfect' + ('' if c == 1 else f'_c{c}'))
    p.reg('n', 'x', 'w', 'sg')
    p.set('n', 1)
    p.label('L')
    p.copy('x', 'n'); p.call('SIGMA', 'RAs')
    p.copy('w', 'n'); p.add('w', 'n'); p.addc('w', c)
    p.cmp('sg', 'w', None, 'HALT', None)
    p.inc('n'); p.jmp('L')
    p.label('HALT'); p.halt()
    sub_sigma(p)
    return p


def quasiperfect_ref(c, maxn=10**5):
    for n in range(1, maxn):
        if sum(d for d in range(1, n + 1) if n % d == 0) == 2 * n + c:
            return n
    return None


# ------------------------------------------------------------------ 6. Erdős–Gyárfás
def erdos_gyarfas(kmin=2, nmax=None):
    """Halts iff some finite simple graph with minimum degree >= 3 has no cycle
    whose length is a power of two (2^kmin, 2^(kmin+1), ... <= n).
    Graphs on n vertices are edge bitmasks over pairs u<v,
    index(u,v) = u*n - u(u+1)/2 + (v-u-1).  A cycle of length L is found by
    enumerating vertex sequences t in [0, n^L) with distinct digits."""
    p = Prog('erdos_gyarfas' + ('' if kmin == 2 else '_mut'))
    p.reg('n', 'E', 'MM', 'm', 'v', 'u', 'deg', 'L', 'TT', 't', 'i', 'j',
          'di', 'dj', 'w', 'w2', 'au', 'av', 'aq', 'ar', 'three', 'dq')
    p.set('TWO', 2); p.set('three', 3); p.set('n', 4)
    p.label('NL')
    # E = n(n-1)/2 ; MM = 2^E
    p.copy('w', 'n'); p.dec('w', 'X0'); p.label('X0')
    p.mul('w2', 'n', 'w'); p.divmod('E', 'w', 'w2', 'TWO')
    p.set('MM', 1); p.copy('i', 'E')
    p.label('MM_L'); p.dec('i', 'MM_D'); p.copy('w', 'MM'); p.add('MM', 'w'); p.jmp('MM_L')
    p.label('MM_D'); p.clr('m')
    p.label('ML'); p.cmp('m', 'MM', None, 'NEXTN', 'NEXTN')
    # ---- min degree >= 3
    p.clr('v')
    p.label('VL'); p.cmp('v', 'n', None, 'DEGOK', 'DEGOK')
    p.clr('deg'); p.clr('u')
    p.label('UL'); p.cmp('u', 'n', None, 'UD', 'UD')
    p.copy('au', 'u'); p.copy('av', 'v'); p.call('ADJ', 'RAj'); p.add('deg', 'GB')
    p.inc('u'); p.jmp('UL')
    p.label('UD'); p.cmp('deg', 'three', 'NEXTM', None, None)
    p.inc('v'); p.jmp('VL')
    p.label('DEGOK')
    # ---- cycles of length L = 2^kmin, 2^(kmin+1), ... <= n
    p.set('L', 2 ** kmin)
    p.label('LL'); p.cmp('L', 'n', None, None, 'HALT')
    # TT = n^L
    p.set('TT', 1); p.copy('i', 'L')
    p.label('TT_L'); p.dec('i', 'TT_D'); p.mul('w', 'TT', 'n'); p.copy('TT', 'w'); p.jmp('TT_L')
    p.label('TT_D'); p.clr('t')
    p.label('TL'); p.cmp('t', 'TT', None, 'NEXTL', 'NEXTL')
    # digits distinct
    p.clr('i')
    p.label('I_L'); p.cmp('i', 'L', None, 'DISTINCT', 'DISTINCT')
    p.copy('dq', 'i'); p.call('DIGIT', 'RAd'); p.copy('di', 'dq')
    p.copy('j', 'i'); p.inc('j')
    p.label('J_L'); p.cmp('j', 'L', None, 'I_N', 'I_N')
    p.copy('dq', 'j'); p.call('DIGIT', 'RAd')
    p.cmp('dq', 'di', None, 'NEXTT', None)
    p.inc('j'); p.jmp('J_L')
    p.label('I_N'); p.inc('i'); p.jmp('I_L')
    p.label('DISTINCT')
    # consecutive (cyclic) adjacency
    p.clr('i')
    p.label('C_L'); p.cmp('i', 'L', None, 'NEXTM', 'NEXTM')    # found a cycle
    p.copy('dq', 'i'); p.call('DIGIT', 'RAd'); p.copy('au', 'dq')
    p.copy('j', 'i'); p.inc('j'); p.cmp('j', 'L', None, None, 'C_W')
    p.jmp('C_J')
    p.label('C_W'); p.clr('j')
    p.label('C_J')
    p.copy('dq', 'j'); p.call('DIGIT', 'RAd'); p.copy('av', 'dq')
    p.call('ADJ', 'RAj'); p.jz('GB', 'NEXTT')
    p.inc('i'); p.jmp('C_L')
    p.label('NEXTT'); p.inc('t'); p.jmp('TL')
    p.label('NEXTL'); p.copy('w', 'L'); p.add('L', 'w'); p.jmp('LL')
    p.label('NEXTM'); p.inc('m'); p.jmp('ML')
    p.label('NEXTN')
    if nmax:
        p.cmp('n', p.reg('NMAX') or 'NMAX', None, 'STOP', 'STOP')
    p.inc('n'); p.jmp('NL')
    p.label('HALT'); p.halt()
    if nmax:
        p.label('STOP'); p.halt()
    # DIGIT: dq <- floor(t / n^dq) mod n
    p.label('DIGIT')
    p.set('w', 1)
    p.label('DG_L'); p.dec('dq', 'DG_D'); p.mul('w2', 'w', 'n'); p.copy('w', 'w2'); p.jmp('DG_L')
    p.label('DG_D'); p.divmod('aq', 'w2', 't', 'w'); p.divmod('w', 'dq', 'aq', 'n')
    p.clr('w'); p.clr('w2'); p.clr('aq')
    p.ret('RAd')
    # ADJ: GB <- [au != av and edge {au,av} in m]
    p.label('ADJ')
    p.cmp('au', 'av', None, 'AD_Z', 'AD_SW')
    p.jmp('AD_GO')
    p.label('AD_SW'); p.copy('w', 'au'); p.copy('au', 'av'); p.copy('av', 'w')
    p.label('AD_GO')
    # idx = au*n - au(au+1)/2 + (av-au-1)   (au < av)
    p.mul('ar', 'au', 'n')
    p.copy('w', 'au'); p.inc('w'); p.mul('w2', 'au', 'w'); p.divmod('aq', 'w', 'w2', 'TWO')
    p.sub('ar', 'aq'); p.add('ar', 'av'); p.sub('ar', 'au'); p.dec('ar', 'AD_X'); p.label('AD_X')
    getbit(p, 'm', 'ar')
    p.clr('w'); p.clr('w2'); p.clr('aq'); p.clr('ar')
    p.ret('RAj')
    p.label('AD_Z'); p.clr('GB'); p.ret('RAj')
    sub_getbit(p)
    if nmax:
        p.code.insert(0, ('set', 'NMAX', nmax))
        p.labels = {k: v + 1 for k, v in p.labels.items()}
    return p


def erdos_gyarfas_ref(kmin=2, nmax=5):
    from itertools import permutations
    for n in range(4, nmax + 1):
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        for m in range(1 << len(pairs)):
            adj = {(u, v) for k, (u, v) in enumerate(pairs) if m >> k & 1}
            ad = lambda x, y: (min(x, y), max(x, y)) in adj
            if any(sum(ad(u, v) for u in range(n) if u != v) < 3 for v in range(n)):
                continue
            L, found = 2 ** kmin, False
            while L <= n and not found:
                for seq in permutations(range(n), L):
                    if all(ad(seq[i], seq[(i + 1) % L]) for i in range(L)):
                        found = True; break
                L *= 2
            if not found:
                return (n, m)
    return None


# ------------------------------------------------------------------ 7. Landau n^2+1 (beeping)
def landau(limit=None):
    """Beeps once for each n >= 1 with n^2 + 1 prime.  Beeps forever iff there
    are infinitely many primes of the form n^2+1 (Landau's 4th problem).
    With `limit`, halts after n = limit (test version)."""
    p = Prog('landau' + ('' if limit is None else f'_upto{limit}'))
    p.reg('n', 'X', 'd', 'q', 'r', 'two')
    p.set('two', 2); p.set('n', 1)
    p.label('L')
    p.mul('X', 'n', 'n'); p.inc('X')
    # primality by trial division d = 2..X-1
    p.set('d', 2)
    p.label('PD'); p.cmp('d', 'X', None, 'PRIME', 'PRIME')
    p.divmod('q', 'r', 'X', 'd'); p.jz('r', 'NEXT')
    p.inc('d'); p.jmp('PD')
    p.label('PRIME'); p.beep()
    p.label('NEXT')
    if limit is not None:
        p.reg('LIM'); p.cmp('n', 'LIM', None, 'STOP', 'STOP')
    p.inc('n'); p.jmp('L')
    if limit is not None:
        p.label('STOP'); p.halt()
        p.code.insert(0, ('set', 'LIM', limit))
        p.labels = {k: v + 1 for k, v in p.labels.items()}
    return p


def landau_ref(limit):
    isp = lambda x: x >= 2 and all(x % d for d in range(2, x))
    return sum(1 for n in range(1, limit + 1) if isp(n * n + 1))


REAL = {
    'aliquot_276': aliquot,
    'three_cubes_114': three_cubes,
    'magic_square_of_squares': magic_squares,
    'union_closed_sets': union_closed,
    'quasiperfect': quasiperfect,
    'erdos_gyarfas': erdos_gyarfas,
    'landau_n2p1_bbb': landau,
}
