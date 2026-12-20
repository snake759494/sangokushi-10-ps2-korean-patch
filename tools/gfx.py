# -*- coding: utf-8 -*-
"""한자 그림 글자 -> 한글. 원본 글자의 '외곽선까지 거리 -> 색' 관계를 배워 새 글자에 입힘.
결과 work/trans/gfx.pkl : {gamedata 안 위치: 화소 바이트}"""
import sys,os,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from t11n import *
import cv2
from scipy import ndimage as ND
from PIL import ImageFont
FT={'EB':'SeoulHangangEB.ttf','B':'SeoulHangangB.ttf','M':'SeoulHangangM.ttf'}; SS=8
_E={}
def E(i):
    if i not in _E: _E[i]={m.j:m for m in load(i)}
    return _E[i]
OUT={}; DONE=[]
def put(m,px):
    full=pixels(m).copy(); full[:m.h,:m.w]=px
    if m.k==9: b=full.astype('u1').tobytes()
    else: b=(full[:,::2]|(full[:,1::2]<<4)).astype('u1').tobytes()
    OUT[m.px]=b; DONE.append((m,px))
# ---------- 글자 모양
def hires(txt,ft,size,xs=1.0,track=0):
    f=ImageFont.truetype(FT[ft],int(size*SS)); x=0;gl=[]
    for c in txt:
        if c==' ': x+=size*SS*0.36; continue
        gl.append((c,x)); x+=f.getlength(c)+track*SS
    im=Image.new('L',(int(x+size*SS),int(size*SS*1.7))); d=ImageDraw.Draw(im)
    for c,p in gl: d.text((p+size*SS*.3,size*SS*.3),c,font=f,fill=255)
    if xs!=1: im=im.resize((max(1,int(im.width*xs)),im.height),Image.LANCZOS)
    bb=im.getbbox(); return im.crop(bb)
def place(shape,lines,ft):
    """lines: [(글, cx, cy, 높이, 최대폭, 정렬)] -> (덮임 0~1, 부호 거리[px, 안쪽 음수])"""
    h,w=shape; M=np.zeros((h*SS,w*SS),'u1')
    for txt,cx,cy,H,W,al in lines:
        ref=hires('가람국형',ft,40).height/SS/40; size=H/ref; g=hires(txt,ft,size)
        xs=min(1,W*SS/g.width)
        if xs<1:
            q=max(xs,.80); size*=min(1,xs/q) if xs<q else 1; g=hires(txt,ft,size,q)
            if g.width>W*SS: g=g.resize((int(W*SS),g.height),Image.LANCZOS)
        x=cx*SS-(g.width/2 if al=='c' else 0 if al=='l' else g.width); y=cy*SS-g.height/2
        # 높이 기준: 낱말마다 잉크 높이가 달라 흔들리지 않게 '가람국형' 상자 기준 가운데
        a=np.array(g); x=int(round(x));y=int(round(y)); x0=max(0,x);y0=max(0,y)
        a=a[y0-y:,x0-x:][:M.shape[0]-y0,:M.shape[1]-x0]; M[y0:y0+a.shape[0],x0:x0+a.shape[1]]=np.maximum(M[y0:y0+a.shape[0],x0:x0+a.shape[1]],a)
    return field(M)
def fit(shape,items,ft,vmax=1.14,inset=0):
    """items: [(글, 상자)] 원본 글자 상자(x0,y0,x1,y1)에 잉크 높이·중심을 정확히 맞춤.
    폭은 자간(글자 높이의 .3 까지)→가로 늘임(1.1 까지)으로 채우고, 넘치면 눌러 맞춤"""
    h,w=shape; M=np.zeros((h*SS,w*SS),'u1')
    for txt,(x0,y0,x1,y1) in items:
        TW=(x1-x0-2*inset)*SS; TH=(y1-y0-2*inset)*SS; n=len(txt.replace(' ',''))
        ref=hires('가람국형',ft,40).height/SS/40; size=TH/SS/ref; vm=1.25 if n==1 else vmax
        for tr in [k*.02 for k in range(0,11)][::-1] if n>1 else [0]:
            g=hires(txt,ft,size,1,size*tr)
            if g.width<=TW: break
        ys=min(vm,TH/g.height); gx=min(1.1 if n>1 else min(1.25,ys*1.08),max(TW/g.width,.1)); gx=max(gx,min(1,TW/g.width))
        g=g.resize((max(1,round(g.width*gx)),max(1,round(g.height*ys))),Image.LANCZOS); a=np.array(g)
        x=round((x0+x1)/2*SS-g.width/2); y=round((y0+y1)/2*SS-g.height/2); X=max(0,x);Y=max(0,y)
        a=a[Y-y:,X-x:][:h*SS-Y,:w*SS-X]; M[Y:Y+a.shape[0],X:X+a.shape[1]]=np.maximum(M[Y:Y+a.shape[0],X:X+a.shape[1]],a)
    return field(M)
