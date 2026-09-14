"""TASK 4: adversarial pass -- structural checks + classes where the repair
as stated is STILL WRONG.

W0  A == OLD pointwise?  (is the partitional convention literally the fiber
    product, or does it merely score the same?)
W1  UNDER-DECLARED EVENT INTERFACE: E_S' strictly inside E1 & E2.
W2  LINE failures vs M1 & M3 (is ledger truncation exactly the culprit?)
W3  NON-LOCAL GOAL: one clause whose events straddle both interiors.
W4  NON-AFFINE CAPS: mark capacities in {1,2,3} and multiset consumption.
W5  PRODUCING EVENTS (catalysts / returned stock): ledger in Z^M, feasibility
    = SCHEDULABILITY, not net-count.
"""
import random, itertools, sys
from collections import Counter
from fcglue_lab import *


# ------------------------------------------------------------------- W0 -----
def w0(n=300):
    rng = random.Random(555)
    c = Counter()
    for _ in range(n):
        I = gen_instance(rng, n_regions=2)
        R1, R2 = I.regions
        W1, W2 = I.local_settlements(0), I.local_settlements(1)
        old = set(glue_pair(I, W1, R1.events, W2, R2.events, "OLD"))
        a = set(glue_pair(I, W1, R1.events, W2, R2.events, "A",
                          declared_shared_marks=R1.marks & R2.marks))
        c["same" if old == a else "DIFFER"] += 1
    return c


# ------------------------------------------------------------------- W1 -----
def w1(n=400):
    rng = random.Random(777)
    c = Counter()
    ex = None
    made = tries = 0
    while made < n and tries < 40000:
        tries += 1
        I = gen_instance(rng, n_regions=2)
        R1, R2 = I.regions
        ES = R1.events & R2.events
        if len(ES) < 1:
            continue
        made += 1
        truth = set(I.union_settlements())
        hidden = rng.choice(sorted(ES))
        ESp = ES - {hidden}
        g = set(glue_pair(I, I.local_settlements(0), R1.events,
                          I.local_settlements(1), R2.events, "B",
                          declared_shared_events=ESp))
        if g == truth:
            c["ok"] += 1
        else:
            c["FAIL"] += 1
            c["spurious"] += len(g - truth) > 0
            c["missing"] += len(truth - g) > 0
            if ex is None and truth:
                ex = (I, truth, g, hidden)
    return c, ex


# ------------------------------------------------------------------- W2 -----
def w2(n=300):
    rng = random.Random(2468)
    c = Counter()
    made = tries = 0
    while made < n and tries < 60000:
        tries += 1
        I = gen_instance(rng, n_regions=3)
        truth = set(I.union_settlements())
        if not truth:
            continue
        made += 1
        R = I.regions
        W = [I.local_settlements(r) for r in range(3)]
        E = [R[r].events for r in range(3)]
        g12 = glue_pair(I, W[0], E[0], W[1], E[1], "B")
        E12 = frozenset(E[0]) | frozenset(E[1])
        LINE = set(glue_pair(I, g12, E12, W[2], E[2], "BLOC",
                             declared_shared_marks=frozenset(R[1].marks & R[2].marks)))
        touch = bool(R[0].marks & R[2].marks)
        ok = LINE == truth
        c[f"touch={touch}_{'ok' if ok else 'FAIL'}"] += 1
    return c


# ------------------------------------------------------------------- W3 -----
def w3(n=300):
    """A goal clause straddling both interiors cannot be carried by either
    local settlement family.  The modeller's only lawful moves are to drop it
    locally (and hope gluing restores it) -- test whether it does."""
    rng = random.Random(1357)
    c = Counter()
    ex = None
    made = tries = 0
    while made < n and tries < 60000:
        tries += 1
        I = gen_instance(rng, n_regions=2)
        R1, R2 = I.regions
        int1 = sorted(R1.events - R2.events)
        int2 = sorted(R2.events - R1.events)
        if not int1 or not int2:
            continue
        straddle = frozenset({rng.choice(int1), rng.choice(int2)})
        # ground truth WITH the straddling clause
        ev = sorted(R1.events | R2.events)
        truth = set(I._settlements(ev, tuple(list(R1.clauses) + list(R2.clauses)
                                             + [straddle])))
        if not truth:
            continue
        made += 1
        # local families can only enforce the clauses they can see
        g = set(glue_pair(I, I.local_settlements(0), R1.events,
                          I.local_settlements(1), R2.events, "B"))
        if g == truth:
            c["ok"] += 1
        else:
            c["FAIL"] += 1
            if ex is None:
                ex = (I, truth, g, straddle)
    return c, ex


