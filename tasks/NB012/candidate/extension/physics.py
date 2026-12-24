from math import sqrt,isfinite
S,b,g=16.16512896,10.9728,9.80665
def valid(*x):
    if not all(map(isfinite,x)): raise ValueError(x)
def positive(*x):
    valid(*x)
    if min(x)<=0: raise ValueError(x)
def polar_power(m,q,V,a,k,j=0):
    positive(m,q,V)
    valid(a,k,j)
    return q*V*S*a+j*m*g*V+k*(m*g)**2*V/(q*S)
def mass_increment(m,d,Pi,J=0):
    positive(m,m+d)
    valid(Pi,J)
    u=d/m
    return (2*Pi+J)*u+Pi*u*u
def secant_compare(m,d,Pi,cost,F):
    positive(m,d,F,Pi)
    valid(cost)
    M=mass_increment(m,d,Pi)
    K=2*Pi/m
    N,L=cost/d,M/d
    return dict(K=K,Mlin=K*d,M=M,Ksec=L,N=N,Nstar=m*N/F,Lstar=m*L/F,
                residual=N-L,pct=100*(N-L)/L)
def charges(q,V,n,h,aux,E,f,p=.75,y=.55,T=0,U=0,shaft=0):
    positive(q,V,p,y)
    if max(p,y)>1: raise ValueError()
    valid(n,h,aux,E,f,T,U,shaft)
    bus=h+aux+E*f/3600
    return dict(surface=q*V*S*1e-4*n,electric=bus*p/y,tracking=T,other=U+p*shaft)
def balance(F,G,items,embedded=()):
    positive(F)
    valid(G)
    seen=set(embedded)
    C=0
    for key,value in items:
        if key in seen: raise ValueError(key)
        seen.add(key)
        valid(value)
        C+=value
    return G-C,G/F,C/F
def safe_ratio(G,C,complete=True,lower=None):
    if not complete or not isfinite(C) or C<=0 or (lower is not None and not lower>0): return None
    valid(G)
    return G/C
def inverse_cap(m,H,l,B):
    positive(m)
    valid(H,l,B)
    if l<0: raise ValueError()
    empty=(None,None,'empty')
    if l==0:
        if B<0: return max(0,m*H/B),None,'lower only'
        if H<0: return empty
        return (0,m*H/B,'finite') if B else (0,None,'unbounded')
    D=B*B+4*l*H
    if D<0 or (B>=0 and H<0): return empty
    if B<0:
        return max(0,2*m*H/(B-sqrt(D))),m*(-B+sqrt(D))/(2*l),'interval'
    return 0,(2*m*H/(B+sqrt(D)) if H else 0),'finite'
def keyed(df,key,n=None):
    if df.duplicated(key).any() or df[key].isna().any().any() or (n and len(df)!=n): raise ValueError(key)
def comparator(x,y):
    if x!=y: raise ValueError((x,y))

