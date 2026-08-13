# ITEM 3: cost recursion  T(V) <= ceil(V/l^d) T(l^d) + cC V/l^q + o(V)
import math
def audit(T, d, q=1, cC=1.0, Vmax=4000, lmax=14, tileable_only=False, label=""):
    ok=True; bad=None
    for l in range(1,lmax+1):
        L=l**d
        for V in range(L, Vmax+1):
            if tileable_only and V % L: continue
            n = V//L if tileable_only else math.ceil(V/L)
            rhs = n*T(L) + cC*V/(l**q) + 0.0   # o(V) slack set to 0 (conservative)
            if T(V) > rhs + 1e-9:
                ok=False; bad=(l,V,T(V),rhs); break
        if not ok: break
    ts=[T(V)/V for V in range(2,Vmax+1)]
    tail=ts[len(ts)//2:]
    print(f"{label}: recursion holds={ok}{'' if ok else ' viol='+str(bad)}  "
          f"liminf~{min(tail):.4f} limsup~{max(tail):.4f}  lim exists={abs(max(tail)-min(tail))<1e-9}")

# (A) d=1, recursion only on TILEABLE V: parity counterexample
audit(lambda V: 0.0 if V%2==0 else float(V), d=1, tileable_only=True,
      label="A d=1 tileable-only, T=0 on evens/V on odds")
# (B) d=2, recursion for ALL V (ceiling convention): perfect-square counterexample
issq=lambda V: int(math.isqrt(V))**2==V
audit(lambda V: float(V) if issq(V) else 0.0, d=2, tileable_only=False,
      label="B d=2 all-V ceiling, T=V on perfect squares / 0 else")
# (C) same as B but MONOTONE T -> repaired theorem should give lim = liminf
audit(lambda V: 0.5*V + 10*math.sqrt(V), d=2, tileable_only=False,
      label="C d=2 all-V, monotone T=0.5V+10*sqrt(V)")
# (D) monotone but with a genuinely oscillating density: can lim fail under monotonicity?
def Tosc(V):
    # nondecreasing, density oscillates between 0.3 and 0.6 on log scale
    s=0.0
    for k in range(1,V+1):
        s += 0.45+0.15*math.sin(math.log(k+1)*3)
    return s
audit(Tosc, d=2, tileable_only=False, Vmax=1200, lmax=9,
      label="D d=2 monotone, oscillating marginal density")
