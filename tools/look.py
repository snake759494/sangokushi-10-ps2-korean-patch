import struct
e=open('work/iso/elf.bin','rb').read()
ph,=struct.unpack('<I',e[28:32]);n,=struct.unpack('<H',e[44:46])
print('entry',hex(struct.unpack('<I',e[24:28])[0]))
for i in range(n): print([hex(x) for x in struct.unpack('<8I',e[ph+32*i:ph+32*i+32])])
sh,=struct.unpack('<I',e[32:36]); print('shnum',struct.unpack('<HHH',e[46:52]))
f=open('work/iso/gamedata.bin','rb')
d=f.read(0x400)
for i in range(0,0x200,16): print(hex(i),d[i:i+16].hex(' '))
import re
for m in list(re.finditer(rb'[A-Za-z0-9_\\/:]{3,}\.[A-Za-z0-9]{2,4}',e))[:150]: print(hex(m.start()),m.group())
