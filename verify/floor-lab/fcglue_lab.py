"""
fcglue_lab.py -- computational laboratory for resource-constrained descent
on the one-use event floor (CORE 0.2.1 A3/A4 + 5.1 Q-COST).

Objects
-------
Instance:
  marks   : list of mark ids 0..M-1  (each is ONE-USE: global cap 1)
  events  : list of Event(consume:frozenset[int], cost:int)
  regions : list of Region(marks:frozenset, events:frozenset[int], clauses:list[frozenset[int]])

A settlement of a region R (or of a union of regions) is a set w of event
indices drawn from that region such that
  (a) every mark is consumed at most once by w   [one-use / affine ledger]
  (b) every clause of R is hit (>=1 firing event).  A singleton clause == "this
      target event must fire" (the task's stated goal form).

nu(w)[m] = #{e in w : m in consume(e)}  -- the A3 ledger value in N^M.

Gluing conventions tested (all are candidate Agg maps, cap B = (1,...,1)):
  OLD  : ordinary fiber product -- pairs agreeing on the interface, no ledger.
  A    : partitional -- each mark charged to exactly ONE region's ledger
         (shared marks charged to the LOWER-indexed region), then sum <= 1.
  B    : inclusion-exclusion -- nu_1 + nu_2 - nu_S(w|_S) <= 1.
  BLOC : inclusion-exclusion but the cap is only ENFORCED on marks the modeler
         DECLARED shared (foil, used for the locality/associativity test).
  MOB  : full Moebius/nerve inclusion-exclusion for k regions:
         sum_i nu_i - sum_{i<j} nu_ij + sum_{i<j<k} nu_ijk - ... <= 1.
  PAIR : local feasibility + agreement + convention B on EVERY PAIR only
         (no genuine triple term).  Distinguishing PAIR from MOB requires
         instances carrying an event owned by all k regions, which the
         generator emits only under triple_overlap=True.
"""
from __future__ import annotations
import itertools, random
from dataclasses import dataclass
from typing import List, FrozenSet, Dict, Tuple, Optional

INF = float("inf")


@dataclass(frozen=True)
class Event:
    consume: FrozenSet[int]
    cost: int = 0


@dataclass(frozen=True)
class Region:
    marks: FrozenSet[int]
    events: FrozenSet[int]
    clauses: Tuple[FrozenSet[int], ...]


@dataclass
class Instance:
    n_marks: int
    events: List[Event]
    regions: List[Region]

    # ---- ledger ----
    def nu(self, w) -> Tuple[int, ...]:
        v = [0] * self.n_marks
        for e in w:
            for m in self.events[e].consume:
                v[m] += 1
        return tuple(v)

    def cost(self, w) -> int:
        return sum(self.events[e].cost for e in w)

    # ---- settlement enumeration ----
    def local_settlements(self, r: int) -> List[FrozenSet[int]]:
        return self._settlements(sorted(self.regions[r].events),
                                 self.regions[r].clauses)

    def union_settlements(self, rs=None) -> List[FrozenSet[int]]:
        """Ground truth on the union region: feasible on ALL marks jointly and
        satisfying the union of all clauses."""
        if rs is None:
            rs = range(len(self.regions))
        ev, cl = set(), []
        for r in rs:
            ev |= set(self.regions[r].events)
            cl.extend(self.regions[r].clauses)
        return self._settlements(sorted(ev), tuple(cl))

    def _settlements(self, ev: List[int], clauses) -> List[FrozenSet[int]]:
        out = []
        n = len(ev)
        for bits in range(1 << n):
            w = [ev[i] for i in range(n) if bits >> i & 1]
            used = 0
            ok = True
            for e in w:                       # (a) one-use
                c = 0
                for m in self.events[e].consume:
                    c |= 1 << m
                if used & c:
                    ok = False
                    break
                used |= c
            if not ok:
                continue
            ws = set(w)
            if all(ws & set(cl) for cl in clauses):   # (b) goal
                out.append(frozenset(w))
        return out


