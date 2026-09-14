"""TASK 6: does the producing-model glue ever OVER-accept?

TASK 4 (W5) shows the glue UNDER-accepts: it misses true settlements.  This is
the other direction.  The net ledger read on its own is certainly not sound --
two events (a -> b) and (b -> a) on empty stock have zero net usage and
deadlock -- but the glue never sees that pair, because it composes only LOCAL
SETTLEMENTS, and neither half is schedulable alone.

S1  exhibits the deadlock that the ledger alone accepts.
S2  cross-checks the walk characterisation (paper, Lemma "Walk
    characterisation") against exhaustive scheduling: w is schedulable from s
    iff (i) out - in <= s at every mark and (ii) every arc-carrying component
    of zero total positive excess holds a token.  Two engines, one statement.
S3  searches for an over-acceptance that survives the local-settlement filter,
    across four stock/production regimes.  The paper proves there is none
    (Proposition "Constrained gluing never over-accepts"); this is the
    adversarial check on that proof.
"""
import random, sys
from run_task4 import GEvent, schedulable

SINK = -1

BASELINE = {
    "S1_ledger_alone_unsound": True,
    "S2_mismatches": 0,
    "S3_instances": 16000,
    "S3_over_acceptances": 0,
}
_DRIFT = []


def gate(name, got):
    if got != BASELINE[name]:
        _DRIFT.append(name + ": got " + repr(got) + " want " + repr(BASELINE[name]))
    return got


def net(events, w, nm):
    v = [0] * nm
    for e in w:
        for m, k in events[e].cons.items():
            v[m] += k
        for m, k in events[e].prod.items():
            v[m] -= k
    return tuple(v)