def field(M):
    B=M>127; h,w=M.shape[0]//SS,M.shape[1]//SS
    d=(ND.distance_transform_edt(~B)-ND.distance_transform_edt(B)) if B.any() else np.full(M.shape,99.*SS)
    d=d.reshape(h,SS,w,SS).mean((1,3))/SS; cov=(M/255.).reshape(h,SS,w,SS).mean((1,3)); return cov,d
def field_of(cov):
    up=cv2.resize((np.clip(cov,0,1)*255).astype('u1'),None,fx=SS,fy=SS,interpolation=cv2.INTER_CUBIC); return field(up)
def bbox(cov,t=.5):
    ys,xs=np.where(cov>t); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
BW=.25
def binof(d): return np.clip(np.round(d/BW),-16,60).astype(int)+16
# ---------- 4bpp 색 번호 전달(쌍 그림)
def learn_idx(samples):
    """[(d, idx배열)] -> 거리칸마다 가장 흔한 번호"""
    C=np.zeros((77,16))
    for d,px in samples: np.add.at(C,(binof(d).ravel(),px.ravel()),1)
    C=ND.gaussian_filter1d(C,.6,axis=0); t=C.argmax(1); n=C.sum(1)
    ok=np.where(n>2)[0]
    for i in range(77):
        if n[i]<=2: t[i]=t[ok[np.abs(ok-i).argmin()]]
    return t
def pair(e,even,lines,ft='EB',learnset=None,grow=1.0,hw=None):
    """even=외곽 그림, even+off=글자 그림"""
def pairs(e,items,off=1,ft='EB',grow=1.04):
    """items: {외곽 그림 번호: '글' 또는 '큰글/작은글'}. 같은 묶음에서 공통으로 배움"""
    T=E(e); S=[];S2=[];geo={}
    for j,t in items.items():
        a,b=T[j],T[j+off]; pb=pixels(b)[:b.h,:b.w].astype(int); pa=pixels(a)[:a.h,:a.w]
        if pa.shape!=pb.shape: raise SystemExit('크기 다름 %d.%d'%(e,j))
        cov=np.clip((pb-1)/14,0,1); _,d=field_of(cov); S.append((d,pa)); S2.append((d,pb)); geo[j]=cov
    ta=learn_idx(S); tb=learn_idx(S2)
    for j,t in items.items():
        a,b=T[j],T[j+off]; cov=geo[j]; x0,y0,x1,y1=bbox(cov); L=t.split('/')
        if len(L)==2:
            # 두 줄: 빈 줄 또는 가장 성긴 행에서 나눔
            rows=(cov>.5).sum(1); mid=int(y0+(y1-y0)*.5); k=mid+int(rows[mid:mid+10].argmin())
            bx=[(x0,y0,x1,k),(x0,k,x1,y1)]
            up=(cov>.5)[:k]; dn=(cov>.5)[k:]; ys=np.where(up.any(1))[0]; yd=np.where(dn.any(1))[0]+k
            bx=[(x0,ys.min(),x1,ys.max()+1),(x0,yd.min(),x1,yd.max()+1)]
        else: bx=[(x0,y0,x1,y1)]
        def grow(q,m): c=(q[1]+q[3])/2; hh=max(q[3]-q[1],m)/2; return (q[0],max(1,c-hh),q[2],min(a.h-1,c+hh))
        ln=[(s,grow(q,11 if len(L)>1 else 18)) for s,q in zip(L,bx)]
        c,d=fit((a.h,a.w),ln,ft); put(a,ta[binof(d)]); 
        # 글자 그림은 덮임으로 직접(번호가 1~15 단조)
        put(b,np.where(c<.03,1,np.round(1+c*14)).astype(int))
# ---------- 빛깔 전달(단독 그림)
def quant(m,rgb,al,keep=None):
    """premult 비교로 가장 가까운 색표 번호"""
    p=palette(m).astype(float); pa=np.minimum(p[:,3]*255/128,255); P=np.concatenate([p[:,:3]*pa[:,None]/255,pa[:,None]*1.0],1)
    X=np.concatenate([rgb*al[...,None]/255,al[...,None]],-1).reshape(-1,4)
    return ((X[:,None,:]-P[None])**2).sum(-1).argmin(1).reshape(al.shape)
def learn_col(S,ny=6,sharp=None):
    """[(d,y비율,rgba)] -> 표[거리칸][높이칸] = premult 평균"""
    A=np.zeros((77,ny,4));N=np.zeros((77,ny))
    for d,y,c in S:
        b=binof(d);yy=np.clip((y*ny).astype(int),0,ny-1); pm=c.copy(); pm[...,:3]*=c[...,3:]/255
        B=b.ravel();Y=yy.ravel();P=pm.reshape(-1,4); ok=np.ones(len(B),bool)
        if sharp: L=P[:,:3]@np.array([.3,.59,.11]); ok=sharp(d.ravel(),L,B,Y)
        np.add.at(A,(B[ok],Y[ok]),P[ok]); np.add.at(N,(B[ok],Y[ok]),1)
    A=ND.gaussian_filter1d(A,.7,axis=0)+1e-9; N=ND.gaussian_filter1d(N,.7,axis=0)+1e-9
    g=A.sum(1)/N.sum(1)[:,None]; w=(N/(N+6))[...,None]; t=A/N[...,None]*w+g[:,None]*(1-w)
    n=N.sum(1); ok=np.where(n>1)[0]
    for i in range(77):
        if n[i]<=1: t[i]=t[ok[np.abs(ok-i).argmin()]]
    return t