# ------------------------------------------------------------------ gluing --
def interface(inst: Instance, ra, rb) -> FrozenSet[int]:
    """ACTUAL shared event set of two (index-sets of) regions."""
    return frozenset(ra) & frozenset(rb)


def glue_pair(inst: Instance, W1, E1, W2, E2, mode: str,
              declared_shared_events: Optional[FrozenSet[int]] = None,
              declared_shared_marks: Optional[FrozenSet[int]] = None):
    """Glue two settlement families.  W_i are lists of settlements over event
    sets E_i.  Returns the list of glued global settlements (as frozensets)."""
    ES = declared_shared_events if declared_shared_events is not None \
        else (frozenset(E1) & frozenset(E2))
    # index side 2 by its interface trace
    idx: Dict[FrozenSet[int], List[FrozenSet[int]]] = {}
    for w2 in W2:
        idx.setdefault(frozenset(w2) & ES, []).append(w2)
    out = []
    for w1 in W1:
        for w2 in idx.get(frozenset(w1) & ES, ()):
            wS = frozenset(w1) & ES
            if mode == "OLD":
                out.append(frozenset(w1) | frozenset(w2))
                continue
            n1, n2, nS = inst.nu(w1), inst.nu(w2), inst.nu(wS)
            if mode == "A":
                # partitional: shared marks charged only to side 1's ledger
                shared_marks = declared_shared_marks
                if shared_marks is None:
                    shared_marks = _marks_of(inst, E1) & _marks_of(inst, E2)
                ok = True
                for m in range(inst.n_marks):
                    a = n1[m]
                    b = 0 if m in shared_marks else n2[m]
                    if a + b > 1:
                        ok = False
                        break
            elif mode == "B":
                ok = all(n1[m] + n2[m] - nS[m] <= 1 for m in range(inst.n_marks))
            elif mode == "BLOC":
                sm = declared_shared_marks
                if sm is None:
                    sm = _marks_of(inst, E1) & _marks_of(inst, E2)
                ok = all(n1[m] + n2[m] - nS[m] <= 1 for m in sm)
            else:
                raise ValueError(mode)
            if ok:
                out.append(frozenset(w1) | frozenset(w2))
    return out


def _marks_of(inst: Instance, ev) -> FrozenSet[int]:
    s = set()
    for e in ev:
        s |= inst.events[e].consume
    return frozenset(s)


def glue_moebius(inst: Instance, families, evsets):
    """k-region full nerve inclusion-exclusion in one shot."""
    k = len(families)
    out = []
    for combo in itertools.product(*families):
        # agreement on every pairwise interface
        ok = True
        for i in range(k):
            for j in range(i + 1, k):
                ES = frozenset(evsets[i]) & frozenset(evsets[j])
                if (frozenset(combo[i]) & ES) != (frozenset(combo[j]) & ES):
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        tot = [0] * inst.n_marks
        for r in range(1, k + 1):
            sgn = (-1) ** (r + 1)
            for sub in itertools.combinations(range(k), r):
                ES = frozenset(evsets[sub[0]])
                for t in sub[1:]:
                    ES &= frozenset(evsets[t])
                w = frozenset(combo[sub[0]]) & ES
                nu = inst.nu(w)
                for m in range(inst.n_marks):
                    tot[m] += sgn * nu[m]
        if all(t <= 1 for t in tot):
            out.append(frozenset().union(*[frozenset(c) for c in combo]))
    return out


def glue_pairwise_only(inst: Instance, families, evsets):
    """agreement + convention B on every PAIR; no triple term."""
    k = len(families)
    out = []
    for combo in itertools.product(*families):
        ok = True
        for i in range(k):
            for j in range(i + 1, k):
                ES = frozenset(evsets[i]) & frozenset(evsets[j])
                wi, wj = frozenset(combo[i]), frozenset(combo[j])
                if (wi & ES) != (wj & ES):
                    ok = False
                    break
                ni, nj, nS = inst.nu(wi), inst.nu(wj), inst.nu(wi & ES)
                if any(ni[m] + nj[m] - nS[m] > 1 for m in range(inst.n_marks)):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(frozenset().union(*[frozenset(c) for c in combo]))
    return out


