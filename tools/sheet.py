import sys;sys.path.insert(0,'work/tools')
from gfx import *
e=int(sys.argv[1]);lo=int(sys.argv[2]);hi=int(sys.argv[3])
T=E(e);print(len(T)); X=0;Y=0;R=0;im=Image.new('RGB',(1300,2600),(60,0,90));d=ImageDraw.Draw(im)
for j in range(lo,hi):
    if j not in T: continue
    m=T[j]
    try: c=rgba(m).astype(float)
    except TypeError: print("?",j,m.w,m.h); continue
    if m.w>640: continue
    if X+m.w>1290: X=0;Y+=R+14;R=0
    a=c[...,3:]/255;bg=np.array([60,0,90]);q=(c[...,:3]*a+bg*(1-a)).clip(0,255).astype('u1')
    im.paste(Image.fromarray(q),(X,Y+11));d.text((X,Y),str(j),fill=(255,255,0));X+=max(m.w,22)+4;R=max(R,m.h)
im.crop((0,0,1300,min(2600,Y+R+14))).save('work/shots/sheet.png')