def sharpen(line=True,lo=.25,hi=1.6):
    """안쪽은 밝은 절반, 테두리 줄은 어두운 절반만 배워 뿌예짐을 막음"""
    def f(d,L,B,Y):
        ok=np.ones(len(B),bool)
        for b in np.unique(B):
            z=np.where(B==b)[0]; v=d[z[0]]
            if v<-.1: ok[z]=L[z]>=np.quantile(L[z],.5)
            elif line and lo<v<hi: ok[z]=L[z]<=np.quantile(L[z],.35)
        return ok
    return f
def shade(t,d,y,ny):
    """세로 색칸 사이를 이어서 층이 지지 않게"""
    q=np.clip(y*ny-.5,0,ny-1); a=np.floor(q).astype(int); b=np.minimum(a+1,ny-1); f=(q-a)[...,None]; k=binof(d); return t[k,a]*(1-f)+t[k,b]*f
def yrel(h,w,y0,y1): return np.repeat(((np.arange(h)-y0)/max(1,y1-y0))[:,None],w,1)
def singles(e,items,core,ft='EB',grow=1.0,ny=6,H=None,margin=8,align='c',bold=0,gain=1,sharp=None):
    """items {번호: 글}. core(rgba)->덮임 배열"""
    T=E(e);S=[];G={}
    for j in items:
        m=T[j]; c=rgba(m); cov=core(c); _,d=field_of(cov); b=bbox(cov); G[j]=b; S.append((d,yrel(m.h,m.w,b[1],b[3]),c))
    t=learn_col(S,ny,sharp)
    for j,s in items.items():
        if s is None: continue
        m=T[j]; x0,y0,x1,y1=G[j]; hh=y1-y0
        _,d=fit((m.h,m.w),[(s,(x0,y0,x1,y1))],ft,inset=bold); d=d-bold; d=np.where(d<0,d*gain,d)
        pm=shade(t,d,yrel(m.h,m.w,y0,y1),ny); al=pm[...,3]; rgb=pm[...,:3]*255/np.maximum(al,1)[...,None]
        put(m,quant(m,rgb,al))
lum=lambda c:c[...,:3]@np.array([.3,.59,.11])
def core_bright(th,ex=None):
    """어두운 테두리 안쪽의 밝은 부분. 바깥(투명)과 이어진 밝은 부분은 제외"""
    def f(c):
        L=lum(c)*(c[...,3]/255); hi=(L>th)&(c[...,3]>200)
        if ex is not None: hi&=ex(c)
        lab,n=ND.label(hi); out=ND.binary_dilation(c[...,3]<60,iterations=2); bad=np.unique(lab[out&hi]); hi&=~np.isin(lab,bad)
        a=np.clip((L-th*.6)/(th*.9),0,1); return np.where(ND.binary_dilation(hi),np.where(hi,np.maximum(a,.55),np.minimum(a,.45)),0)
    return f
core_alpha=lambda c:c[...,3]/255
# ---------- 바탕 있는 그림: 글자만 지우고 새로 그림
def panel(e,j,lines,box,fg,ol=(16,14,14),ft='EB',th=150,ow=1.3,dark=False,grow=2,src=None):
    """box(x0,y0,x1,y1) 안의 글자를 지우고 lines 를 fg 색 글자 + ol 테두리로"""
    m=E(e)[j]; c=rgba(m) if src is None else src; a=c[...,3].copy(); img=c[...,:3].clip(0,255).astype('u1'); L=lum(c); x0,y0,x1,y1=box
    mk=np.zeros(L.shape,'u1'); z=(L[y0:y1,x0:x1]<th) if dark else (L[y0:y1,x0:x1]>th); mk[y0:y1,x0:x1]=z
    mk=cv2.dilate(mk,np.ones((3,3),'u1'),iterations=grow); keep=np.zeros_like(mk); keep[y0:y1,x0:x1]=1; mk&=keep
    bg=cv2.inpaint(img,mk,3,cv2.INPAINT_TELEA).astype(float); a2=cv2.inpaint(a.astype('u1'),mk,3,cv2.INPAINT_TELEA).astype(float)
    cov,d=place(L.shape,lines,ft)
    if ow:
        o=np.clip(ow+.5-d,0,1)[...,None]; bg=bg*(1-o)+np.array(ol)*o; a2=np.maximum(a2,o[...,0]*255)
    cv=cov[...,None]; bg=bg*(1-cv)+np.array(fg)*cv; a2=np.maximum(a2,cov*255); r=np.concatenate([bg,a2[...,None]],-1)
    new=quant(m,bg,a2); old=pixels(m)[:m.h,:m.w]; ch=(mk>0)|(d<ow+1.5); put(m,np.where(ch,new,old)); return r
