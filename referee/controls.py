"""Compare Gram generators and factor tests with the high ends of Orrick Table 2."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
def run():
    if not __debug__:raise RuntimeError("assertions required")
    with TemporaryDirectory(dir='.') as w:
        W=Path(w)
        for exe in ('cell','odd','recover'):
            subprocess.check_call(['c++','-O2','-std=c++20','-ftrapv',f'../checks/{exe}.cpp','-o',str(W/exe)])
        data={
           10:(103,{104,105,108,110,112,116,117,120,125,128,144}),
           11:(269,{*range(270,277),278,279,280,*range(282,287),288,291,294,295,296,297,304,312,315,320})
        }
        for n,(t,expect) in data.items():
            G=[]
            for cut in range(n//2+1 if n%2==0 else 1):
                g=W/f'{n}-{cut}'
                subprocess.check_output([str(W/('cell'if n%2==0 else 'odd')),str(n),str(cut),str(t),str(g)])
                G.append(str(g))
            result=subprocess.check_output([str(W/'recover'),str(n),*G],text=True).splitlines()
            actual={int(r.split()[1]) for r in result if r.startswith('new ')}
            assert actual==expect,sorted(actual^expect)
            print("order",n,"verified normalized high spectrum",sorted(actual))
            print(next(x for x in result if x.startswith('tested ')))
if __name__=='__main__':run()
