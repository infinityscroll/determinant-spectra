"""Integer safety bounds specific to the stated thresholds."""
if not __debug__:raise RuntimeError('enable assertions')
for n,t in [(12,739),(14,6739),(15,21278)]:
    c=[4]
    for _ in range(n): c.append((n*c[-1]+3)//4)
    bits=[]
    for k in range(n-1):
        scale=8 if n%2 and 3<=k<=8 else 1
        bits.extend([(((c[k+2]+scale-1)//scale)**(n-k-1)).bit_length(),
                     ((t*t//scale)*(c[k+1]//scale)**(n-k-2)).bit_length()])
    assert max(bits)<=127 and 6*c[-2]**2<2**63
    assert 4*(n**n+n**(n-1))<2**63 and n**(n+1)<2**63
    assert n**n<2**60
    print(n,max(bits),c[-2],c[-1])
