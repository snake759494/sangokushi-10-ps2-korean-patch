import sys; sys.path.insert(0,'work/tools')
from mips import *
for a in range(0x100000,0x630000,4):
    x=w(a)
    if x>>26 in(0xa,0xb) and 0x50<=(x&0xffff)<=0x110:
        for b in range(a,a+40,4):
            if (w(b)&0xfc1fffff)==0x00000008 and (w(b)>>21&31)!=31: print(hex(a),'n=',hex(x&0xffff),'jr',hex(b)); break
