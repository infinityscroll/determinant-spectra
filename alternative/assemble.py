"""Reconcile all parts of the alternate order-15 generation with the primary search."""
from collections import Counter
from pathlib import Path
import sys
if not __debug__:raise SystemExit('Enable assertions.')
path=Path(sys.argv[1])
reference=Path(sys.argv[2])
parts=int(sys.argv[3])
assert parts>0
main={int(x.split()[0]) for x in (reference/'transcript/15-0.log').read_text().splitlines()[1:-1]}
keep={int(x.split()[0]) for x in (reference/'data/positive15.txt').read_text().splitlines()}
count=Counter()
residual=Counter()
terminal=0
common=None
with (path/'alternate.grams').open('w') as out:
    for i in range(parts):
        line,*body,end=(path/f'{i}.out').read_text().splitlines()
        header=line.split()
        assert header[:4]==['15',str(i),str(parts),'prefix']
        nodes=list(map(int,header[4:]))
        assert len(nodes)==15 and nodes[0]==1
        assert not common or common==nodes[:3]
        common=nodes[:3]
        terminal+=nodes[-1]
        local=Counter()
        for row in body:
            x,y=map(int,row.split())
            assert x>=21278 and x not in local and y>=1
            local[x]=y
        count.update(local)
        rem=Counter()
        for row in (path/f'{i}.grams').read_text().splitlines():
            x,w=row.split()
            assert len(w)==105 and set(w)<=set('EGIKMOQ')
            rem[int(x)]+=1
            print(row,file=out)
        assert end==f'total {local.total()} residual {rem.total()}'
        assert local.total()<=nodes[-1]
        assert rem==Counter({k:v for k,v in local.items() if k not in keep})
        residual.update(rem)
assert main==set(count)
assert set(residual)==main-keep
print('Order 15, alternative generation')
print('Terminal nodes',terminal)
print('Square nodes',count.total(),'across',len(count),'levels')
print('Unwitnessed records',residual.total(),'across',len(residual),'levels')
print('At 21278',residual[21278])
print('All square levels agree with the main generation.')
