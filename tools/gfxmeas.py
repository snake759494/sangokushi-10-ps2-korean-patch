# -*- coding: utf-8 -*-
"""바꾼 그림의 글자 상자(위치·크기)를 원본과 비교. 알맹이(밝은 안쪽) 기준"""
import sys,glob,pickle,os;sys.path.insert(0,'work/tools')
from t11n import *
OUT={}
src={}
for g in glob.glob('work/trans/gfx_*.pkl'):
    for a,b in pickle.load(open(g,'rb')).items(): OUT[a]=b; src[a]=os.path.basename(g)[4:-4]
def unpack(m,b):
    if m.k==9: return np.frombuffer(b,'u1').reshape(m.bh,m.bw)
    a=np.frombuffer(b,'u1'); return np.stack([a&15,a>>4],1).reshape(m.bh,m.bw)
def ink(m,px):
    """premult 밝기"""
    c=palette(m)[px[:m.h,:m.w]].astype(float); a=np.minimum(c[...,3]/128,1); return c[...,:3].max(-1)*a,a
def box(v,t):
    ys,xs=np.where(v>t)
    return None if len(xs)==0 else (xs.min(),ys.min(),xs.max()+1,ys.max()+1)
R=[]
for e in sorted({6,10,51,96,98,117,130,131,141,145,157,254,255}):
    for m in load(e):
        if m.px not in OUT: continue
        po=pixels(m); pn=unpack(m,OUT[m.px]); lo,ao=ink(m,po); ln,an=ink(m,pn)
        trans=(ao<.1).mean()>.15
        if trans: bo,bn=box(ao,.35),box(an,.35)
        else:
            d=None; t=lo.max()*.6; bo,bn=box(lo,t),box(ln,t)
        if bo and bn: R.append((src[m.px],e,m.j,m.w,m.h,bo,bn))
import collections
G=collections.defaultdict(list)
for r in R: G[r[0]].append(r)
for g,L in G.items():
    D=[((n[0]+n[2]-o[0]-o[2])/2,(n[1]+n[3]-o[1]-o[3])/2,(n[3]-n[1])-(o[3]-o[1]),(n[2]-n[0])-(o[2]-o[0])) for *_,o,n in L]
    A=np.array(D); print(g,len(L),'중심x',A[:,0].mean().round(1),np.abs(A[:,0]).max(),'중심y',A[:,1].mean().round(1),np.abs(A[:,1]).max(),'높이차',A[:,2].mean().round(1),A[:,2].min(),A[:,2].max(),'폭차',A[:,3].mean().round(1),A[:,3].min(),A[:,3].max())
    w=[(abs(d[0])+abs(d[1])+abs(d[2]),r[2],d,r[5],r[6]) for d,r in zip(D,L)]; w.sort(key=lambda x:-x[0]); print('   ',[(x[1],x[2],tuple(map(int,x[3])),tuple(map(int,x[4]))) for x in w[:4]])