# ---------------------------------------------------- W4/W5: general ledger --
class GEvent:
    def __init__(self, cons, prod=None, cost=0):
        self.cons = dict(cons)          # mark -> multiplicity consumed
        self.prod = dict(prod or {})    # mark -> multiplicity produced
        self.cost = cost


def gnu(events, w, nm):
    v = [0] * nm
    for e in w:
        for m, k in events[e].cons.items():
            v[m] += k
    return tuple(v)


def gsettlements(events, ev, clauses, cap, nm):
    out = []
    ev = sorted(ev)
    for bits in range(1 << len(ev)):
        w = frozenset(ev[i] for i in range(len(ev)) if bits >> i & 1)
        nu = gnu(events, w, nm)
        if any(nu[m] > cap[m] for m in range(nm)):
            continue
        if all(w & set(cl) for cl in clauses):
            out.append(w)
    return out


def w4(n=300):
    """capacities in {1,2,3}, multiset consumption.  Is the SAME Agg
    (inclusion-exclusion) still exactly right against cap B != (1,..,1)?"""
    rng = random.Random(24680)
    c = Counter()
    for _ in range(n):
        nm = rng.randint(5, 8)
        cap = [rng.randint(1, 3) for _ in range(nm)]
        s = rng.randint(1, 3)
        MS = set(range(s))
        rest = list(range(s, nm))
        M1 = MS | {m for m in rest if rng.random() < .5}
        M2 = MS | (set(rest) - M1)
        events, own = [], []
        for _ in range(rng.randint(6, 10)):
            if rng.random() < .25 and MS:
                pool, ow = sorted(MS), (0, 1)
            else:
                i = rng.randrange(2)
                pool, ow = sorted(M1 if i == 0 else M2), (i,)
            k = rng.randint(1, min(3, len(pool)))
            cons = {m: rng.randint(1, 2) for m in rng.sample(pool, k)}
            events.append(GEvent(cons)); own.append(ow)
        E = [set(), set()]
        for i, ow in enumerate(own):
            for r in ow:
                E[r].add(i)
        if not E[0] or not E[1]:
            continue
        cl = [[], []]
        for t in rng.sample(range(len(events)), min(3, len(events))):
            for r in own[t]:
                cl[r].append(frozenset({t}))
        truth = set(gsettlements(events, E[0] | E[1],
                                 tuple(cl[0] + cl[1]), cap, nm))
        W = [gsettlements(events, E[r], tuple(cl[r]), cap, nm) for r in (0, 1)]
        ES = E[0] & E[1]
        glued = set()
        for w1_ in W[0]:
            for w2_ in W[1]:
                if (w1_ & ES) != (w2_ & ES):
                    continue
                n1, n2, nS = (gnu(events, w1_, nm), gnu(events, w2_, nm),
                              gnu(events, w1_ & ES, nm))
                if all(n1[m] + n2[m] - nS[m] <= cap[m] for m in range(nm)):
                    glued.add(w1_ | w2_)
        c["ok" if glued == truth else "FAIL"] += 1
    return c


def _greedy_order(events, w, nm, stock0):
    """Fast path: fire any enabled event, in arbitrary order, never backtrack.
    INCOMPLETE once events consume -- see firing_order() -- so it is only used
    as a one-sided fast path (greedy success implies schedulability)."""
    stock = list(stock0)
    rem = set(w)
    order = []
    progress = True
    while rem and progress:
        progress = False
        for e in list(rem):
            if all(stock[m] >= k for m, k in events[e].cons.items()):
                for m, k in events[e].cons.items():
                    stock[m] -= k
                for m, k in events[e].prod.items():
                    stock[m] += k
                rem.discard(e)
                order.append(e)
                progress = True
    return order if not rem else None


