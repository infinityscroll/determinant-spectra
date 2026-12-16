"""Compare two odd-order Gram streams up to simultaneous row and column permutation."""
import argparse
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path

def decode(word,order):
    g=[[0]*order for _ in range(order)]
    for (i,j),c in zip(combinations(range(order),2),word,strict=True):
        v=(ord(c)-75)*2-1
        assert -order<v<order and v%4==3
        g[i][j]=g[j][i]=v
    return tuple(tuple(r) for r in g)

def structure(g):
    n=len(g)
    colors=(0,)*n
    previous=1
    # These are invariants only. A positive comparison always checks every entry.
    while True:
        signatures=[(colors[i],tuple(sorted(zip(row,colors,strict=True)))) for i,row in enumerate(g)]
        codes={s:i for i,s in enumerate(sorted(set(signatures)))}
        next_colors=tuple(codes[s] for s in signatures)
        if len(codes)==previous:
            return tuple(sorted(signatures)),next_colors
        colors=next_colors
        previous=len(codes)

def isomorphic(g,c,h,d):
    n=len(g)
    if g==h:return True
    cells=defaultdict(list)
    for j,col in enumerate(d):cells[col].append(j)
    remaining=[(i,cells[col]) for i,col in enumerate(c)]
    perm=[-1]*n
    def visit(todo):
        if not todo:
            assert sorted(perm)==list(range(n))
            assert all(g[i][j]==h[perm[i]][perm[j]] for i in range(n) for j in range(n))
            return True
        pos=min(range(len(todo)),key=lambda i:len(todo[i][1]))
        i,options=todo[pos]
        rest=todo[:pos]+todo[pos+1:]
        for j in options:
            narrowed=[]
            for u,choices in rest:
                ok=[v for v in choices if v!=j and g[u][i]==h[v][j]]
                if not ok:break
                narrowed.append((u,ok))
            else:
                perm[i]=j
                if visit(narrowed):return True
        return False
    return visit(remaining)

def compare(order,left,right):
    classes=defaultdict(list)
    covered=set()
    bylevel=Counter()
    totals=[]
    for side,files in enumerate((left,right)):
        counter=Counter()
        for path in files:
            for s in path.read_text().splitlines():
                level,word=s.split()
                level=int(level)
                counter[level]+=1
                g=decode(word,order)
                signature,c=structure(g)
                key=(level,signature)
                bucket=classes[key]
                for idx,(h,d) in enumerate(bucket):
                    if isomorphic(g,c,h,d):break
                else:
                    if side:raise ValueError(f'No permutation match in first stream for {level} {word}')
                    idx=len(bucket)
                    bucket.append((g,c))
                    bylevel[level]+=1
                if side:covered.add((key,idx))
        totals.append(counter)
    lost=[key[0] for key,items in classes.items() for j in range(len(items)) if (key,j) not in covered]
    if lost:raise ValueError(f'First stream has unmatched classes at {sorted(set(lost))}')
    assert totals[0].keys()==totals[1].keys()==bylevel.keys()
    print(f'order {order}, {totals[0].total()} and {totals[1].total()} records, {len(bylevel)} levels')
    print(f'{bylevel.total()} classes represented in both streams, compared entry by entry after permutation')
    print('magnitude primary alternative classes')
    for k in sorted(bylevel):
        print(k,totals[0][k],totals[1][k],bylevel[k])

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('order',type=int,choices=[11,15])
    p.add_argument('main',type=Path)
    p.add_argument('other',nargs='+',type=Path)
    a=p.parse_args()
    compare(a.order,[a.main],a.other)
