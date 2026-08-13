"""TASK 5: two residual structural checks.
C1  Is OLD always a SUPERSET of truth (pure overcount, never a miss)?
C2  In the producing-mark model, WHY does gluing miss truths -- is the
    restriction map itself broken (w|_R1 not a local settlement)?
"""
import random
from collections import Counter
from fcglue_lab import *
from run_task4 import GEvent, schedulable

# ---- C1 ----
rng = random.Random(4242)
c = Counter()
for _ in range(400):
    I = gen_instance(rng, n_regions=2)
    R1, R2 = I.regions
    W1, W2 = I.local_settlements(0), I.local_settlements(1)
    truth = set(I.union_settlements())
    old = set(glue_pair(I, W1, R1.events, W2, R2.events, "OLD"))
    b = set(glue_pair(I, W1, R1.events, W2, R2.events, "B"))
    c["OLD_superset" if truth <= old else "OLD_MISSES"] += 1
    c["B_subset_OLD" if b <= old else "B_NOT_subset"] += 1
    c["B_eq_truth" if b == truth else "B_NE"] += 1
print("[C1] 400 instances:", dict(c))

# ---- C2 ----
rng = random.Random(13579)
c2 = Counter()
made = tries = 0
while made < 400 and tries < 80000:
    tries += 1
    nm = rng.randint(5, 7)
    stock0 = [1 if rng.random() < .55 else 0 for _ in range(nm)]
    s = rng.randint(1, 2)
    MS = set(range(s)); rest = list(range(s, nm))
    M1 = MS | {m for m in rest if rng.random() < .5}
    M2 = MS | (set(rest) - M1)
    events, own = [], []
    for _ in range(rng.randint(5, 8)):
        if rng.random() < .25:
            pool, ow = sorted(MS), (0, 1)
        else:
            i = rng.randrange(2); pool, ow = sorted(M1 if i == 0 else M2), (i,)
        cons = {rng.choice(pool): 1}
        prod = {rng.choice(pool): 1} if rng.random() < .5 else {}
        events.append(GEvent(cons, prod)); own.append(ow)
    E = [set(), set()]
    for i, ow in enumerate(own):
        for r in ow:
            E[r].add(i)
    if not E[0] or not E[1]:
        continue
    made += 1
    ev = sorted(E[0] | E[1])
    truth = set()
    for bits in range(1 << len(ev)):
        w = frozenset(ev[i] for i in range(len(ev)) if bits >> i & 1)
        if schedulable(events, w, nm, stock0):
            truth.add(w)
    bad_restriction = 0
    for w in truth:
        for r in (0, 1):
            if not schedulable(events, w & E[r], nm, stock0):
                bad_restriction += 1
                break
    c2["instances"] += 1
    if bad_restriction:
        c2["instances_with_broken_restriction"] += 1
    c2["truths"] += len(truth)
    c2["truths_with_non_settlement_restriction"] += bad_restriction
print("[C2] producing-mark model:", dict(c2))
