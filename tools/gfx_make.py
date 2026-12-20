# -*- coding: utf-8 -*-
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gfx import *
def seq(a,s,step=2): return {a+step*i:x for i,x in enumerate(s.split('|'))}
CITY='양평|북평|계|남피|업|평원|북해|진양|상당|하비|소패|복양|진류|허창|여남|하내|낙양|수춘|여강|장안|천수|안정|무위|서평|무도|한중|재동|성도|강주|영안|건녕|운남|영창|완|신야|양양|강하|상용|강릉|장사|영릉|무릉|계양|건업|오|회계|시상|건안|남해|교지'
BASE='낙랑|백랑산|항산|역경|거록|계교|임치|구원|호관|회음|낭야|광릉|팽성|백마|태산|정도|숭산|진|초|하동|관도|호로관|함곡관|동관|오장원|무관|화산|진창|남안|가정|주천|적도|기산|양평관|검각|면죽관|한가|강양|임강|주제|월수|노수|흥고|애뢰|야룡|노양|번성|장판|방릉|의양|서성|화용|이릉|형산|임하|공안|곡강|합비|심양|석정|유수구|경구|부춘|적벽|서새산|남창|임해|창오|합포|주변|전투'
CMD='매각|치안|치료|조사|연회|외교|하야|기술|군단|군사|군사시설|파괴|거병|병기|보충|거사|군량매각|군량구입|이동|의뢰|인사|정보|주민시설|해산|개수|간자|계략|견문|결재|금고|교역|구입|교류|교유|훈련|강화|면회|모반|내정|내정시설|내통|이호|임면|농업|유언|재편|정청|점복|선동|설득|지도|사병|사사|사관|진료|신설|상벌|상업|출진|습격|대기|단련|이사|등용|예지|증축|조선|만병/편제소|무력/학문소|병원|지력/학문소|대상가|기술/개발소|의사|병기/제작소|병영|보병/편제소|시장|자택|성벽|관성정|기병/편제소|곡창|공방|교역소|궁성|농지|정치/학문소|주점|수방/시설|태학|둔소|돌기/편제소|등갑/제조소|통솔/학문소|궁병/편제소|상병/편제소|조선소|몰수|무예|치안|첩보|담화|동맹|기술|군단/편제|군단/방침|군단/신설|파괴|파기|반란|병기|편제|보충|포상|방랑|방침|이동/명령|이동/제안|교체|수여|해산|개수|권고|계략|건설|귀환|교섭|훈련|강화|내통|배반|이호|임면|농업|입금|유언|술자리|정략|선동|전역|전투|지휘|신종|신설|상업|출금|태수/임면|탐색|제안|도시/방침|통치/변경|등용|추방|화목|수송|증축|조선|증정|선물'
def g117a(): pairs(117,seq(139,CMD))
def g117b():
    singles(117,seq(89,CITY,1),core_bright(120),margin=12,sharp=sharpen())
    for j,s in ((68,'수락'),(69,'수락'),(70,'거부'),(71,'거부')): _btn(117,j,s)
    for j,s in ((72,'발언 중'),(73,'발언 중'),(74,'미발언'),(75,'미발언')): _btn(117,j,s)
    panel(117,463,[('명',49.5,58.5,14,16,'c')],(36,46,57,69),(225,225,225),th=120,grow=2)
def _btn(e,j,s):
    m=E(e)[j]; panel(e,j,[(s,m.w/2,m.h/2,17,m.w-16,'c')],(5,5,m.w-5,m.h-5),(248,248,248),th=165,ow=1.4)
def g98(): 
    pairs(98,{115:'귀환',117:'이동',119:'자유/이동'}); pairs(98,{121:'도시/지정',123:'거점/지정',125:'군세/지정'})
    d=seq(127,'귀환|등록|'+CITY+'|(변경)|이력|건설|대기|정보|교유|담화|선물|습격|진|채|성채|석진|자기|무장|도시|거점|군세|군단|세력'); pairs(98,d)
def g96():
    pairs(96,seq(119,'위임|정보|계략|건설|대기|전군철수|자기|무장|도시|거점|군세|군단|세력'))
    T=seq(204,'월|전역|||||||||||하북|중원|서북|파촉|초|오월|년',1); T={k:v for k,v in T.items() if v}
    singles(96,T,core_bright(110,lambda c:c[...,2]>=c[...,0]-6),margin=14,ny=10,sharp=sharpen())
def g130():
    d=seq(338,CITY+'|'+BASE,1); assert max(d)==458,max(d)
    singles(130,d,core_bright(110,lambda c:c[...,2]>=c[...,0]-6),margin=14,ny=10,sharp=sharpen())
