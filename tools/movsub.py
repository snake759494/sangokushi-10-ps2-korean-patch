# -*- coding: utf-8 -*-
"""동영상(STREAM.BIN 0~4) 한글 자막. 자막이 닿는 GOP만 다시 인코딩하고 나머지는 원본 바이트 그대로.
대본: work/trans/mov/m<번호>.txt  '시작|끝|가로중심(또는 <왼쪽, >오른쪽끝)|세로중심|크기|글'  (시각은 초)
 '흐름|가로|세로(600프레임 때)|크기|글' = 엔딩 명단을 따라 흐르는 글. python movsub.py 1 [미리보기초 …]"""
import sys,os,subprocess,bisect,struct,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,av,io
from PIL import Image,ImageDraw,ImageFont
import pss,psmux,gopsplice
W,H=640,448; FPS={1:30,2:30,3:30,4:30000/1001}; BR={1:(11250,88),2:(11250,88),3:(11250,88),4:(7500,56)}; V=1.125; SS=4
FF={}
def glyph(txt,size):
    f=FF.setdefault(size,ImageFont.truetype('SeoulHangangB.ttf',size*SS)); st=round(max(1.2,size*.095)*SS); p=st+SS
    l,t,r,b=f.getbbox(txt); _,ht,_,hb=f.getbbox('한'); t=min(t,ht); b=max(b,hb)
    w=-(-(r-l+2*p)//SS)*SS; h=-(-(b-t+2*p)//SS)*SS; o=[]
    for s in (0,st):
        m=Image.new('L',(w,h)); ImageDraw.Draw(m).text((p-l,p-t),txt,font=f,fill=255,stroke_width=s,stroke_fill=255); o.append(np.asarray(m,'f4'))
    return o          # 4배 크기
CACHE={}
def alpha(txt,size,x,y):
    """화면 좌표(소수 y 허용)에 놓은 (x0,y0,속,테두리): 짝수 좌표·짝수 크기"""
    fy=round((y%2)*SS)%(2*SS); fx=round((x%2)*SS)%(2*SS); k=(txt,size,fx,fy)
    if k not in CACHE:
        r=[]
        for a in glyph(txt,size):
            h,w=a.shape; U=2*SS; q=np.zeros((-(-(h+fy)//U)*U,-(-(w+fx)//U)*U),'f4'); q[fy:fy+h,fx:fx+w]=a; r.append(q.reshape(q.shape[0]//SS,SS,-1,SS).mean((1,3))/255)
        CACHE[k]=(r[0],np.maximum(*r))
    f,o=CACHE[k]; return int(np.floor((x*SS-fx)/SS/2+1e-6))*2,int(np.floor((y*SS-fy)/SS/2+1e-6))*2,f,o
def script(k):
    E=[]
    for l in open(f'work/trans/mov/m{k}.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        p=l.split('|'); roll=p[0]=='흐름'
        if roll: p=[0,0]+p[1:]
        x,y,size,txt=p[2],float(p[3]),int(p[4]),p[5]; g=glyph(txt,size)[0]; w,h=g.shape[1]/SS,g.shape[0]/SS
        x=float(x[1:]) if x[0]=='<' else float(x[1:])-w if x[0]=='>' else float(x)-w/2
        assert x>=2 and x+w<=W-2,(txt,x,w)
        if roll: a,b=600+(y-404)/V,600+(y-40)/V
        else: a,b=float(p[0])*FPS[k],float(p[1])*FPS[k]
        E.append((int(a),int(b),roll,x,y-h/2,size,txt))
    return E
def draw(yuv,t,E):
    hit=False
    for a,b,roll,x,y,size,txt in E:
        if not a<=t<b: continue
        if roll:
            y=round((y-(t-600)*V)*4)/4; c=y+10; al=min(1,(c-46)/18,(402-c)/18)
            if al<=0: continue
        else: al=min(1,(t-a+1)/6,(b-t)/6)
        X,Y,f,o=alpha(txt,size,x,y); h,w=f.shape; c0=max(0,-Y); c1=min(h,H-Y)
        if c1<=c0: continue
        if not hit: yuv=yuv.copy(); hit=True
        f=f[c0:c1]*al; o=o[c0:c1]*al; Y+=c0; h=c1-c0
        r=yuv[Y:Y+h,X:X+w]; r[:]=np.clip((r*(1-o)+16*o)*(1-f)+235*f+.5,0,255)
        o2=o.reshape(h//2,2,w//2,2).mean((1,3))
        for P in (yuv[H:H+H//4].reshape(H//2,W//2),yuv[H+H//4:].reshape(H//2,W//2)):
            r=P[Y//2:Y//2+h//2,X//2:X//2+w//2]; r[:]=r*(1-o2)+128*o2+.5
    return yuv,hit
def preview(k,ts):
    E=script(k); v=av.open(f'work/mov/m{k}.pss'); want={round(float(t)*FPS[k]) for t in ts}; I=[]
    for i,fr in enumerate(v.decode(video=0)):
        if i in want: y,_=draw(fr.to_ndarray(format='yuv420p'),i,E); I.append((i,Image.fromarray(av.VideoFrame.from_ndarray(y,format='yuv420p').to_ndarray(format='rgb24'))))
        if i>=max(want): break
    c=3 if len(I)>2 else len(I); o=Image.new('RGB',(W*c,H*-(-len(I)//c)))
    for n,(i,m) in enumerate(I): o.paste(m,(n%c*W,n//c*H))
    o.save(f'work/shots/mv{k}.png'); print(o.size)
QS=(2.0,2.5,3.0,3.6,4.4,5.5,7.0,9.0,12.0,16.0)
def encode(k,jobs=3):
    t0=time.time(); E=script(k); src=f'work/mov/m{k}.pss'; orig=open(src,'rb').read(); es=bytes(pss.demux(src)[0])
    g=[]; j=es.find(b'\0\0\1\xb8')
    while j>=0: g.append(j); j=es.find(b'\0\0\1\xb8',j+4)
    P=psmux.pictures(es); off=[p[0] for p in P]; ix=[bisect.bisect_left(off,a) for a in g]+[len(P)]
    D=[(min(p[2] for p in P[a:b]),max(p[2] for p in P[a:b])) for a,b in zip(ix,ix[1:])]   # GOP별 표시 범위
    assert all(a[1]+1==b[0] for a,b in zip(D,D[1:])),'GOP 경계가 이어지지 않음'
    tail=len(es); bound=g+[tail]; head=es[:g[0]]
    use=[any((a<=d[1] and b>d[0]) for a,b,*_ in E) for d in D]
    for i in range(len(D)):                                       # 다음 GOP 앞 B그림이 참조하는 끝 그림이 기준 그림이 되도록 묶음 끝은 P로 끝남
        pass
    segs=[]; i=0
    while i<len(D):
        if use[i]:
            j=i
            while j+1<len(D) and (use[j+1] or (j+2<len(D) and use[j+2])): j+=1
            segs.append((i,j)); i=j+1
        else: i+=1
    print(k,'GOP',len(D),'다시 인코딩',sum(b-a+1 for a,b in segs),'구간',len(segs),flush=True)
    import imageio_ffmpeg; FFX=imageio_ffmpeg.get_ffmpeg_exe(); fr0={D[a][0]:n for n,(a,b) in enumerate(segs)}
    raw=[f'work/mov/r{k}_{n}.yuv' for n in range(len(segs))]
    if '-k' not in sys.argv:
        v=av.open(src); v.streams.video[0].thread_type='AUTO'; n=0; f=None; cnt=0
        for t,fr in enumerate(v.decode(video=0)):
            if n<len(segs):
                a,b=D[segs[n][0]][0],D[segs[n][1]][1]
                if t==a: f=open(raw[n],'wb')
                if a<=t<=b: y,_=draw(fr.to_ndarray(format='yuv420p'),t,E); f.write(y.tobytes())
                if t==b: f.close(); f=None; n+=1
            cnt+=1
        if f: f.close()
        assert cnt==len(P),(cnt,len(P))
        todo=[(n,q) for n in range(len(segs)) for q in QS]; run=[]
        while todo or run:
            run=[p for p in run if p.poll() is None or (p.returncode and sys.exit('ffmpeg 실패'))]
            while todo and len(run)<jobs:
                n,q=todo.pop(0); key=','.join(str(round(D[i][0]-D[segs[n][0]][0])) for i in range(segs[n][0],segs[n][1]+1)); L=[int(x) for x in key.split(',')]
                step={b-a for a,b in zip(L,L[1:])}; expr='expr:eq(mod(n,18),0)' if step<={18} else 'expr:'+'+'.join(f'eq(n,{x})' for x in L[:90]) if len(L)<=90 else 'expr:eq(mod(n,18),0)'
                run.append(subprocess.Popen([FFX,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','640x448','-r','30','-i',raw[n],'-c:v','mpeg2video','-q:v',str(q),'-g','1000','-force_key_frames',expr,'-bf','2','-sc_threshold','1000000000','-flags','+cgop','-non_linear_quant','1','-qmax','28','-intra_vlc','1','-mbd','rd','-trellis','1','-cmp','2','-subcmp','2','-threads','1','-f','mpeg2video',f'work/mov/r{k}_{n}_{q}.m2v']))
            time.sleep(.05)
    # 조각 목록: 원본 GOP는 모든 q가 같은 조각
    class Ver: pass
    vs={}
    for q in QS:
        o=Ver(); o.chunks=[]; o.pic_offs=[]; i=0; S=dict(segs)
        ends={a:(n,b) for n,(a,b) in enumerate(segs)}
        while i<len(D):
            if i in ends:
                n,b=ends[i]; d=open(f'work/mov/r{k}_{n}_{q}.m2v','rb').read(); x=[]; j=d.find(b'\0\0\1\xb8')
                while j>=0: x.append(j); j=d.find(b'\0\0\1\xb8',j+4)
                sq=[]; j=d.find(b'\0\0\1\xb3')
                while j>=0: sq.append(j); j=d.find(b'\0\0\1\xb3',j+4)
                assert len(sq)==len(x)
                for a0,e0 in zip(x,sq[1:]+[len(d)]):
                    c=d[a0:e0]
                    if c.endswith(b'\0\0\1\xb7'): c=c[:-4]
                    o.chunks.append(c)
                i=b+1
            else: o.chunks.append(es[bound[i]:bound[i+1]]); i+=1
        # 맨 앞: 원본 시퀀스 머리 유지. 인코딩 조각의 MPEG-2 확장값이 같은지는 아래 verify에서 디코드로 확인
        o.chunks[0]=head+o.chunks[0]; endc=b'\0\0\1\xb7'
        if es.endswith(endc) and not o.chunks[-1].endswith(endc): o.chunks[-1]+=endc
        o.pic_offs=[[p[0] for p in psmux.pictures(c)] for c in o.chunks]; vs[q]=o
    sched=gopsplice.Schedule(orig); ch,worst,forced=gopsplice.choose(sched,vs,list(QS))
    new=b''.join(vs[q].chunks[i] for i,q in enumerate(ch))
    from collections import Counter; print(k,'지연',worst,'강제',forced,'q',sorted(Counter(q for q,u in zip(ch,use) if u).items()),len(es),'→',len(new),flush=True)
    out=psmux.remux(orig,new); psmux.verify(orig,out,new); open(f'work/trans/mov/m{k}.pss','wb').write(out); print(k,'끝',round(time.time()-t0),'초')
if __name__=='__main__':
    k=int(sys.argv[1]); ts=[a for a in sys.argv[2:] if a[0]!='-']
    preview(k,ts) if ts else encode(k)
