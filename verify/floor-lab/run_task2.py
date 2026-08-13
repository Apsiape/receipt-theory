"""TASK 2: associativity / Cech-locality of the repaired gluing on 3 regions.

Compared on every instance:
  truth      brute force on R1 u R2 u R3
  LEFT       glue(glue(R1,R2),R3)   convention B, ledger over ALL marks
  RIGHT      glue(R1,glue(R2,R3))   convention B, ledger over ALL marks
  MOB        one-shot nerve Moebius inclusion-exclusion (k=3)
  PAIR       agreement + convention B on every PAIR, no triple term
  LINE       LEFT but the second glue only enforces the cap on the DECLARED
             adjacency marks M2 & M3 (the "R1 and R3 do not touch" assumption)
  OLD        ordinary fiber product, folded
"""
import random
from collections import Counter
from fcglue_lab import *

def run(n=200, triple_overlap=False, seed=99):
    rng = random.Random(seed)
    cnt = Counter()
    made = 0
    tries = 0
    fails = {k: [] for k in ("LEFT", "RIGHT", "MOB", "PAIR", "LINE", "OLD")}
    assoc_mismatch = 0
    while made < n and tries < 40000:
        tries += 1
        inst = gen_instance(rng, n_regions=3, triple_overlap=triple_overlap)
        Rs = inst.regions
        truth = set(inst.union_settlements())
        if not truth:
            continue
        made += 1
        W = [inst.local_settlements(r) for r in range(3)]
        E = [Rs[r].events for r in range(3)]
        M = [Rs[r].marks for r in range(3)]

        g12 = glue_pair(inst, W[0], E[0], W[1], E[1], "B")
        E12 = frozenset(E[0]) | frozenset(E[1])
        LEFT = set(glue_pair(inst, g12, E12, W[2], E[2], "B"))

        g23 = glue_pair(inst, W[1], E[1], W[2], E[2], "B")
        E23 = frozenset(E[1]) | frozenset(E[2])
        RIGHT = set(glue_pair(inst, W[0], E[0], g23, E23, "B"))

        MOB = set(glue_moebius(inst, W, E))
        PAIR = set(glue_pairwise_only(inst, W, E))
        LINE = set(glue_pair(inst, g12, E12, W[2], E[2], "BLOC",
                             declared_shared_marks=frozenset(M[1] & M[2])))
        o12 = glue_pair(inst, W[0], E[0], W[1], E[1], "OLD")
        OLD = set(glue_pair(inst, o12, E12, W[2], E[2], "OLD"))

        got = dict(LEFT=LEFT, RIGHT=RIGHT, MOB=MOB, PAIR=PAIR, LINE=LINE, OLD=OLD)
        for k, v in got.items():
            if v == truth:
                cnt[k + "_ok"] += 1
            else:
                cnt[k + "_FAIL"] += 1
                if len(fails[k]) < 3:
                    fails[k].append((inst, truth, v))
        if LEFT != RIGHT:
            assoc_mismatch += 1
        # does R1 actually share marks with R3?
        if M[0] & M[2]:
            cnt["has_M1M3"] += 1
    return made, cnt, fails, assoc_mismatch


def show_fail(tag, inst, truth, got):
    print(f"\n  --- {tag} counterexample ---")
    for i, e in enumerate(inst.events):
        who = [r for r in range(3) if i in inst.regions[r].events]
        print(f"    e{i}: consumes {sorted(e.consume)} regions={who}")
    for r in range(3):
        print(f"    R{r+1}: marks={sorted(inst.regions[r].marks)} "
              f"events={sorted(inst.regions[r].events)} "
              f"goal={[sorted(c) for c in inst.regions[r].clauses]}")
    print(f"    M1&M3 = {sorted(inst.regions[0].marks & inst.regions[2].marks)}")
    print(f"    |truth|={len(truth)} |got|={len(got)}")
    for w in sorted(got - truth, key=lambda s: sorted(s))[:2]:
        bad = [m for m in range(inst.n_marks) if inst.nu(w)[m] > 1]
        print(f"    SPURIOUS {sorted(w)} nu={inst.nu(w)} double-used marks={bad}")
    for w in sorted(truth - got, key=lambda s: sorted(s))[:2]:
        print(f"    MISSING  {sorted(w)} nu={inst.nu(w)}")


if __name__ == "__main__":
    print("=" * 78)
    print("TASK 2 -- associativity / locality of repaired gluing (3 regions)")
    print("=" * 78)
    for label, trip in (("LINE topology R1-R2-R3", False),
                        ("with forced TRIPLE overlap", True)):
        made, cnt, fails, mm = run(n=200, triple_overlap=trip,
                                   seed=1234 if not trip else 4321)
        print(f"\n[{label}]  {made} feasible instances "
              f"({cnt['has_M1M3']} of them have M1&M3 != empty)")
        for k in ("LEFT", "RIGHT", "MOB", "PAIR", "LINE", "OLD"):
            print(f"   {k:6s} ok={cnt[k+'_ok']:4d} FAIL={cnt[k+'_FAIL']:4d}")
        print(f"   LEFT != RIGHT (associativity mismatches): {mm}")
        for k in ("LEFT", "RIGHT", "MOB", "PAIR", "LINE"):
            if fails[k]:
                show_fail(k, *fails[k][0])
                break
