"""Check the positive control by its actual determinant values, then match exclusions."""
from pathlib import Path
from collections import Counter
import sys
if not __debug__:raise SystemExit('Enable assertions.')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'referee'))
from positive import det
eleven=set()
for row in Path(sys.argv[1]).read_text().splitlines():
    if row.startswith('new '):
        value,*masks=map(int,row.split()[1:])
        assert len(masks)==10 and all(0<=w<1024 for w in masks)
        actual=det([[(w>>j)&1 for j in range(10)] for w in masks])
        assert abs(actual)==value
        eleven.add(value)
assert eleven=={*range(270,277),278,279,280,*range(282,287),288,291,294,295,296,297,304,312,315,320}
if len(sys.argv)==2:
    print('Recovered every expected order-11 magnitude from 269 upward.')
    sys.exit()
totals=Counter(int(s.split()[0]) for s in Path(sys.argv[3]).read_text().splitlines())
res=Counter()
for row in Path(sys.argv[2]).read_text().splitlines():
    assert not row.startswith('new ')
    if row.startswith(('tested ','columns ')):continue
    value,rows,limit,hits=map(int,row.split())
    assert rows>0 and 0<=limit<=16384 and hits==0 and value not in res
    if value==21278:assert (rows,limit)==(194,9)
    res[value]=rows
assert res==totals and totals.total()==17000 and len(totals)==681
print('All 17,000 records excluded by exact recovery.')
