"""TASK 3: Q-COST budget Bellman.

V_true    : brute-force min cost over ground-truth global settlements.
V_budget  : Bellman whose state is (interface trace, RESIDUAL BUDGET), i.e.
            min-plus convolution over u1,u2 with Agg(u1,u2,uS) <= (1,...,1).
V_blind   : Bellman whose state is the interface trace ONLY (budget-blind),
            V_blind = min_t [ min c(w1|t) + min c(w2|t) - c(w_S(t)) ].
Gamma_budget = V_true - V_blind  (the budget/gluing premium of 5.1).

NOTE ON GOALS.  With singleton goals ("these target events must fire") the
cost problem is degenerate: the min-cost settlement is always exactly the
target set, so Gamma == 0 identically.  Genuine cost structure needs a real
CHOICE, i.e. covering clauses (>=1 of a set must fire) -- the canonical
clutter form of CORE 5.2.  Singleton clauses remain a special case.
"""
import random, statistics
from collections import Counter, defaultdict
from fcglue_lab import *

INF = float("inf")


def with_clutter_goals(inst, rng, kmin=2, kmax=4):
    regs = []
    for r, R in enumerate(inst.regions):
        ev = sorted(R.events)
        cl = []
        for _ in range(rng.randint(kmin, kmax)):
            sz = rng.randint(1, min(3, len(ev)))
            cl.append(frozenset(rng.sample(ev, sz)))
        regs.append(Region(R.marks, R.events, tuple(cl)))
    return Instance(inst.n_marks, inst.events, regs)


def recost(inst, rng, pzero=0.35):
    ev = [Event(e.consume, 0 if rng.random() < pzero else rng.randint(1, 9))
          for e in inst.events]
    return Instance(inst.n_marks, ev, inst.regions)


def bellman(inst):
    R1, R2 = inst.regions
    ES = R1.events & R2.events
    SM = sorted(R1.marks & R2.marks)
    bit = {m: 1 << i for i, m in enumerate(SM)}

    def tables(r):
        t = defaultdict(lambda: INF)
        for w in inst.local_settlements(r):
            nu = inst.nu(w)
            u = 0
            for m in SM:
                if nu[m]:
                    u |= bit[m]
            key = (frozenset(w) & ES, u)
            t[key] = min(t[key], inst.cost(w))
        return t

    T1, T2 = tables(0), tables(1)
    by1, by2 = defaultdict(dict), defaultdict(dict)
    for (t, u), c in T1.items():
        by1[t][u] = min(by1[t].get(u, INF), c)
    for (t, u), c in T2.items():
        by2[t][u] = min(by2[t].get(u, INF), c)

    V_budget, V_blind = INF, INF
    for t in set(by1) & set(by2):
        nuS = inst.nu(t)
        uS = 0
        for m in SM:
            if nuS[m]:
                uS |= bit[m]
        cS = inst.cost(t)
        # budget-blind: forget the ledger, keep only the interface trace
        V_blind = min(V_blind, min(by1[t].values()) + min(by2[t].values()) - cS)
        # budget-aware: min-plus convolution over the residual-budget lattice
        for u1, c1 in by1[t].items():
            for u2, c2 in by2[t].items():
                if (u1 & u2) & ~uS == 0:          # Agg(u1,u2,uS) <= 1
                    V_budget = min(V_budget, c1 + c2 - cS)
    return V_budget, V_blind


def v_true(inst):
    ws = inst.union_settlements()
    return min((inst.cost(w) for w in ws), default=INF)


def canonical():
    """5-vs-0: each side has a cost-0 action consuming the SAME unique shared
    mark m0, and a cost-5 action that does not."""
    # marks: 0 = shared m0, 1 = p1 (R1 private), 2 = p2 (R2 private)
    ev = [Event(frozenset({0}), 0),   # e0 = a1
          Event(frozenset({1}), 5),   # e1 = b1
          Event(frozenset({0}), 0),   # e2 = a2
          Event(frozenset({2}), 5)]   # e3 = b2
    R1 = Region(frozenset({0, 1}), frozenset({0, 1}), (frozenset({0, 1}),))
    R2 = Region(frozenset({0, 2}), frozenset({2, 3}), (frozenset({2, 3}),))
    return Instance(3, ev, [R1, R2])


def scaling_family(k):
    """k independent copies of the canonical gadget -> Gamma should be 5k."""
    ev, cl1, cl2 = [], [], []
    marks = 0
    R1m, R2m, R1e, R2e = set(), set(), set(), set()
    for i in range(k):
        m0, p1, p2 = marks, marks + 1, marks + 2
        marks += 3
        a1, b1, a2, b2 = len(ev), len(ev) + 1, len(ev) + 2, len(ev) + 3
        ev += [Event(frozenset({m0}), 0), Event(frozenset({p1}), 5),
               Event(frozenset({m0}), 0), Event(frozenset({p2}), 5)]
        cl1.append(frozenset({a1, b1})); cl2.append(frozenset({a2, b2}))
        R1m |= {m0, p1}; R2m |= {m0, p2}
        R1e |= {a1, b1}; R2e |= {a2, b2}
    R1 = Region(frozenset(R1m), frozenset(R1e), tuple(cl1))
    R2 = Region(frozenset(R2m), frozenset(R2e), tuple(cl2))
    return Instance(marks, ev, [R1, R2])


