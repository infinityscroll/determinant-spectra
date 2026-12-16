"""Test exact signed reconstruction, zero, the first gaps, and the Hadamard bound."""
from contextlib import redirect_stdout
from io import StringIO
from lookup import find

if not __debug__:raise SystemExit('Enable assertions.')
for b,gap,hi,count in [(11,739,1458,16),(13,6739,9477,0),(14,21278,25515,197)]:
    for v in [0,1,-1,gap-1,1-gap,gap+1,-gap-1,hi,-hi]:
        assert find(b,v,False) is not None
    with redirect_stdout(StringIO()) as s:
        assert find(b,-gap) is None
        assert find(b,41000) is None
    text=s.getvalue()
    assert f'has {count} candidate records.' in text
    assert 'Hadamard bound' in text
    print('Exact signed reconstruction and negative lookups passed for binary order',b)
assert find(13,-6871,False) is not None
