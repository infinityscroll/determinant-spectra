"""Read a binary determinant from the tables. Check witnesses by exact elimination."""
import argparse
from pathlib import Path
from math import isqrt
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'referee'))
from positive import det

def ranges(values):
    intervals=[]
    for t in sorted(values):
        if intervals and t==intervals[-1][1]+1:
            intervals[-1][1]=t
        else:
            intervals.append([t,t])
    return ', '.join(str(u) if u==v else f'{u}..{v}' for u,v in intervals)

def data(order):
    records={}
    n=order+1
    for row in (ROOT/f'data/positive{n}.txt').read_text().splitlines():
        t,*masks=map(int,row.split())
        assert t>0 and t not in records and len(masks)==order
        assert all(0<=m<1<<order for m in masks)
        records[t]=masks
    records[0]=[0]*order
    return records

def find(order,target,show=True):
    """Return a binary matrix with exactly the requested signed determinant if present."""
    n=order+1
    table=data(order)
    a=abs(target)
    if a in table:
        M=[[(w>>j)&1 for j in range(order)] for w in table[a]]
        value=det([row[:] for row in M])
        assert abs(value)==a
        if value!=target: M[0],M[1]=M[1],M[0]
        assert det([row[:] for row in M])==target
        if show:
            print(f'Binary order {order}, exact signed determinant {target}.')
            for row in M:print(''.join(map(str,row)))
        return M
    limit=isqrt(n**n)//(1<<(n-1))
    if not show:return None
    print(f'Binary order {order}, signed determinant {target} is absent.')
    if a>limit:
        print(f'The bordered Hadamard bound is {limit}.')
        return None
    cand=0
    for f in sorted((ROOT/'transcript').glob(f'{n}-*.log')):
        for line in f.read_text().splitlines()[1:-1]:
            value,count=map(int,line.split())
            if value==a:cand+=count
    print(f'Sign order {n}, normalized magnitude {a}.')
    print(f'The saved square search has {cand} candidate records.')
    if cand:
        lines=(ROOT/f'transcript/{n}.audit').read_text().splitlines()
        audit=[tuple(map(int,r.split())) for r in lines if r.startswith(str(a)+' ')]
        assert len(audit)==1
        mag,examined,best,hits=audit[0]
        assert mag==a and cand==examined and hits==0
        print(f'Most eligible sign columns in one record: {best}.')
        print(f'Required mutually compatible columns: {n}. Successful factorizations: {hits}.')
    print('This negative result relies on the completeness of the search. See PROOF.md and replay.sh.')
    return None

if __name__=='__main__':
    if not __debug__: raise SystemExit('Enable assertions.')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('order',type=int,choices=(11,13,14),help='binary matrix order')
    act=cli.add_mutually_exclusive_group(required=True)
    act.add_argument('--value','-v',type=int,help='signed determinant to look up')
    act.add_argument('--list',action='store_true',help='display the absolute spectrum in disjoint integer intervals')
    args=cli.parse_args()
    if args.list: print(ranges(data(args.order)))
    else: find(args.order,args.value)
