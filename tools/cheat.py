import sys;sys.path.insert(0,'work/tools')
import emu
def wb(a,bs):
    for i,b in enumerate(bs):
        p=(a+i)&~3; s=8*((a+i)&3); v=emu.r32(p); emu.w32(p,(v&~(0xff<<s)&0xffffffff)|b<<s)