def g131():
    pairs(131,seq(76,'복병|벽력|화시|방향|이동|일기토|위임|일제|해체|계략|근접|조립|목수|지휘|대기|철수|돌격|투석|활',1),off=19)
    pairs(131,{126:'회',127:'임의'},off=14)
def g145a():
    pairs(145,seq(33,'신무장 등록|갤러리|이어서 하기|처음부터|옵션|추천|전체 무장|무장 점술|1. 184년 2월|2. 189년 9월|3. 194년 3월|4. 200년 1월|5. 207년 5월|6. 217년 7월|7. 227년 4월|8. 253년 2월|9. 250년 1월'))
    pairs(145,{94:'만능',96:'군사',98:'군주',100:'맹장'})
    pairs(145,seq(102,'마초|장비|조운|장료|관우|제갈량|강유|육손|여포|유비|주유|조조'))
    pairs(145,seq(126,'신무장 편집|신무장 삭제|신무장 작성|삼국지IX 무장 읽기|신무장 저장'))
    pairs(145,seq(166,'BGM 감상|이벤트 애니|이벤트 CG|아이템 CG|얼굴 CG'))
    pairs(145,{185:'설치',187:'환경 설정',189:'설치 제거'})
SC=['184년 2월  황건이 일어나고 영웅은 청운을 품다','189년 9월  호랑이 군림하니 제도에 암운 감돌다','194년 3월  비장이 찾아와 중원에 무위 떨치다','200년 1월  두 강자 다투며 관도에서 자웅 겨루다','207년 5월  와룡이 출려하고 미주랑 강을 태우다','217년 7월  대기만성 이루니 한중에 전율 흐르다','227년 4월  승상이 출사하여 다섯 번 숙적과 맞서다','253년 2월  유지를 이어 외로운 장수 홀로 싸우다','250년 1월  영웅이 모여들어 다 함께 패권 다투다']
def g145b():
    singles(145,{85+i:s for i,s in enumerate(SC)},core_bright(105),margin=14,H=25)
    m=E(145)[182]; c=rgba(m); cv=core_bright(90)(c); _,d=field_of(cv); b=bbox(cv); t=learn_col([(d,yrel(m.h,m.w,b[1],b[3]),c)],8)
    _,d=place((m.h,m.w),[('재생 중',44+88*i,m.h/2,23,76,'c') for i in range(10)],'EB')
    y=np.clip((yrel(m.h,m.w,m.h/2-12,m.h/2+12)*8).astype(int),0,7); pm=t[binof(d),y]; al=pm[...,3]; put(m,quant(m,pm[...,:3]*255/np.maximum(al,1)[...,None],al))
def gbig():
    for e,d in ((10,{43:'승리',44:'패배'}),(51,{98:'승리',99:'패배'}),(254,{589:'승리',588:'패배',590:'무승부'})):
        for j,s in d.items(): singles(e,{j:s},core_alpha,margin=10,H=66 if len(s)==2 else 58,ny=12,bold=2.2)
    for e,j in ((10,45),(51,100)): singles(e,{j:'연승',j+1:'승',j+2:'패',j+3:'전'},core_alpha,margin=10,H=38,ny=8,bold=.8,gain=2.2,sharp=sharpen(False))
    singles(51,seq(44,'도리|이해|정의|집중|위압|트집|논파|도발|매도|항변|반론|교란|재고',1),core_alpha,margin=10,ny=8,bold=.5,gain=2.5,sharp=sharpen(False))
    for j,s in ((1,'봄'),(3,'여름'),(5,'가을'),(7,'겨울')): singles(6,{j:s},core_bright(100),H=44,margin=30)
