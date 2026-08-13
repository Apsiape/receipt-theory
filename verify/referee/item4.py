# ITEM 4: canonical witness normalization under a DIRECTED (quasi-)metric
import random, itertools
random.seed(7)
INF=float('inf')
def quasimetric(n):
    w=[[0.0 if i==j else random.choice([random.uniform(0.1,3.0),random.uniform(0.1,3.0),0.0])
        for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if w[i][k]+w[k][j]<w[i][j]: w[i][j]=w[i][k]+w[k][j]
    return w
def LC(f,d,n):
    best=0.0; inf_flag=False
    for x in range(n):
        for y in range(n):
            num=max(f[x]-f[y],0.0); den=d[x][y]
            if den==0.0:
                if num>0: inf_flag=True
            else: best=max(best,num/den)
    return INF if inf_flag else best

bad={k:0 for k in "i ii iii iv sym".split()}
trials=0
for t in range(200000):
    n=random.randint(2,5)
    d=quasimetric(n)
    f=[random.uniform(-5,5) for _ in range(n)]
    G=random.sample(range(n), random.randint(1,n))
    L=LC(f,d,n)
    s=max(f[g] for g in G)
    if L==INF or L==0.0: M=[0.0]*n           # declared conventions
    else: M=[(f[x]-s)/L for x in range(n)]
    trials+=1
    # (i) directed one-sided Lipschitz
    for x in range(n):
        for y in range(n):
            if M[x]-M[y] > d[x][y]+1e-9: bad["i"]+=1
    # (ii) sup over G_T of M = 0  (exact)
    if abs(max(M[g] for g in G) - 0.0) > 1e-9 and L not in (INF,0.0): bad["ii"]+=1
    # (iii) W_T(x)=M(x) <= S_T(x)=inf_{g} d(x,g)
    for x in range(n):
        S=min(d[x][g] for g in G)
        if M[x] > S+1e-9: bad["iii"]+=1
    # (iv) invariance under f -> a f + b, a>0
    a=random.uniform(0.01,50); b=random.uniform(-20,20)
    f2=[a*v+b for v in f]; L2=LC(f2,d,n); s2=max(f2[g] for g in G)
    M2=[0.0]*n if L2 in (INF,0.0) else [(f2[x]-s2)/L2 for x in range(n)]
    if any(abs(M[x]-M2[x])>1e-7 for x in range(n)): bad["iv"]+=1
    # sanity: is the REVERSED convention L=sup[f(x)-f(y)]_+/d(y,x) also OK for (i)?
    bestr=0.0; rinf=False
    for x in range(n):
        for y in range(n):
            num=max(f[x]-f[y],0.0); den=d[y][x]
            if den==0.0:
                if num>0: rinf=True
            else: bestr=max(bestr,num/den)
    Lr=INF if rinf else bestr
    Mr=[0.0]*n if Lr in (INF,0.0) else [(f[x]-s)/Lr for x in range(n)]
    for x in range(n):
        for y in range(n):
            if Mr[x]-Mr[y] > d[x][y]+1e-9: bad["sym"]+=1; break
        else: continue
        break
print("trials",trials,"violations:",bad)
