"""The modular test must retain each Gram below, with known real sign factors."""
from pathlib import Path
import subprocess,sys,tempfile
if not __debug__:raise RuntimeError("assertions required")
with tempfile.TemporaryDirectory(dir='.') as tmp:
    for n,g in ((12,739),(14,6739),(15,21278)):
        sample = []
        for r in Path(f'../data/positive{n}.txt').read_text().splitlines():
            d,*M=map(int,r.split())
            if d<=g:continue
            X=[[1]*n]+[[1]+[1-2*((a>>j)&1) for j in range(n-1)] for a in M]
            edges=[sum(a*b for a,b in zip(x,y)) for i,x in enumerate(X) for y in X[i+1:]]
            sample.append(f"{d} "+''.join(chr(75+(e+n%2)//2) for e in edges))
            if len(sample)==24:break
        t=Path(tmp)/f'{n}.grams'
        t.write_text('\n'.join(sample)+'\n')
        p=subprocess.run([sys.argv[1],str(n),str(t)],capture_output=True,text=True)
        assert p.returncode==1 and len(sample)==24
        assert p.stdout.splitlines()[0].endswith('modular cliques 24')
        print(p.stdout.splitlines()[0])
