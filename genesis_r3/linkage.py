"""Laboratório de ligação de DOIS loci abstratos. Não é mapa humano."""
from fractions import Fraction as F
from collections import Counter

def gametes(h1,h2,r):
    if not isinstance(r,F) or not 0<=r<=F(1,2): raise ValueError('r deve ser fração exata entre 0 e 1/2')
    if any(not isinstance(h,(tuple,list)) or len(h)!=2 or any(not isinstance(a,str) or not a for a in h) for h in (h1,h2)): raise ValueError('Dois haplótipos em fase de dois loci exigidos')
    h1,h2=tuple(h1),tuple(h2); d=Counter()
    for h,p in [(h1,(1-r)/2),(h2,(1-r)/2),((h1[0],h2[1]),r/2),((h2[0],h1[1]),r/2)]: d[h]+=p
    return {k:v for k,v in sorted(d.items()) if v}

def demo(r=F(1,10)):
    return {'r':str(r),'scope':'Parâmetro didático hipotético, não estimativa para HBB/TYR ou qualquer par humano.', 'cis':{'/'.join(k):str(v) for k,v in gametes(('A','B'),('a','b'),r).items()}, 'trans':{'/'.join(k):str(v) for k,v in gametes(('A','b'),('a','B'),r).items()}}