def main():
    print("=" * 78)
    print("TASK 3 -- Q-COST budget Bellman")
    print("=" * 78)

    inst = canonical()
    vt, (vb, vbl) = v_true(inst), bellman(inst)
    truth = inst.union_settlements()
    print("\n[canonical 5-vs-0 instance]")
    print("  marks: m0 shared (one-use), p1 private to R1, p2 private to R2")
    print("  R1: a1(cost0, uses m0), b1(cost5, uses p1); goal = fire >=1 of {a1,b1}")
    print("  R2: a2(cost0, uses m0), b2(cost5, uses p2); goal = fire >=1 of {a2,b2}")
    print("  shared events E_S = {} (empty interface)")
    print(f"  ground-truth settlements: "
          f"{[sorted(w) for w in sorted(truth, key=lambda s: (len(s), sorted(s)))]}"
          f"   (event ids: 0=a1 1=b1 2=a2 3=b2)")
    print(f"  V_true            = {vt}")
    print(f"  V_budget (Bellman with residual-budget state) = {vb}")
    print(f"  V_blind  (Bellman with interface state only)  = {vbl}")
    print(f"  Gamma_budget = V_true - V_blind = {vt - vbl}")

    print("\n[scaling family: k independent copies of the gadget]")
    for k in (1, 2, 3, 4, 5, 6):
        f = scaling_family(k)
        t, (b, bl) = v_true(f), bellman(f)
        print(f"  k={k}: marks={f.n_marks:2d} events={len(f.events):2d}  "
              f"V_true={t:3}  V_budget={b:3}  V_blind={bl:3}  Gamma={t-bl:3}")

    rng = random.Random(31415)
    n = 300
    made = tries = 0
    cnt = Counter()
    gammas, sizes = [], []
    strict = []
    while made < n and tries < 60000:
        tries += 1
        base = gen_instance(rng, n_regions=2)
        I = recost(with_clutter_goals(base, rng), rng)
        vt = v_true(I)
        vb, vbl = bellman(I)
        if vt is INF and vb is INF and vbl is INF:
            continue                      # wholly infeasible, uninformative
        made += 1
        cnt["budget_ok" if vb == vt else "budget_FAIL"] += 1
        if vbl == vt:
            cnt["blind_ok"] += 1
        elif vbl < vt:
            cnt["blind_UNDERCOUNT"] += 1
            g = (vt - vbl) if vt is not INF else INF
            strict.append((I, vt, vbl))
            if g is not INF:
                gammas.append(g)
                sizes.append(sum(e.cost for e in I.events))
            else:
                cnt["blind_says_feasible_but_INFEASIBLE"] += 1
        else:
            cnt["blind_OVERCOUNT(impossible?)"] += 1
    print(f"\n[random cost instances: {made} instances, 2 regions, clutter goals]")
    print(f"  V_budget == V_true : ok={cnt['budget_ok']}  FAIL={cnt['budget_FAIL']}")
    print(f"  V_blind  == V_true : ok={cnt['blind_ok']}")
    print(f"  V_blind  <  V_true (strict undercount) : {cnt['blind_UNDERCOUNT']}"
          f"   of which infeasible-but-blind-says-finite: "
          f"{cnt['blind_says_feasible_but_INFEASIBLE']}")
    print(f"  V_blind  >  V_true : {cnt['blind_OVERCOUNT(impossible?)']}")
    if gammas:
        print(f"  Gamma_budget (finite cases, n={len(gammas)}): "
              f"mean={statistics.mean(gammas):.2f} median={statistics.median(gammas)} "
              f"max={max(gammas)}")
        print(f"    histogram: {sorted(Counter(gammas).items())}")
        rel = [g / s for g, s in zip(gammas, sizes) if s]
        if rel:
            print(f"    Gamma / (total cost mass of instance): "
                  f"mean={statistics.mean(rel):.3f} max={max(rel):.3f}")
    if strict:
        I, vt, vbl = max((s for s in strict if s[1] is not INF),
                         key=lambda s: s[1] - s[2], default=strict[0])
        print("\n  --- largest random undercount witness ---")
        for i, e in enumerate(I.events):
            who = [r for r in (0, 1) if i in I.regions[r].events]
            print(f"    e{i}: consumes {sorted(e.consume)} cost={e.cost} regions={who}")
        for r in (0, 1):
            print(f"    R{r+1}: marks={sorted(I.regions[r].marks)} "
                  f"goal={[sorted(c) for c in I.regions[r].clauses]}")
        print(f"    V_true={vt} V_blind={vbl} Gamma={vt-vbl}")


if __name__ == "__main__":
    main()
