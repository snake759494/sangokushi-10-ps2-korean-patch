"""여러 장면을 한 번에: python seq.py 이름 키/초/@ ... ('@' 마다 화면 저장) -> 한 장으로 이어 붙임"""
import sys,time;sys.path.insert(0,'work/tools')
import emu
from PIL import Image
n=sys.argv[1];k=0;fs=[]
for a in sys.argv[2:]:
    if a=='@': emu.snap('%s%d'%(n,k)); fs.append('work/shots/%s%d.png'%(n,k)); k+=1
    else:
        try: time.sleep(float(a))
        except ValueError: emu.press(*((a.split(':')[0],int(a.split(':')[1])) if ':' in a else (a,)))
ims=[Image.open(f).convert('RGB') for f in fs]
W,H=ims[0].size; s=640/W; w,h=640,int(H*s); c=2
out=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): out.paste(m.resize((w,h),Image.LANCZOS),(w*(i%c),h*(i//c)))
out.save('work/shots/%s.png'%n)
import os
for f in fs: os.remove(f)
