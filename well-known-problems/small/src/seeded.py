"""Seed the existing 5n+1 cryptid (Math Kook, BB(9)) with an arbitrary starting value s:
s new start states write s ones left to right, then hand over to the original
state A on the second-to-last one, which is exactly the configuration the
original machine reaches (with s = 7) after 20 steps."""
from sim import parse
ORIG = '1RB0LC_1LC---_0RH1LD_1LE1LC_1RE1RF_0LG0LF_0LE1LA_0RE0RI_0LA1RI'
def name(i):
    from string import ascii_uppercase as U
    return U[i] if i < 26 else U[i // 26 - 1] + U[i % 26]
def build(s):
    rows = ORIG.split('_')
    n0 = s                                    # init states 0..s-1, original states shifted by s
    remap = lambda c: name(ord(c) - 65 + n0)
    out = []
    for k in range(s):
        nxt = name(k + 1) if k < s - 1 else remap('A')
        out.append(f"1{'R' if k < s - 1 else 'L'}{nxt}" + '---')    # only reads 0
    for r in rows:
        cells = [r[i:i + 3] for i in range(0, 6, 3)]
        out.append(''.join('---' if c == '---' else c[:2] + remap(c[2]) for c in cells))
    return '_'.join(out)
