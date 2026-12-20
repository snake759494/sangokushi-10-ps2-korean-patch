# -*- coding: utf-8 -*-
"""T11N 그림: 머리 48(매직,크기,w,h,bw,bh,형식..) + [색표] + [화소]
형식 하위 9=8bpp 4=4bpp. 상위 1=색표만, 2=화소만(앞 색표 공유), 0=둘 다"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
import numpy as np, mmap
from PIL import Image, ImageDraw
_f=open(os.path.join(W,'iso','gamedata.bin'),'rb'); MM=mmap.mmap(_f.fileno(),0,access=mmap.ACCESS_READ); TOC=toc()
def positions(i):
    o,s=TOC[i]; p=o;r=[]
    while 1:
        p=MM.find(b'T11N',p,o+s)
        if p<0: return r
        r.append(p); p+=max(48,struct.unpack_from('<I',MM,p+4)[0])
CS=np.arange(256).reshape(8,32).copy()
for r in CS: r[8:16],r[16:24]=r[16:24].copy(),r[8:16].copy()
CS=CS.reshape(-1)
class Img: pass
def load(i):
    """항목의 그림 목록. Img: p(파일 위치) w h bw bh k fl pal(색표 위치) px(화소 위치)"""
    out=[];last={}
    for j,p in enumerate(positions(i)):
        _,n,w,h,bw,bh,fm=struct.unpack_from('<7I',MM,p); m=Img(); m.i,m.j,m.p,m.n,m.w,m.h,m.bw,m.bh,m.k,m.fl=i,j,p,n,w,h,bw,bh,fm&0xffff,fm>>16
        m.pal=m.px=None
        ps={9:1024,4:64}.get(m.k)
        if ps:
            if m.fl&2: m.pal=last.get(m.k); m.px=p+48
            else: m.pal=last[m.k]=p+48; m.px=None if m.fl&1 else p+48+ps
        out.append(m)
    return out
def palette(m,pal=None):
    q=pal or m.pal
    return np.frombuffer(MM,'u1',1024,q).reshape(256,4)[CS] if m.k==9 else np.frombuffer(MM,'u1',64,q).reshape(16,4)
def pixels(m):
    if m.k==9: return np.frombuffer(MM,'u1',m.bw*m.bh,m.px).reshape(m.bh,m.bw)
    a=np.frombuffer(MM,'u1',m.bw*m.bh//2,m.px); return np.stack([a&15,a>>4],1).reshape(m.bh,m.bw)
def rgba(m,pal=None):
    """h,w,4 float 배열 (알파 0~255)"""
    c=palette(m,pal)[pixels(m)[:m.h,:m.w]].astype(float); c[...,3]=np.minimum(c[...,3]*255/128,255); return c
def view(c,bg=(60,0,90)):
    a=c[...,3:]/255; return Image.fromarray((c[...,:3]*a+np.array(bg)*(1-a)).astype('u1'))
def sheet(items,out,width=1400,maxh=1900):
    pages=[];im=Image.new('RGB',(width,maxh));d=ImageDraw.Draw(im);x=y=rh=0
    for n,g in items:
        if g.width>width: g=g.resize((width,g.height*width//g.width))
        if x+g.width>width: x=0;y+=rh+2;rh=0
        if y+g.height+10>maxh: pages.append(im);im=Image.new('RGB',(width,maxh));d=ImageDraw.Draw(im);x=y=rh=0
        d.text((x,y),n,fill=(255,255,0)); im.paste(g,(x,y+10)); x+=max(g.width,28)+3; rh=max(rh,g.height+10)
    pages.append(im.crop((0,0,width,min(maxh,y+rh+4)))); r=[]
    for k,p in enumerate(pages): f='work/shots/%s_%d.png'%(out,k); p.save(f); r.append(f)
    return r
if __name__=='__main__':
    for a in sys.argv[2:]:   # 항목[:시작-끝]  ; 이름 앞 x 면 화소 공유분만
        only=a[0]=='x'; a=a.lstrip('x'); e,_,r=a.partition(':'); lo,hi=(map(int,r.split('-')) if r else (0,99999)); it=[]
        for m in load(int(e)):
            if m.px is None or m.pal is None or not lo<=m.j<=hi or (only and not m.fl&2): continue
            it.append(('%d.%d'%(m.i,m.j),view(rgba(m))))
        if it: print(a,len(it),sheet(it,sys.argv[1]+a.replace(':','_')))
