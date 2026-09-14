# Receipt Theory: Erasure, Composition, and Provenance in Finite Answerability

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21911510.svg)](https://doi.org/10.5281/zenodo.21911510)

A task-relative theory of finite representation built on three
operational laws. **Erasure**: two states may be identified exactly
when no declared lawful future can make their difference
consequential. **Composition**: local realizations compose globally
only together with every shared resource constraint and every
compatibility witness required by the declared composition law.
**Provenance**: while a distinction remains consequential, the task
must continue to factor through every causal cut — the distinction
may change carrier, but it may not silently disappear.

**Main content**

- A four-axiom core (fixed ambient consequential equivalence;
  explicit lawful transformations; resource grading;
  constraint-aware gluing) with its universal consequences: the
  minimal consequential state, canonical residue fibers, a
  fixed-domain closure classification, causal receipt locality, and
  a horizon-state theorem making "compositional openness" precise.
- **The floor amalgamation law, proved**: for consumptive one-use
  resources the exact gluing ledger is inclusion–exclusion
  Agg = ν₁ + ν₂ − ν_S over the actual overlap — an identity,
  associative under full-ledger iteration, cap-independent, with
  cap violations always witnessed pairwise, and a charted validity
  boundary (three failure classes and one robustness).
- Quantitative modules under their own hypotheses: a
  budget-complete Bellman recursion (with the 5-vs-0 gadget showing
  budget-blind recursion can certify infeasible instances at 100%
  relative error at every scale), canonical-clutter optimization,
  a normalized witness–cost duality anchored to McShane's extension
  principle, and a multiscale leverage law with the monotonicity
  hypothesis its convergence genuinely requires.
- An optional higher (homotopical) receipt extension with a scoped
  renormalization fixed-point theorem — including a proof that the
  scale-composition equivalence exists for scale-invariant caps and
  a counterexample showing it can fail for extensive budgets.
- A model atlas (event floor; complexness networks; diachronic
  identity; law selection; higher-gauge laboratories; Yang–Mills as
  an open interface) — models test the core, they do not define it.
- A provenance section and retired-formulations appendix reporting
  what two rounds of adversarial verification killed and repaired,
  because a theory whose corrections are hidden cannot be audited.

**Lineage.** The framework's founding model system is the
finite-contact / one-use event-floor program
([finite-contact-theory-public](https://github.com/Apsiape/finite-contact-theory-public),
doi:10.5281/zenodo.21253591), whose closure question this theory
absorbs and generalizes; the worked quantum model system is the
complexness-networks pair
([complexness-networks](https://github.com/Apsiape/complexness-networks),
doi:10.5281/zenodo.21907062;
[frame-bus](https://github.com/Apsiape/frame-bus),
doi:10.5281/zenodo.21911080).

## Contents

- `paper/receipt-theory.tex` (and compiled PDF) — the paper.
- `verify/floor-lab/` — the constrained-gluing laboratory:
  brute-force ground truth on randomly generated two- and
  three-region instances; the amalgamation-convention comparison;
  associativity and ledger-truncation tests; the budget-aware vs.
  budget-blind Bellman comparison and the 5-vs-0 gadget; and, for the
  producing-event regime, the walk characterisation of schedulability
  checked against exhaustive scheduling and the adversarial search for
  an over-accepting glue.
- `verify/referee/` — the round-2 referee scripts: the 2-crossed-
  module axiom check, the extensive-budget counterexample to the
  scale-composition equivalence, the cost-recursion counterexamples
  and monotone bootstrap, and the 200,000-trial directed-metric
  test of the dual normalization.
- `verify/run_all.py` and `verify/expected/` — the reproducibility
  gate. Every script is deterministic, its full output is pinned, and
  the runner compares byte for byte and exits nonzero on any drift.
- `source/` — the frozen internal baseline (Core 0.2.1-R2) from
  which the paper was drafted, shipped verbatim so the paper's
  provenance claims are auditable.

## Running the laboratories

Standard-library Python only, no dependencies. To check everything at
once, and to have a failure actually register as one:

```
python verify/run_all.py        # ~2 min; exits nonzero on any drift
```

Every script is deterministic (fixed seeds), so its full output is
pinned in `verify/expected/`. `run_all.py` runs each script, compares
its output byte for byte, prints a diff on any difference, and exits
nonzero. These are adversarial passes: a reported `FAIL` count inside
a script is a *finding*, not an error, which is exactly why the
findings are pinned — so that one changing in silence cannot pass for
a success. `run_task4.py` and `run_task6_soundness.py` additionally
pin their headline numbers inline as `BASELINE`. After a deliberate
change, refresh with `python verify/run_all.py --bless` and review the
diff before committing.

The individual scripts:

```
cd verify/floor-lab
python run_task1.py   # Agg convention vs ground truth
python run_task2.py   # associativity, 3 regions
python run_task3.py   # budget Bellman
python run_task4.py   # measurement / boundary classes
python run_task5_checks.py
python run_task6_soundness.py   # does producing-model gluing over-accept?
cd ../referee
python item1.py       # 2-crossed module axioms
python item2.py       # RG scale-composition counterexample
python item3.py; python item3b.py   # cost recursion
python item4.py       # dual normalization, 200k trials
```

## Citation

See `CITATION.cff`. Archived at Zenodo: doi:10.5281/zenodo.21911510 (concept, resolves to latest). Version DOIs: v1.0.2 doi:10.5281/zenodo.22741149; v1.0.1 doi:10.5281/zenodo.21911736. Cite the concept DOI unless you need to pin a version — v1.0.1 carries the superseded producing-event statistics recorded in the changelog below.

## License

Code (`verify/`) under the MIT License; paper text and the frozen
baseline under CC BY 4.0.

## Changelog

- **v1.0.2** (2026-09-13): corrects the schedulability instrument and
  everything downstream of it, after a review by Nidhal Mghirbi, who
  found the defect. `schedulable`
  decided existence of a firing order by greedy maximal firing, which
  is incomplete once events consume: with one token of a mark, firing
  `(a -> .)` before `(a -> a)` strands the second event while the
  reverse order succeeds, so the verdict depended on the order in
  which event indices happened to be scanned. It is now an exact
  memoized search that returns the firing order as a witness, with the
  greedy pass kept only as a one-sided fast path. Consequences: the
  producing-event statistic in the Producing-events boundary becomes
  975/8788 = 11.1% in 83/400 instances (was 762/7617 = 10.0% in
  81/400), and the claim that net-ledger gluing fails *both* necessity
  and sufficiency is withdrawn. The over-acceptances it rested on were
  artifacts of the incomplete scheduler; a new `run_task6_soundness.py`
  finds none in 16,000 instances across four stock/production regimes,
  including near-empty stock with 95% producing events. The net ledger
  read on its own is still unsound — two events `a -> b` and `b -> a`
  on empty stock have zero net usage and deadlock — but gluing never
  sees such a pair, because it composes only local settlements. The
  paper now proves that rather than measuring it: a walk
  characterisation of schedulability in the unit-token regime, itself
  cross-checked against exhaustive scheduling on 26,358 subsets in
  task 6, shows that local schedulability of both halves is exactly
  what supplies the token the ledger cannot see, so constrained gluing
  never over-accepts. Separately, the
  three-region generator now emits events owned by all three regions
  under `triple_overlap=True`; it previously created only shared
  *marks*, so the nerve's triple-intersection term was identically
  zero and the pairwise-vs-Möbius comparison could not see the term it
  exists to test. With the term live in 84 of 200 instances,
  pairwise-only gluing still reproduces ground truth exactly. Finally,
  no verifier could previously fail: none called `sys.exit`, so a
  violated check still exited 0. Every script's output is now pinned
  in `verify/expected/` and checked by `verify/run_all.py`, which
  exits nonzero on any drift. No other statement in the paper is
  affected.

- **v1.0.1** (2026-08-12): resolves the one obligation left open at
  first release. The general catalytic-restoration claim of the
  complexness atlas has been settled by scoping: the fully general
  decoupled-product form fails (explicit counterexamples, one
  rank-obstructed), the exact characterization is auxiliary-pair
  alignment plus pair-block disjointness, and the target-pair
  reference is exact unconditionally. The atlas section and
  abstract record the resolution; details and engines in
  complexness-networks v1.0.2 (doi:10.5281/zenodo.21911717). No
  other statement is affected.

- **v1.0.0** (2026-08-12): initial release. Drafted from the frozen
  internal baseline Core 0.2.1-R2 through three adversarial referee
  rounds (fidelity, citations, hostile blind review); the referee
  logs' substantive corrections are reported in the paper's
  provenance section.
