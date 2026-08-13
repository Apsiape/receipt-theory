import math
# Does MONOTONE + recursion(all V) really force convergence?  Push l large, slack small.
def viol(T,d,q,cC,Vmax,lmax):
    worst=None
    for l in range(2,lmax+1):
        L=l**d
        if L>Vmax//4: break
        for V in range(L,Vmax+1):
            rhs=math.ceil(V/L)*T(L)+cC*V/(l**q)
            gap=T(V)-rhs
            if worst is None or gap>worst[0]: worst=(gap,l,V)
    return worst

def Tosc(V):
    s=0.0
    for k in range(1,V+1): s+=0.45+0.15*math.sin(math.log(k+1)*3)
    return s
cache={}
def Tosc_c(V):
    if V not in cache: cache[V]=Tosc(V)
    return cache[V]
# precompute
vals=[0.0]
for k in range(1,60001): vals.append(vals[-1]+0.45+0.15*math.sin(math.log(k+1)*3))
T=lambda V: vals[V]
ts=[T(V)/V for V in range(1000,60001)]
print("oscillating monotone T: liminf=%.4f limsup=%.4f (lim does NOT exist)"%(min(ts),max(ts)))
w=viol(T,2,1,1.0,60000,240)
print("max recursion violation (cC=1,q=1,d=2, l up to 240):  gap=%.3f at l=%d V=%d -> %s"
      %(w[0],w[1],w[2],"RECURSION VIOLATED (so not a counterexample)" if w[0]>0 else "recursion holds"))

# and the repaired bootstrap on a well-behaved monotone example
T2=lambda V: 0.5*V+10*math.sqrt(V)
ts2=[T2(V)/V for V in range(10**5,10**6,10**4)]
print("monotone T=0.5V+10sqrt(V): t(V) range on [1e5,1e6] = %.5f..%.5f  -> lim = liminf = 0.5"%(min(ts2),max(ts2)))