def firing_order(events, w, nm, stock0):
    """EXACT: return a firing ORDER of exactly the events in w that keeps stock
    >= 0 throughout, or None if no such order exists.  Memoized depth-first
    search over enabled events.

    Greedy is NOT exact once events consume, because firing an enabled event
    can disable another.  Minimal witness, with one token of mark a:
        e1 = (a -> .)   e2 = (a -> a)
    firing e1 first strands e2, firing e2 first succeeds.  The greedy verdict
    then depends on the arbitrary iteration order of the event indices, which
    is by itself proof that it is not a predicate of the instance.
    """
    fast = _greedy_order(events, w, nm, stock0)
    if fast is not None:                     # greedy success is always genuine
        return fast
    seen = set()

    def rec(rem, stock):
        if not rem:
            return []
        key = (rem, stock)
        if key in seen:
            return None
        seen.add(key)
        for e in rem:
            if all(stock[m] >= k for m, k in events[e].cons.items()):
                st = list(stock)
                for m, k in events[e].cons.items():
                    st[m] -= k
                for m, k in events[e].prod.items():
                    st[m] += k
                tail = rec(rem - {e}, tuple(st))
                if tail is not None:
                    return [e] + tail
        return None

    return rec(frozenset(w), tuple(stock0))


def schedulable(events, w, nm, stock0):
    """exists a firing ORDER keeping stock >= 0."""
    return firing_order(events, w, nm, stock0) is not None


def w5(n=400):
    """PRODUCING events: the net ledger is still additive, so Agg is still
    inclusion-exclusion -- but is the ledger INEQUALITY still equivalent to
    global settlement?"""
    rng = random.Random(13579)
    c = Counter()
    ex = None
    made = tries = 0
    while made < n and tries < 80000:
        tries += 1
        nm = rng.randint(5, 7)
        stock0 = [1 if rng.random() < .55 else 0 for _ in range(nm)]
        s = rng.randint(1, 2)
        MS = set(range(s))
        rest = list(range(s, nm))
        M1 = MS | {m for m in rest if rng.random() < .5}
        M2 = MS | (set(rest) - M1)
        events, own = [], []
        for _ in range(rng.randint(5, 8)):
            if rng.random() < .25:
                pool, ow = sorted(MS), (0, 1)
            else:
                i = rng.randrange(2)
                pool, ow = sorted(M1 if i == 0 else M2), (i,)
            cons = {rng.choice(pool): 1}
            prod = {}
            if rng.random() < .5:
                prod = {rng.choice(pool): 1}
            events.append(GEvent(cons, prod)); own.append(ow)
        E = [set(), set()]
        for i, ow in enumerate(own):
            for r in ow:
                E[r].add(i)
        if not E[0] or not E[1]:
            continue

        def net_ok(w, region_marks=None):
            v = [0] * nm
            for e in w:
                for m, k in events[e].cons.items():
                    v[m] += k
                for m, k in events[e].prod.items():
                    v[m] -= k
            return all(v[m] <= stock0[m] for m in range(nm)), tuple(v)

        def loc(r):
            out = []
            ev = sorted(E[r])
            for bits in range(1 << len(ev)):
                w = frozenset(ev[i] for i in range(len(ev)) if bits >> i & 1)
                if schedulable(events, w, nm, stock0):
                    out.append(w)
            return out

        ev = sorted(E[0] | E[1])
        truth = set()
        for bits in range(1 << len(ev)):
            w = frozenset(ev[i] for i in range(len(ev)) if bits >> i & 1)
            if schedulable(events, w, nm, stock0):
                truth.add(w)
        W = [loc(0), loc(1)]
        ES = E[0] & E[1]
        glued = set()
        for w1_ in W[0]:
            for w2_ in W[1]:
                if (w1_ & ES) != (w2_ & ES):
                    continue
                _, n1 = net_ok(w1_)
                _, n2 = net_ok(w2_)
                _, nS = net_ok(w1_ & ES)
                if all(n1[m] + n2[m] - nS[m] <= stock0[m] for m in range(nm)):
                    glued.add(w1_ | w2_)
        made += 1
        if glued == truth:
            c["ok"] += 1
        else:
            c["FAIL"] += 1
            if len(glued - truth):
                c["spurious"] += 1
            if len(truth - glued):
                c["missing"] += 1
            if ex is None and (glued - truth):
                ex = (events, stock0, nm, E, truth, glued)
    return made, c, ex