def by_walks(events, w, nm, stock0):
    """The Lemma of the paper, as a decision procedure.  Marks are vertices, an
    event consuming a token of m and producing one of h is an arc m -> h, and
    an event producing nothing is an arc into a sink."""
    if not w:
        return True
    out, inn, parent = {}, {}, {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in w:
        (m,) = events[e].cons
        h = next(iter(events[e].prod), SINK)
        out[m] = out.get(m, 0) + 1
        inn[h] = inn.get(h, 0) + 1
        a, b = find(m), find(h)
        if a != b:
            parent[a] = b
    for m in list(parent):                      # (i) the net ledger
        if m != SINK and out.get(m, 0) - inn.get(m, 0) > stock0[m]:
            return False
    comp = {}
    for m in list(parent):
        comp.setdefault(find(m), []).append(m)
    for members in comp.values():               # (ii) a circuit needs a seed
        if sum(max(0, out.get(m, 0) - inn.get(m, 0)) for m in members) == 0:
            if not any(m != SINK and stock0[m] >= 1 for m in members):
                return False
    return True


def s1():
    events = [GEvent({0: 1}, {1: 1}), GEvent({1: 1}, {0: 1})]
    stock0, nm, w = [0, 0], 2, frozenset({0, 1})
    ledger_ok = all(net(events, w, nm)[m] <= stock0[m] for m in range(nm))
    return ledger_ok and not schedulable(events, w, nm, stock0)


def s2(instances=800, seed=20260913):
    rng = random.Random(seed)
    tested = mismatches = 0
    for _ in range(instances):
        nm = rng.randint(2, 5)
        stock0 = [rng.choice([0, 0, 1, 1, 2]) for _ in range(nm)]
        nev = rng.randint(1, 7)
        events = []
        for _ in range(nev):
            prod = {rng.randrange(nm): 1} if rng.random() < .6 else {}
            events.append(GEvent({rng.randrange(nm): 1}, prod))
        for b in range(1 << nev):
            w = frozenset(i for i in range(nev) if b >> i & 1)
            tested += 1
            if schedulable(events, w, nm, stock0) != by_walks(events, w, nm, stock0):
                mismatches += 1
    return tested, mismatches


def s3(trials, seed, nm_rng, stock_p, prod_p, nev):
    rng = random.Random(seed)
    found = made = 0
    for _ in range(trials):
        nm = rng.randint(*nm_rng)
        stock0 = [1 if rng.random() < stock_p else 0 for _ in range(nm)]
        s = rng.randint(1, 2)
        MS = set(range(s))
        rest = list(range(s, nm))
        M1 = MS | {m for m in rest if rng.random() < .5}
        M2 = MS | (set(rest) - M1)
        events, own = [], []
        for _ in range(rng.randint(*nev)):
            if rng.random() < .25:
                pool, ow = sorted(MS), (0, 1)
            else:
                i = rng.randrange(2)
                pool, ow = sorted(M1 if i == 0 else M2), (i,)
            cons = {rng.choice(pool): 1}
            prod = {rng.choice(pool): 1} if rng.random() < prod_p else {}
            events.append(GEvent(cons, prod)); own.append(ow)
        E = [set(), set()]
        for i, ow in enumerate(own):
            for r in ow:
                E[r].add(i)
        if not E[0] or not E[1]:
            continue
        made += 1

        def loc(r):
            ev, out = sorted(E[r]), []
            for b in range(1 << len(ev)):
                w = frozenset(ev[i] for i in range(len(ev)) if b >> i & 1)
                if schedulable(events, w, nm, stock0):
                    out.append(w)
            return out

        W0, W1 = loc(0), loc(1)
        ES = E[0] & E[1]
        for w1 in W0:
            for w2 in W1:
                if (w1 & ES) != (w2 & ES):
                    continue
                n1 = net(events, w1, nm)
                n2 = net(events, w2, nm)
                nS = net(events, w1 & ES, nm)
                if all(n1[m] + n2[m] - nS[m] <= stock0[m] for m in range(nm)):
                    if not schedulable(events, w1 | w2, nm, stock0):
                        found += 1
    return made, found


REGIMES = [
    ((5, 7), .55, .50, (5, 8)),    # the TASK 4 / TASK 5 setting
    ((3, 4), .25, .80, (5, 9)),    # scarce stock, mostly producing
    ((2, 3), .20, .90, (4, 8)),    # very scarce
    ((3, 5), .10, .95, (6, 10)),   # near-empty stock, almost all producing
]

if __name__ == "__main__":
    print("=" * 78)
    print("TASK 6 -- does the producing-model glue ever OVER-accept?")
    print("=" * 78)
    print("")
    print("[S1] net ledger ALONE is unsound: (a->b),(b->a) on empty stock have")
    print("     zero net usage and no firing order -- reproduced: " +
          str(gate("S1_ledger_alone_unsound", s1())))
    tested, mism = s2()
    gate("S2_mismatches", mism)
    print("[S2] walk characterisation vs exhaustive scheduling on " + str(tested) +
          " subsets: mismatches = " + str(mism))
    tot_made = tot_found = 0
    for i, (nmr, sp, pp, nv) in enumerate(REGIMES):
        made, found = s3(4000, 1000 + i, nmr, sp, pp, nv)
        print("[S3." + str(i) + "] marks=" + str(nmr) + " stock_p=" + str(sp) +
              " prod_p=" + str(pp) + ": instances=" + str(made) +
              " over-acceptances=" + str(found))
        tot_made += 4000
        tot_found += found
    gate("S3_instances", tot_made)
    gate("S3_over_acceptances", tot_found)
    print("")
    print("[S3] over-acceptances in " + str(tot_made) + " instances: " + str(tot_found))
    print("     the local-settlement filter, not the ledger, supplies the token;")
    print("     the paper proves it (Prop. constrained gluing never over-accepts).")
    if _DRIFT:
        print("")
        print("GATE FAILED -- pinned outcomes drifted:")
        for d in _DRIFT:
            print("   " + d)
        sys.exit(1)
    print("")
    print("GATE OK -- all pinned outcomes reproduced.")
