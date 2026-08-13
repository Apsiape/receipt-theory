"""TASK 1: which Agg convention reproduces ground truth on 2-region instances."""
import random, sys, statistics
from collections import Counter
from fcglue_lab import *

def analyse(inst, verbose=False):
    R1, R2 = inst.regions
    W1 = inst.local_settlements(0)
    W2 = inst.local_settlements(1)
    truth = set(inst.union_settlements())
    ES = R1.events & R2.events
    SM = R1.marks & R2.marks
    res = {}
    for mode in ("OLD", "A", "B"):
        g = glue_pair(inst, W1, R1.events, W2, R2.events, mode,
                      declared_shared_events=ES, declared_shared_marks=SM)
        res[mode] = (set(g), len(g))
    return truth, res, W1, W2, ES, SM

def main():
    rng = random.Random(20260812)
    N_FEAS, N_ANY = 250, 150
    stats = {"OLD": Counter(), "A": Counter(), "B": Counter()}
    gaps, gapsrel = [], []
    both_fail = []
    interesting = 0
    inj_fail = 0
    total = 0
    batches = [("feasible-filtered", N_FEAS, True), ("unfiltered", N_ANY, False)]
    per_batch = {}
    for name, n, filt in batches:
        cnt = Counter()
        made = 0
        tries = 0
        while made < n and tries < 20000:
            tries += 1
            inst = gen_instance(rng, n_regions=2)
            truth, res, W1, W2, ES, SM = analyse(inst)
            if filt and not truth:
                continue
            made += 1
            total += 1
            # injectivity of (w1,w2) -> w1 u w2 on the fiber product
            gl = glue_pair(inst, W1, inst.regions[0].events, W2,
                           inst.regions[1].events, "OLD",
                           declared_shared_events=ES)
            if len(gl) != len(set(gl)):
                inj_fail += 1
            if res["OLD"][0] != truth:
                interesting += 1
                gaps.append(res["OLD"][1] - len(truth))
                if len(truth):
                    gapsrel.append(res["OLD"][1] / len(truth))
            for mode in ("OLD", "A", "B"):
                ok = res[mode][0] == truth
                stats[mode]["ok" if ok else "FAIL"] += 1
                cnt[mode + ("_ok" if ok else "_FAIL")] += 1
            if res["A"][0] != truth and res["B"][0] != truth:
                both_fail.append(inst)
        per_batch[name] = (made, cnt)

    print("=" * 78)
    print("TASK 1 -- 2-region gluing conventions vs brute-force ground truth")
    print("=" * 78)
    for name, (made, cnt) in per_batch.items():
        print(f"\nbatch {name}: {made} instances")
        for mode in ("OLD", "A", "B"):
            print(f"   {mode:4s}  ok={cnt[mode+'_ok']:4d}  FAIL={cnt[mode+'_FAIL']:4d}")
    print(f"\ntotal instances                 : {total}")
    print(f"union-map injectivity failures  : {inj_fail}")
    print(f"instances where OLD != truth    : {interesting} "
          f"({100.0*interesting/total:.1f}%)")
    if gaps:
        print(f"|OLD| - |truth| : mean={statistics.mean(gaps):.2f} "
              f"median={statistics.median(gaps)} max={max(gaps)} min={min(gaps)}")
        print(f"   histogram: {sorted(Counter(gaps).items())}")
    if gapsrel:
        print(f"|OLD|/|truth| (truth>0): mean={statistics.mean(gapsrel):.3f} "
              f"max={max(gapsrel):.3f}")
    print(f"instances where BOTH A and B fail: {len(both_fail)}")
    print("\nGLOBAL VERDICT:")
    for mode in ("OLD", "A", "B"):
        print(f"   {mode:4s}  ok={stats[mode]['ok']}  FAIL={stats[mode]['FAIL']}")

    # ---- exhibit the smallest counterexample killing OLD and A ----
    rng2 = random.Random(7)
    best = None
    while True:
        inst = gen_instance(rng2, n_regions=2)
        truth, res, W1, W2, ES, SM = analyse(inst)
        if truth and res["A"][0] != truth and res["B"][0] == truth:
            extra = res["A"][0] - truth
            if len(extra) == 1 and len(truth) <= 4:
                best = (inst, truth, res, extra)
                break
    inst, truth, res, extra = best
    print("\n" + "-" * 78)
    print("MINIMAL WITNESS killing OLD and convention A (partitional):")
    print("-" * 78)
    for i, e in enumerate(inst.events):
        who = [r for r in (0, 1) if i in inst.regions[r].events]
        print(f"  e{i}: consumes {sorted(e.consume)}  cost={e.cost}  regions={who}")
    for r in (0, 1):
        print(f"  R{r+1}: marks={sorted(inst.regions[r].marks)} "
              f"events={sorted(inst.regions[r].events)} "
              f"goal={[sorted(c) for c in inst.regions[r].clauses]}")
    print(f"  shared marks  = {sorted(inst.regions[0].marks & inst.regions[1].marks)}")
    print(f"  shared events = {sorted(inst.regions[0].events & inst.regions[1].events)}")
    print(f"  |truth|={len(truth)}  |OLD|={res['OLD'][1]}  |A|={res['A'][1]}  |B|={res['B'][1]}")
    for w in sorted(extra, key=lambda s: sorted(s)):
        print(f"  SPURIOUS glued settlement {sorted(w)} : nu={inst.nu(w)}")
        w1 = w & inst.regions[0].events
        w2 = w & inst.regions[1].events
        print(f"     w1={sorted(w1)} nu1={inst.nu(w1)}")
        print(f"     w2={sorted(w2)} nu2={inst.nu(w2)}")
        bad = [m for m in range(inst.n_marks) if inst.nu(w)[m] > 1]
        print(f"     marks consumed twice globally: {bad}")

if __name__ == "__main__":
    main()