# Pinned outcomes.  This pass is ADVERSARIAL: a nonzero FAIL count is a
# FINDING, not an error.  What must not change silently is the finding, so the
# gate pins the numbers and any drift exits nonzero.
BASELINE = {
    "W0": {"same": 300},
    "W1": {"ok": 385, "FAIL": 15, "spurious": 0, "missing": 15},
    "W2": {"touch=False_ok": 191, "touch=True_ok": 81, "touch=True_FAIL": 28},
    "W3": {"ok": 200, "FAIL": 100},
    "W4": {"ok": 300},
    "W5": {"ok": 317, "FAIL": 83, "missing": 83},
}
_DRIFT = []


def gate(name, got):
    if dict(got) != BASELINE[name]:
        _DRIFT.append(f"{name}: got {dict(got)} want {BASELINE[name]}")
    return dict(got)


if __name__ == "__main__":
    print("=" * 78)
    print("TASK 4 -- adversarial / boundary-of-validity pass")
    print("=" * 78)

    print(f"\n[W0] convention A vs OLD fiber product, pointwise on 300 "
          f"instances: {gate('W0', w0())}")

    c, ex = w1()
    gate('W1', c)
    print(f"\n[W1] UNDER-DECLARED event interface (one shared event hidden), "
          f"400 instances: {dict(c)}")
    if ex:
        I, truth, g, hidden = ex
        print(f"     example: hidden shared event e{hidden}; "
              f"|truth|={len(truth)} |glued|={len(g)} "
              f"spurious={len(g-truth)} missing={len(truth-g)}")

    print(f"\n[W2] LINE (truncated ledger) failures vs whether M1 & M3 is "
          f"nonempty, 300 instances:\n     {gate('W2', w2())}")

    c, ex = w3()
    gate('W3', c)
    print(f"\n[W3] NON-LOCAL goal clause straddling both interiors, "
          f"300 instances: {dict(c)}")
    if ex:
        I, truth, g, st = ex
        print(f"     example: straddling clause {sorted(st)}; "
              f"|truth|={len(truth)} |glued|={len(g)} "
              f"spurious={len(g-truth)} missing={len(truth-g)}")

    print(f"\n[W4] NON-AFFINE caps B in {{1,2,3}} + multiset consumption, "
          f"300 instances: {gate('W4', w4())}")

    made, c, ex = w5()
    gate('W5', c)
    print(f"\n[W5] PRODUCING events (ledger in Z^M, feasibility = "
          f"schedulability), {made} instances: {dict(c)}")
    if ex:
        events, stock0, nm, E, truth, glued = ex
        print("     --- counterexample (net ledger passes, no firing order exists) ---")
        for i, e in enumerate(events):
            who = [r for r in (0, 1) if i in E[r]]
            print(f"       e{i}: consumes {e.cons} produces {e.prod} regions={who}")
        print(f"       initial stock = {stock0}")
        for w in sorted(glued - truth, key=lambda s: (len(s), sorted(s)))[:2]:
            print(f"       SPURIOUS glued settlement {sorted(w)} "
                  f"-- net ledger OK, but NOT schedulable")

    if _DRIFT:
        print("")
        print("GATE FAILED -- pinned outcomes drifted:")
        for d in _DRIFT:
            print("   " + d)
        sys.exit(1)
    print("")
    print("GATE OK -- all pinned outcomes reproduced.")
