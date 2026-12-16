"""Consolidate a Gram search and cross-check its value-by-value residuals."""
from pathlib import Path
from collections import Counter
import sys

def table(n,base):
    threshold={12:739,14:6739,15:21278}[n]
    V={int(row.split()[0]) for row in Path(f'data/positive{n}.txt').read_text().splitlines()}
    assert threshold not in V and all(t in V for t in range(1,threshold))
    counts=Counter()
    prefixes=[0]*n
    for cut in range(1 if n%2 else n//2+1):
        header,*rows,total=(base/f'{n}-{cut}.log').read_text().splitlines()
        assert header.startswith(f'n={n} cut={cut} threshold={threshold} prefixes ')
        visits=list(map(int,header.split()[4:]))
        assert len(visits)==n and visits[0]==1
        prefixes=[a+b for a,b in zip(prefixes,visits,strict=True)]
        singles=0
        for row in rows:
            r,nr=map(int,row.split())
            assert r>=threshold and nr>0
            counts[r]+=nr
            singles+=nr
        assert total==f'square {singles}' and singles<=visits[-1]
    residual=Counter({r:c for r,c in counts.items() if r not in V})
    actual=Counter()
    for row in (base/f'{n}.grams').read_text().splitlines():
        r,s=row.split()
        assert len(s)==n*(n-1)//2
        actual[int(r)]+=1
    assert residual==actual
    audit=(base/f'{n}.audit').read_text().splitlines()
    assert audit[0].startswith(f'tested {sum(actual.values())} at {len(actual)} values. clique calls ')
    fails=Counter()
    for row in audit[1:]:
        if row.startswith('columns '):continue
        r,nr,m,f=map(int,row.split())
        assert f==0 and 0<=m<=2**(n-1)
        fails[r]+=nr
    assert fails==actual
    print(f'n={n} binary order {n-1}, positive {len(V)}, first gap {threshold}, maximum {max(V)}')
    print(f'  visited {prefixes[-1]:,} terminal nodes, {sum(counts.values()):,} squares over {len(counts)} values')
    print(f'  excluded {sum(fails.values()):,} unresolved squares over {len(fails)} values, {fails[threshold]} at first gap')
    print('  positive tail',sum(r>=threshold for r in V),'values')
    assert all(r in counts for r in V if r>=threshold)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for n in map(int,sys.argv[2:]):table(n,Path(sys.argv[1]))
