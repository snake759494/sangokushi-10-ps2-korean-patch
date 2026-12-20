import sys;sys.path.insert(0,'work/tools')
import emu
T=[(2048,3096580),(3100672,11812868),(14915584,41074692),(55992320,91062276),(147056640,200966148)]
for a,b in zip(sys.argv[1::2],sys.argv[2::2]):
    a=int(a);b=int(b); emu.w32(0x19ef710+8*a,T[b][0]); emu.w32(0x19ef714+8*a,T[b][1])
