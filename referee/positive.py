"""Independent exact determinant check using the Bareiss algorithm."""
from collections import Counter
from pathlib import Path
from math import isqrt


def det(A):
    n=len(A)
    d=1
    sign=1
    for k in range(n-1):
        u=next((i for i in range(k,n) if A[i][k]),None)
        if u is None:return 0
        if u!=k:
            A[k],A[u]=A[u],A[k]
            sign=-sign
        for i in range(k+1,n):
            for j in range(k+1,n):
                A[i][j],r=divmod(A[k][k]*A[i][j]-A[k][j]*A[i][k],d)
                assert not r
        d=A[k][k]
    return sign*A[-1][-1]


def positive(n):
    rows=Path(f'../data/positive{n}.txt').read_text().splitlines()
    D=set()
    for r in rows:
        d,*M=map(int,r.split())
        assert len(M)==n-1 and all(0<=a<1<<(n-1) for a in M)
        A=[[1]*n]+[[1]+[1-2*((a>>j)&1) for j in range(n-1)] for a in M]
        assert d>0 and d not in D and abs(det(A))==d*(1<<(n-1))
        D.add(d)
    print("order",n,"positive values checked",len(D),"signed lower bound incl. zero",2*len(D)+1,"first missing",min(set(range(1,max(D)+2))-D),"maximum",max(D))
    return D


def overflow(n,t):
    cap=[4]
    for i in range(n):
        cap.append((cap[-1]*n+3)//4)
    M=0
    mx=0
    mid=0
    for k in range(n-1):
        scale=(8 if n==15 and 3<=k<=8 else 1)
        H=cap[k+1]
        rest=((cap[k+2]+scale-1)//scale)**(n-k-1)
        goal=(t*t//scale)*(H//scale)**(n-k-2)
        assert max(goal,rest)<1<<127
        assert 6*H*H<1<<63
        M=max(M,goal,rest)
        mx=max(mx,6*H*H)
        mid=max(mid,H*(2*H)+(2*H)**2)
    assert n**(n+1)<1<<63
    assert 4*(n+1)*n**(n-1)<1<<63
    assert cap[n]<1<<31
    assert t*t<1<<31
    assert n**n<1<<60
    if n<=14:assert cap[n-1]*n+3<1<<31
    print("order",n,"caps",cap[-2:],"bound product bits",M.bit_length(),"update abs <=",mx,"recovery abs <=",n**(n+1))


if __name__=='__main__':
    if not __debug__:raise RuntimeError("assertions required")
    for n,t in ((12,739),(14,6739),(15,21278)):
        overflow(n,t)
        positive(n)
