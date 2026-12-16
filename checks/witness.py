"""Read the positive tables. Check every matrix by modular Gaussian elimination."""
from math import isqrt
from pathlib import Path
import sys

def detmod(a,q):
    n=len(a)
    A=[row.copy() for row in a]
    det=1
    for i in range(n):
        k=next((j for j in range(i,n) if A[j][i]%q),None)
        if k is None:return 0
        if k!=i:
            A[k],A[i]=A[i],A[k]
            det=-det
        v=A[i][i]%q
        det=det*v%q
        inv=pow(v,-1,q)
        for j in range(i+1,n):
            if not A[j][i]:continue
            scale=A[j][i]*inv%q
            A[j][i:]=[(x-scale*y)%q for x,y in zip(A[j][i:],A[i][i:],strict=True)]
    return det

def decode(w,n):
    assert len(w)==n and all(0<=a<1<<n for a in w)
    return [[(r>>j)&1 for j in range(n)] for r in w]

def check(n,path):
    q=1000000007
    assert all(q%t for t in range(2,isqrt(q)+1))
    b=isqrt(n**n)//(1<<(n-1))
    assert 2*b<q
    seen=set()
    for line in Path(path).read_text().splitlines():
        det,*w=map(int,line.split())
        assert 1<=det<=b and det not in seen
        A=decode(w,n-1)
        v=detmod(A,q)
        assert min(v,q-v)==det
        seen.add(det)
    gap=min(set(range(1,b+2))-seen)
    print(f"order {n}: {len(seen)} positive controls, maximum {max(seen)}, first unrepresented {gap}")
    return seen

if __name__=="__main__":
    if not __debug__:raise RuntimeError("enable assertions")
    for n,t,count,m in [(12,739,811,1458),(14,6739,7182,9477),(15,21278,22267,25515)]:
        S=check(n, f"data/positive{n}.txt")
        assert (len(S),max(S))==(count,m) and set(range(1,t))<=S and t not in S
