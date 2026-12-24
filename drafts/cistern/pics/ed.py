"""ed.py: small helper to replace text in the two halves"""
import sys
class Ed:
    def __init__(s, f): s.f=f; s.s=open(f).read()
    def rep(s,a,b,n=1):
        assert s.s.count(a)>=1, 'NOT FOUND: '+a[:90]
        s.s=s.s.replace(a,b) if n==0 else s.s.replace(a,b,n)
    def cut(s,a,b,new):
        i=s.s.index(a); j=s.s.index(b,i+1); s.s=s.s[:i]+new+s.s[j:]
    def save(s): open(s.f,'w').write(s.s)
