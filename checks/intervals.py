"""Cross-check every number of the three compact tables and typeset the appendix."""
from pathlib import Path
import argparse
import re
from math import isqrt

root=Path(__file__).resolve().parents[1]

def verify(b, gap, size, largest):
    intervals=[]
    values=set()
    for piece in (root/f'data/binary{b}.txt').read_text().strip().split(', '):
        assert re.fullmatch(r'\d+(\.\.\d+)?',piece)
        a,*end=map(int,piece.split('..'))
        z=end[0] if end else a
        assert not end or z>a
        assert not intervals or intervals[-1][1]+1<a
        intervals.append((a,z))
        values.update(range(a,z+1))
    n=b+1
    witnesses={int(line.split()[0]) for line in (root/f'data/positive{n}.txt').read_text().splitlines()}
    assert values==witnesses|{0} and max(values)==largest
    assert len(values)==size+1 and intervals[0]==(0,gap-1)
    assert largest<=isqrt(n**n)//2**(n-1)
    print('Binary order',b,'positive values',size,'disjoint intervals',len(intervals))
    # Break only between complete records. Bounds have no punctuation between thousands.
    pieces=[str(x) if x==y else f'{x}--{y}' for x,y in intervals]
    words=[r'\mbox{'+s+'}' for s in pieces]
    return ((r'\clearpage'+'\n' if b==14 else '')+r'\subsection*{Binary order '+str(b)+r'\quad $\boldsymbol{S_{'+str(n)+r'}}$}'+'\n'
            +r'\noindent '+'\n'.join(', '.join(words[i:i+6])+(',' if i+6<len(words) else '.')
                                for i in range(0,len(words),6))+'\n')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true',help='regenerate the typeset table source')
    args=parser.parse_args()
    latex='\n'.join(verify(*r) for r in [(11,739,811,1458),(13,6739,7182,9477),(14,21278,22267,25515)])
    out=root/'intervals.tex'
    if args.write: out.write_text(latex)
    else: assert out.read_text()==latex
