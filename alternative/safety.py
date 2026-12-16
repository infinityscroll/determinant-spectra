"""Check bounds specific to degree-based enumeration with scale four."""
if not __debug__: raise SystemExit('Use assertions.')
for n,t in ((11,269),(15,21278)):
    c=[4]
    for _ in range(n):c.append((n*c[-1]+3)//4)
    m=0
    worst=0
    for k in range(n-1):
        z=4 if n==15 and 3<=k<=8 else 1
        a=((c[k+2]+z-1)//z)**(n-k-1)
        b=t*t//z*(c[k+1]//z)**(n-k-2)
        m=max(m,a,b)
        # Each |B| <= 2*C, each |v| <= 2*C. The product difference fits.
        worst=max(worst,6*c[k+1]**2)
    assert m<2**128 and worst<2**63 and c[n]<41000**2<2**31
    assert n-1<16 and (n-3)//2<8 and 3*n<64
    print(n,'bound product bits',m.bit_length(),'maximum numerator bound',worst)
