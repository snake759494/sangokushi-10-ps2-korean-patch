"""링크·변수 제어코드 전수 비교: 원본 <-> 새 본문"""
import sys,re,collections;sys.path.insert(0,'work/tools')
from jobs import *
import mbuild as m
M=msgs(ent(284)); t,_=m.merge()
rx=re.compile(rb'[\x1c\x1d]\x5b[\x1c\x1d]([^\x7e\x1c\x1d]*\x7e[^\x7e\x1c\x1d]*)\x7e')
new=collections.defaultdict(bytes)
for (i,k),(s,h,l,ty) in t.items(): new[i]+=m.encode(m.selfsub(s,ty,0,1),ty,l)
bad=n=0
for i in {i for i,_ in t}:
    a=collections.Counter(rx.findall(M[i])); b=collections.Counter(rx.findall(new[i])); n+=sum(a.values())
    if a!=b: bad+=1; print(i,a-b,b-a) if bad<15 else 0
print('링크',n,'다른 글',bad)
