"""Test sign Gram matrices by all possible first-coordinate-positive columns."""
from collections import Counter
from itertools import combinations
from math import isqrt
from pathlib import Path
import sys

def decode(word,n):
    G=[[n*(i==j) for j in range(n)] for i in range(n)]
    for c,(i,j) in zip(word,combinations(range(n),2),strict=True):
        G[i][j]=G[j][i]=2*(ord(c)-ord("K"))
    return G

def adjoint(A):
    n=len(A)
    W=[row[:]+[int(i==j) for j in range(n)] for i,row in enumerate(A)]
    d=1
    for i in range(n):
        p=W[i][i]; assert p>0
        for k in range(n):
            if k==i:continue
            a=W[k][i]
            for j in range(i+1,2*n):
                W[k][j],r=divmod(p*W[k][j]-a*W[i][j],d)
                assert r==0
            W[k][i]=0
        d=p
    L=[r[n:] for r in W]
    assert all(sum(x*y for x,y in zip(v,w,strict=True))==d*(i==j)
               for i,v in enumerate(A) for j,w in enumerate(zip(*L)))
    return d,L

def columns(L,d):
    """Enumerate x_0=+1 by a Gray walk with exact quadratic updates."""
    n=len(L)
    x=[1]*n
    y=[sum(r) for r in L]
    f=sum(y)
    if f==d:yield tuple(x),tuple(y)
    for i in range(1,1<<(n-1)):
        j=(i&-i).bit_length()
        t=-2*x[j]
        f+=2*t*y[j]+4*L[j][j]
        x[j]=-x[j]
        y=[a+t*b for a,b in zip(y,L[j],strict=True)]
        if f==d:yield tuple(x),tuple(y)

def factor(G,r):
    n=len(G)
    d,L=adjoint(G)
    assert d==r*r*4**(n-1)
    V=list(columns(L,d))
    if len(V)<n:return len(V),None
    E=[set() for _ in V]
    for i,(x,y) in enumerate(V):
        for j,(u,v) in enumerate(V[:i]):
            if sum(a*b for a,b in zip(x,v,strict=True))==0:E[j].add(i)
    def find(S,k):
        if k==0:return []
        for i in sorted(S):
            T=S&E[i]
            if len(T)<k-1:continue
            W=find(T,k-1)
            if W is not None:return [i]+W
    W=find(set(range(len(V))),n)
    if W is None:return len(V),None
    H=list(zip(*(V[i][0] for i in W)))
    assert [[sum(a*b for a,b in zip(v,w,strict=True)) for w in H] for v in H]==G
    A=[sum((b!=v[0])<<j for j,b in enumerate(v[1:])) for v in H[1:]]
    return len(V),A

def main(n,controls,grams):
    dets={int(x.split()[0]) for x in Path(controls).read_text().splitlines()}
    left=Counter()
    totals=Counter()
    seen=Counter()
    maxim={}
    hist=Counter()
    for f in grams:
        for s in Path(f).read_text().splitlines():
            val,w=s.split()
            r=int(val)
            totals[r]+=1
            if r in dets:continue
            left[r]+=1
            c,A=factor(decode(w,n),r)
            hist[c]+=1
            maxim[r]=max(maxim.get(r,0),c)
            if A is not None:
                seen[r]+=1
                if seen[r]==1:print("new",r,*A,flush=True)
    print("scanned",sum(totals.values()),"square leaves over",len(totals),"levels")
    print("tested",sum(left.values()),"hard leaves over",len(left),"levels")
    print("normalized determinant, leaves, largest candidate set, factorable")
    for r in sorted(left):print(r,left[r],maxim[r],seen[r])
    print("histogram",sorted(hist.items()))
    print("total positive levels",len(dets|seen.keys()))

if __name__=="__main__":
    if not __debug__:raise RuntimeError("enable assertions")
    main(int(sys.argv[1]),sys.argv[2],sys.argv[3:])
