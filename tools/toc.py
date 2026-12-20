import struct,collections
f=open('work/iso/gamedata.bin','rb'); h=f.read(16)
m,n,al,_=struct.unpack('<4sIII',h); t=[struct.unpack('<II',f.read(8)) for _ in range(n)]
for i,(o,s) in enumerate(t):
    f.seek(o); d=f.read(32); print(i,hex(o),s,d[:24].hex(' '),''.join(chr(c) if 32<=c<127 else '.' for c in d[:16]))
