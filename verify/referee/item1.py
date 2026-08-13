# ITEM 1: exhaustive 2-crossed module axiom check
# Complex L --d2--> M --d1--> N,  L=M=Z2 (additive), N=trivial(0)
# all actions trivial, d2=0, d1=0, Peiffer lifting {m,m'} = m*m' in F2
import itertools

Z2 = [0,1]
def d2(l): return 0          # L -> M
def d1(m): return 0          # M -> N (trivial group, single elt 0)
def act_N_on_L(n,l): return l   # N trivial
def act_N_on_M(n,m): return m
def act_M_on_L(m,l): return act_N_on_L(d1(m), l)   # M acts on L through d1
def pf(m,mp): return (m*mp) % 2                    # Peiffer lifting
# group ops (all Z2 additive; N trivial)
def Mmul(a,b): return (a+b)%2
def Minv(a): return (-a)%2
def Lmul(a,b): return (a+b)%2
def Linv(a): return (-a)%2
def Ncomm(a,b): return 0

fails=[]
def chk(name, cond, data):
    if not cond: fails.append((name,data))

# d1.d2 = 1
for l in Z2: chk("complex d1d2=1", d1(d2(l))==0, l)
# d2 M-equivariance: d2(^m l) = m d2(l) m^-1
for m in Z2:
  for l in Z2:
    chk("d2 M-equiv", d2(act_M_on_L(m,l))==Mmul(Mmul(m,d2(l)),Minv(m)), (m,l))
# N-equivariance of {,}  (N trivial -> vacuous but check)
for n in [0]:
  for m,mp in itertools.product(Z2,Z2):
    chk("N-equiv of {,}", act_N_on_L(n,pf(m,mp))==pf(act_N_on_M(n,m),act_N_on_M(n,mp)), (n,m,mp))

# 2CM1: d2{m,m'} = <m,m'> := m m' m^-1 (^{d1 m} m')^-1
for m,mp in itertools.product(Z2,Z2):
    peiffer = Mmul(Mmul(Mmul(m,mp),Minv(m)), Minv(act_N_on_M(d1(m),mp)))
    chk("2CM1", d2(pf(m,mp))==peiffer, (m,mp))

# 2CM2: {d2 l, d2 l'} = [l,l'] = l l' l^-1 l'^-1     (both orderings checked)
for l,lp in itertools.product(Z2,Z2):
    comm = Lmul(Lmul(Lmul(l,lp),Linv(l)),Linv(lp))
    chk("2CM2 (l,l')", pf(d2(l),d2(lp))==comm, (l,lp))
    chk("2CM2 (l',l)", pf(d2(lp),d2(l))==comm, (l,lp))

# 2CM3: {m m', m''} = ^{d1 m}{m',m''} . {m, m' m'' m'^-1}
for m,mp,mpp in itertools.product(Z2,Z2,Z2):
    lhs = pf(Mmul(m,mp), mpp)
    rhs = Lmul(act_N_on_L(d1(m), pf(mp,mpp)), pf(m, Mmul(Mmul(mp,mpp),Minv(mp))))
    chk("2CM3", lhs==rhs, (m,mp,mpp))

# 2CM4: {m, m' m''} = {m, m'} . ^{m m' m^-1}{m, m''}   (M acts on L via d1)
for m,mp,mpp in itertools.product(Z2,Z2,Z2):
    lhs = pf(m, Mmul(mp,mpp))
    rhs = Lmul(pf(m,mp), act_M_on_L(Mmul(Mmul(m,mp),Minv(m)), pf(m,mpp)))
    chk("2CM4", lhs==rhs, (m,mp,mpp))

# 2CM5: {d2 l, m} . {m, d2 l} = l^-1 . ^{d1 m} l     (both orderings)
for l,m in itertools.product(Z2,Z2):
    lhs = Lmul(pf(d2(l),m), pf(m,d2(l)))
    rhs = Lmul(Linv(l), act_M_on_L(m,l))
    chk("2CM5", lhs==rhs, (l,m))

# BILINEARITY (the substantive axiom content, actions trivial)
for m,mp,mpp in itertools.product(Z2,Z2,Z2):
    chk("bilin-left",  pf(Mmul(m,mp),mpp)==Lmul(pf(m,mpp),pf(mp,mpp)), (m,mp,mpp))
    chk("bilin-right", pf(m,Mmul(mp,mpp))==Lmul(pf(m,mp),pf(m,mpp)), (m,mp,mpp))

print("2-crossed module axiom check FAILURES:", fails if fails else "NONE")

# homotopy groups
ker_d2 = [l for l in Z2 if d2(l)==0]
im_d2  = sorted(set(d2(l) for l in Z2))
ker_d1 = [m for m in Z2 if d1(m)==0]
print("pi_3 = ker d2 =", ker_d2, "-> order", len(ker_d2))
print("pi_2 = ker d1 / im d2 :", len(ker_d1), "/", len(im_d2), "-> order", len(ker_d1)//len(im_d2))
print("pi_1 = N / im d1 -> order 1 (N trivial)")

# Whitehead quadratic map omega(m) = {m,m}, and its polarization
omega = {m: pf(m,m) for m in Z2}
print("omega:", omega)
pol = {(m,mp): (pf(m,mp)+pf(mp,m))%2 for m in Z2 for mp in Z2}
print("polarization b(m,m')={m,m'}+{m',m}:", pol)
print("omega quadratic-law check omega(m+m')=omega(m)+omega(m')+b(m,m'):",
      all(omega[(m+mp)%2]==(omega[m]+omega[mp]+pol[(m,mp)])%2 for m in Z2 for mp in Z2))
print("omega(1 tensor 1) = {1,1} =", pf(1,1))
