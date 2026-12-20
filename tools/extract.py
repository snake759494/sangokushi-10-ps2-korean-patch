import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f=open(os.path.join(R,'Sangokushi X (Japan).iso'),'rb')
for n,l,s in [('elf.bin',754,7199152),('module.bin',500,411648),('gamedata.bin',1249174,407961600),('cnf.txt',290,80)]:
    f.seek(l*2048)
    with open(os.path.join(R,'work','iso',n),'wb') as o:
        while s:
            b=f.read(min(s,1<<24)); o.write(b); s-=len(b)
