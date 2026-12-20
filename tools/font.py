# -*- coding: utf-8 -*-
"""글꼴(282번) 한글화: 한자 자리에 KS X 1001 2,350자. 받침 없음/ㄹ/그 밖 순서로 코드 배치"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
KS=[bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)]
jong=lambda c:(ord(c)-0xac00)%28
G=[[c for c in KS if jong(c)==0],[c for c in KS if jong(c)==8],[c for c in KS if jong(c) not in(0,8)]]
def codes():
    """유효 2바이트 코드(88 9F 부터)"""
    for h in range(0x88,0xa0):
        for l in list(range(0x40,0x7f))+list(range(0x80,0xfd)):
            if (h<<8|l)>=0x889f: yield h<<8|l
CODE={};_it=codes();THR=[]
for g in G:
    for c in g:
        x=next(_it); CODE[c]=x.to_bytes(2,'big')
        if c==g[0]: THR.append(x)
THR=(THR[1],THR[2],int.from_bytes(CODE[G[2][-1]],'big')+1)
# 한 칸에 두 글자를 좁혀 넣은 글자(계절·날씨 칸이 한 글자 폭)
NARROW={chr(0xE900+i):w for i,w in enumerate(['여름','가을','겨울','맑음','흐림','안개'])}
for _c in NARROW: CODE[_c]=next(_it).to_bytes(2,'big')
def narrow(w,ft='SeoulHangangB.ttf'):
    f=ImageFont.truetype(os.path.join(R,ft),88); g=np.zeros((24,24))
    for i,c in enumerate(w):
        im=Image.new('L',(200,200)); ImageDraw.Draw(im).text((40,140),c,font=f,fill=255,anchor='ls')
        im=im.crop(im.getbbox()).resize((10,20),Image.LANCZOS); g[1:21,11*i:11*i+10]=np.asarray(im)
    return np.clip(g*1.15,0,255)
def render(ft,size,dy=0,cell=24):
    f=ImageFont.truetype(os.path.join(R,ft),size); out={}
    for c in KS:
        im=Image.new('L',(48,48)); ImageDraw.Draw(im).text((12,36),c,font=f,fill=255,anchor='ls')
        out[c]=np.asarray(im)
    return out
def build(ft='SeoulHangangM.ttf',size=23,base=20,left=0,gain=1.0):
    d=bytearray(ent(282)); n=struct.unpack_from('<H',d)[0]
    c=list(struct.unpack_from('<%dH'%n,d,4)); k=c.index(0x889f); assert k==330,k
    hs=[x for g in G for x in g]; new=[int.from_bytes(CODE[x],'big') for x in hs]
    orig=bytes(d); tail=c[k+len(new):]; assert min(tail)>new[-1] and len(set(c[:k]+new+tail))==n   # 남는 한자(인명용 한자 자판)와 외자는 원본 그대로
    c_new=c[:k]+new+tail; assert c_new[k:]==sorted(c_new[k:])==c[k:] or c_new[k:]==c[k:]; struct.pack_into('<%dH'%n,d,4,*c_new)
    r=render(ft,size); o=0xAE20
    xs=[np.nonzero(r[x].max(0)>60)[0] for x in hs]; 
    for j,x in enumerate(hs):
        g=np.zeros((24,24))
        if x:
            a=r[x]; w=xs[j]; cx=(w[0]+w[-1]+1)/2; x0=int(round(cx-11.0))  # 0~21 열 가운데
            a=a[36-base:36-base+24,x0:x0+24]; g[:a.shape[0],:a.shape[1]]=a
            g[:,22:]=0
        v=np.clip(np.round(g/255*15*gain),0,15).astype('u1').reshape(-1,2)
        d[o+288*(k+j):o+288*(k+j+1)]=(v[:,0]|v[:,1]<<4).tobytes()
    for ch_,w in NARROW.items():
        i=c_new.index(int.from_bytes(CODE[ch_],'big')); v=np.clip(np.round(narrow(w)/255*15),0,15).astype('u1').reshape(-1,2)
        d[o+288*i:o+288*i+288]=(v[:,0]|v[:,1]<<4).tobytes()
    return bytes(d)