# --------------------------------------------------------------- generator --
def gen_instance(rng: random.Random, n_regions=2, force_line=False,
                 triple_overlap=False, allow_1_3_marks=True):
    n_marks = rng.randint(6, 10)
    n_events = rng.randint(6, 12)
    marks = list(range(n_marks))
    rng.shuffle(marks)

    if n_regions == 2:
        s = rng.randint(1, min(3, n_marks - 2))
        MS = set(marks[:s])
        rest = marks[s:]
        M1o, M2o = set(), set()
        for m in rest:
            (M1o if rng.random() < .5 else M2o).add(m)
        if not M1o:
            M1o.add(rest[0]); M2o.discard(rest[0])
        if not M2o:
            M2o.add(rest[-1]); M1o.discard(rest[-1])
        Ms = [M1o | MS, M2o | MS]
    else:
        # 3 regions in a LINE: S12, S23 declared; optionally a hidden M1&M3 mark
        s12 = set(marks[:rng.randint(1, 2)])
        s23 = set(marks[len(s12):len(s12) + rng.randint(1, 2)])
        used = len(s12) + len(s23)
        s13 = set()
        if allow_1_3_marks and rng.random() < .5 and used < n_marks - 3:
            s13 = {marks[used]}
            used += 1
        s123 = set()
        if triple_overlap and used < n_marks - 3:
            s123 = {marks[used]}
            used += 1
        rest = marks[used:]
        own = [set(), set(), set()]
        for m in rest:
            own[rng.randrange(3)].add(m)
        Ms = [own[0] | s12 | s13 | s123,
              own[1] | s12 | s23 | s123,
              own[2] | s23 | s13 | s123]

    k = len(Ms)
    events: List[Event] = []
    ev_owner: List[Tuple[int, ...]] = []
    for _ in range(n_events):
        r = rng.random()
        triple_common = set()
        if triple_overlap and k >= 3:
            triple_common = set(Ms[0])
            for t in range(1, k):
                triple_common &= Ms[t]
        if triple_common and r < .15:    # event owned by ALL k regions
            owners = tuple(range(k))     # exercises the nerve's k-fold term
            pool = sorted(triple_common)
        elif r < .25:                    # shared event: lives in >=2 regions
            i, j = rng.sample(range(k), 2)
            common = Ms[i] & Ms[j]
            if not common:
                i = rng.randrange(k); j = i
                common = Ms[i]
                owners = (i,)
            else:
                owners = (i, j)
            pool = sorted(common)
        else:
            i = rng.randrange(k)
            owners = (i,)
            pool = sorted(Ms[i])
        sz = rng.randint(1, min(3, len(pool)))
        cons = frozenset(rng.sample(pool, sz))
        # keep declaration consistent: an event's region set must contain every
        # region whose mark-set it is inside is NOT required; owners is declared.
        events.append(Event(cons, rng.randint(0, 9)))
        ev_owner.append(owners)

    # guarantee every region owns at least one event (reassign the first few)
    for r in range(k):
        if not any(r in ow for ow in ev_owner):
            idx = r % n_events
            pool = sorted(Ms[r])
            sz = rng.randint(1, min(3, len(pool)))
            events[idx] = Event(frozenset(rng.sample(pool, sz)),
                                events[idx].cost)
            ev_owner[idx] = (r,)

    Es = [set() for _ in range(k)]
    for idx, ow in enumerate(ev_owner):
        for r in ow:
            Es[r].add(idx)

    # goals: 2-4 target events, each a singleton clause assigned to its regions
    ngoal = rng.randint(2, 4)
    targets = rng.sample(range(n_events), min(ngoal, n_events))
    clauses = [[] for _ in range(k)]
    for t in targets:
        for r in ev_owner[t]:
            clauses[r].append(frozenset({t}))

    regions = [Region(frozenset(Ms[r]), frozenset(Es[r]), tuple(clauses[r]))
               for r in range(k)]
    return Instance(n_marks, events, regions)