def gcoin():
    """설전의 大/小 구슬(20장면, 60x60): 원본 글자의 자리마다 같은 각도로 굴린 대/소"""
    m=E(51)[10]; c=rgba(m); F=[c[60*(k//10):60*(k//10)+60,60*(k%10):60*(k%10)+60] for k in range(20)]
    L=(F[2]+F[18])/2; R=(F[4]+F[16])/2; w=np.clip((np.arange(60)-27)/6,0,1)[None,:,None]; bg=L*(1-w)+R*w
    X=[(0,29.5),(0,33),(0,43),(0,52),(1,7.5),(1,17),(1,29),(1,33),(1,34),(1,30),(1,29.5),(1,31),(1,33.5),(1,34),(1,30),(1,19),(1,9),(1,5),(0,49),(0,36)]
    G=[fit((60,60),[('대',(14,11,46,41))],'EB')[1],fit((60,60),[('소',(13,12,47,41))],'EB')[1]]
    A=27.5; out=c.copy()
    for k,(g,x0) in enumerate(X):
        t=np.arcsin(np.clip((x0-29.5)/A,-1,1)); x=(np.arange(60)-29.5)/A; ok=np.abs(x)<1
        ph=np.arcsin(np.clip(x,-1,1))-t; sx=29.5+A*np.sin(ph); ok&=np.abs(ph)<np.pi/2; sq=np.clip(np.cos(np.arcsin(np.clip(x,-.97,.97)))/np.maximum(np.cos(ph),.2),.3,1)
        d=cv2.remap(G[g].astype('f4'),np.repeat(sx[None].astype('f4'),60,0),np.repeat(np.arange(60,dtype='f4')[:,None],60,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=99); d[:,~ok]=99
        glow=np.clip((2.6-d)/1.9,0,1)[...,None]; core=np.clip(-(d+.25)/.8,0,1)[...,None]; y=(np.arange(60)/60)[:,None,None]
        q=bg[...,:3]*(1-glow)+np.array([226,238,226])*glow; q=q*(1-core)+(np.array([14,18,18])+26*y)*core
        a=F[k][...,3]; r=out[60*(k//10):60*(k//10)+60,60*(k%10):60*(k%10)+60]; r[...,:3]=np.where(a[...,None]>0,q,r[...,:3])
    al=out[...,3]; put(m,np.where(al>0,quant(m,out[...,:3],al),pixels(m)[:m.h,:m.w]))
def gpanel():
    for j,s in ((1,'무술'),(2,'수비'),(3,'공격')): panel(10,j,[(s,40,20.5,22,58,'c')],(8,5,72,36),(245,243,205),ol=(20,14,20),th=95,ow=.8,grow=2)
    for j,s in zip(range(332,337),('군비','방랑','기본','내정','통치')): panel(254,j,[(s,20,10,14.5,33,'c')],(3,2,37,18),(232,232,232),ol=(8,24,56),th=90,ow=.6,grow=1)
    for j,s in ((341,'의뢰'),(346,'임무')): panel(254,j,[(s,24.5,13,17,36,'c')],(5,4,44,22),(22,22,18),ow=0,th=105,dark=True,grow=1)
    for j,s in zip(range(105,109),('소','중','대','거')): panel(254,j,[(s,9,9,14,16,'c')],(2,2,17,17),(250,250,250),ol=(0,0,0),th=999,ow=1.4,grow=1)
    m=E(255)[19]; panel(255,19,[('배경',22,15,16,36,'c')],(4,5,42,25),(128,168,232),ol=(24,56,128),th=60,ow=1.2,grow=1)
    panel(255,25,[('방랑',56,12,16,46,'c')],(30,4,84,21),(200,200,200),ol=(8,8,8),th=70,ow=1,grow=2)
    legend()
def legend():
    def redo(j,lines,boxes):
        m=E(255)[j]; c=rgba(m)
        # 글자와 테두리를 지운 바탕: 상자 안을 투명(또는 주변 색)으로
        px=pixels(m)[:m.h,:m.w].copy(); base=c.copy()
        for (x0,y0,x1,y1) in boxes: base[y0:y1,x0:x1]=0
        cov,d=place((m.h,m.w),lines,'EB'); o=np.clip(1.9-d,0,1)
        al=np.maximum(base[...,3],o*255); rgb=base[...,:3]*(1-o[...,None])+np.array([12,12,12])*o[...,None]
        hd=np.repeat((np.arange(m.h)<22)[:,None],m.w,1)[...,None]; fg=np.where(hd,np.array([190,180,165]),np.array([232,228,222])); rgb=rgb*(1-cov[...,None])+fg*cov[...,None]
        new=quant(m,rgb,al); ch=np.zeros(new.shape,bool)
        for (x0,y0,x1,y1) in boxes: ch[y0:y1,x0:x1]=1
        put(m,np.where(ch|(o>0),new,px))
    redo(23,[('외교 범례',3,11.5,17,100,'l')],[(0,0,100,23)])
    for s,cx in (('적대',28),('중립',88),('맹우',148)): lg(23,s,cx)
    redo(24,[('군단 범례',3,11.5,17,100,'l')]+[(s,23+44*(i%4),34+20*(i//4),15,20,'l') for i,s in enumerate('12345678')],[(0,0,100,23)]+[(21+44*i,23,42+44*i,64) for i in range(4)])
    redo(26,[('전역 범례',3,11.5,17,100,'l'),('발령',24,34,15.5,36,'l'),('동맹',84,34,15.5,36,'l'),('종속',144,34,15.5,35,'l'),('보류',24,54,15.5,36,'l'),('적대',84,54,15.5,36,'l')],
         [(0,0,100,23),(21,24,62,44),(80,24,122,44),(140,24,180,44),(21,44,62,64),(80,44,122,64)])
def lg(j,s,cx):
    """외교 범례의 색판 위 글자: 판 빛깔은 같은 줄 양 끝 색으로"""
    m=E(255)[j]; T=DONE[-1][1].astype(int).copy(); p=palette(m); c=p[T].astype(float); c[...,3]=np.minimum(c[...,3]*255/128,255)
    x0,x1=cx-24,cx+24; y0,y1=43,62
    edge=c[y0:y1,x0-1:x0]; c[y0:y1,x0:x1]=edge
    cov,d=place((m.h,m.w),[(s,cx,52.5,15.5,44,'c')],'EB'); o=np.clip(1.9-d,0,1)
    al=np.maximum(c[...,3],o*255); rgb=c[...,:3]*(1-o[...,None])+12*o[...,None]; rgb=rgb*(1-cov[...,None])+np.array([232,228,222])*cov[...,None]
    new=quant(m,rgb,al); ch=o>0; ch[y0:y1,x0:x1]=1; DONE.pop(); put(m,np.where(ch,new,T))
BGM='삼국지 속초|맹아|추도의 정|위광|변천|원소|조조|손권/<고·이케 편곡판>|유표/<황하~양자강·이케 편곡판>|마등|유비|맹획|담론풍발|현군/<간과의 교전·이케 편곡판>|용왕매진|귀기|공세|기염|요새|포획|담판|비연|총애|성취|모략|애가|이왕|우애|황위|석음|연식'
def g157(lo=0,hi=99):
    for j,s in enumerate(BGM.split('|')):
        if not lo<=j<hi: continue
        L=s.split('/')
        if len(L)==1: t=s if len(s.replace(' ',''))>3 else '  '.join(s); panel(157,j,[(t,121,165,20,150,'c')],(32,153,212,178),(205,205,205),ol=(20,20,20),th=100,ow=1.2,grow=3)
        else:
            c=panel(157,j,[('  '.join(L[0]),121,152,18,100,'c')],(70,141,172,163),(205,205,205),ol=(20,20,20),th=100,ow=1.2,grow=3); DONE.pop()
            panel(157,j,[(L[1],121,171,13.5,200,'c')],(14,162,228,182),(205,205,205),ol=(20,20,20),th=100,ow=1,grow=2,ft='B',src=c)
            m=E(157)[j]; n=quant(m,c[...,:3],c[...,3]); q=DONE[-1][1].copy(); q[139:162]=n[139:162]; DONE.pop(); put(m,q)
g157a=lambda:g157(0,8)
g157b=lambda:g157(8,16)
g157c=lambda:g157(16,24)
g157d=lambda:g157(24,32)
def glogo():
    """로고는 원본 그대로 두고, 바로 아래 배경(141.3)에 작은 자막 한 줄. 드문 색 번호 12개를 회색 단계로 바꿔 씀"""
    sys.path.insert(0,'work/tools'); import subrender as R
    m=E(141)[3]; px=pixels(m)[:m.h,:m.w].copy(); pal=palette(m).astype(float).copy(); n=np.bincount(px.ravel(),minlength=256); rare=np.argsort(n)[:12]
    fa,oa,top=R.render_line('역사 시뮬레이션 게임  삼국지 X'); h,w=fa.shape; x,y=(m.w-w)//2,272
    c=pal[px][...,:3]; keep=np.setdiff1d(np.arange(256),rare)
    z=np.isin(px,rare); D=((c[z][:,None]-pal[keep][None,:,:3])**2).sum(-1); px[z]=keep[D.argmin(1)]
    for k,i in enumerate(rare): pal[i]=[255*k/11]*3+[pal[:,3].max()]
    r=c[y:y+h,x:x+w]; r=r*(1-oa[...,None])+10*oa[...,None]; r=r*(1-fa[...,None])+245*fa[...,None]
    q=((r.reshape(-1,1,3)-pal[None,:,:3])**2).sum(-1).argmin(1).reshape(h,w); px[y:y+h,x:x+w]=np.where(oa>.02,q,px[y:y+h,x:x+w])
    raw=pal.astype('u1')[CS]; put(m,px); OUT[m.pal]=raw.tobytes(); DONE.clear()
    c=pal[px]; c[...,3]=255; view(c).save('work/shots/l.png')
ALL=[gcoin,g117a,g117b,g98,g96,g130,g131,g145a,g145b,gbig,gpanel,g157]
if __name__=='__main__':
    nm=sys.argv[1]; f=globals()[nm]; f(); it=[]
    for m,px in DONE:
        c=palette(m)[px].astype(float); c[...,3]=np.minimum(c[...,3]*255/128,255); a=view(rgba(m)); b=view(c); g=Image.new('RGB',(a.width,a.height*2+1)); g.paste(a,(0,0)); g.paste(b,(0,a.height+1)); it.append((str(m.j),g))
    pickle.dump(OUT,open('work/trans/gfx_%s.pkl'%nm,'wb')); print(nm,len(it),sheet(it,nm))
