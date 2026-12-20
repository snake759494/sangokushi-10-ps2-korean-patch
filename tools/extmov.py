# 원본에서 동영상 m0~m4를 work/mov에 꺼낸다(자막을 다시 만들 때만 필요)
import struct,os
os.makedirs('work/mov',exist_ok=True); f=open('Sangokushi X (Japan).iso','rb'); B=1000338*2048; f.seek(B); h=f.read(2048)
for i in range(5):
    o,s=struct.unpack_from('<II',h,16+8*i); f.seek(B+o); open(f'work/mov/m{i}.pss','wb').write(f.read(s))
