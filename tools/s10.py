import struct,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W=os.path.join(R,'work')
def toc():
    f=open(os.path.join(W,'iso','gamedata.bin'),'rb'); n=struct.unpack('<I',f.read(16)[4:8])[0]
    return [struct.unpack('<II',f.read(8)) for _ in range(n)]
def ent(i):
    o,s=toc()[i]; f=open(os.path.join(W,'iso','gamedata.bin'),'rb'); f.seek(o); return f.read(s)
def elf(): return open(os.path.join(W,'iso','elf.bin'),'rb').read()
def msgs(d):
    n,=struct.unpack_from('<H',d); o=list(struct.unpack_from('<%dI'%n,d,2))+[len(d)]
    return [d[o[i]:o[i+1]] for i in range(n)]
