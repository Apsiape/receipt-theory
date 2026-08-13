# ITEM 2: does mu_{b,c}: G_b G_c ~= G_bc survive CONSTRAINED (A4) gluing?
import itertools
# 1-d chain of sites, each carries usage u in {0..U}; G_b glues b consecutive blocks
# with a declared cap. Two cap regimes.
U=3
def Gcomp(cap_fn, b, inner):  # inner = list of admissible tuples for one sub-block
    out=[]
    for t in itertools.product(inner, repeat=b):
        flat=tuple(x for blk in t for x in blk)
        if sum(flat) <= cap_fn(len(flat)): out.append(flat)
    return set(out)
singles=[(u,) for u in range(U+1)]

for name, cap_fn in [("one-use style, SCALE-INVARIANT cap (total<=1)", lambda n:1),
                     ("EXTENSIVE cap B_R = |R| (total<=n)",            lambda n:n)]:
    G3 = Gcomp(cap_fn,3,singles)
    G23 = Gcomp(cap_fn,2,sorted(G3))
    G6 = Gcomp(cap_fn,6,singles)
    print(f"{name}: |G2G3|={len(G23)} |G6|={len(G6)}  equal={G23==G6}")
    if G23!=G6:
        ex = sorted(G6-G23)[:3]
        print("   in G6 but NOT in G2.G3 (mu_{2,3} FAILS):", ex)
