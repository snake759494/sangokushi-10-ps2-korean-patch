# -*- coding: utf-8 -*-
"""결과 ISO 조립: ELF 제자리, GAMEDATA.BIN 은 빈 영역(LBA 5000~)으로 재배치"""
import sys,os,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
SRC=os.path.join(R,'Sangokushi X (Japan).iso'); OUT=os.path.join(R,'Sangokushi X (Korean).iso')
ELF_LBA,GD_LBA,GD_SIZE=754,1249174,407961600
def ensure():
    if not os.path.exists(OUT) or os.path.getsize(OUT)!=os.path.getsize(SRC): shutil.copyfile(SRC,OUT)
def dirrec(f,name):
    """루트 디렉터리에서 이름의 레코드 오프셋"""
    f.seek(16*2048+156); r=f.read(34); lba,sz=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
    f.seek(lba*2048); d=f.read(sz); i=d.index(name)
    return lba*2048+i-33
def setrec(f,name,lba=None,size=None):
    o=dirrec(f,name); f.seek(o); r=bytearray(f.read(34))
    if lba is not None: struct.pack_into('<I',r,2,lba); struct.pack_into('>I',r,6,lba)
    if size is not None: struct.pack_into('<I',r,10,size); struct.pack_into('>I',r,14,size)
    f.seek(o); f.write(r)
def patch_elf(e,seg,base=0xF0000):
    e=bytearray(e); o=0x6dd800
    assert len(seg)<=0x800,len(seg)
    e=e[:o]+seg+b'\0'*(-len(seg)%16)
    struct.pack_into('<I',e,32,0); struct.pack_into('<HHH',e,46,0,0,0)
    struct.pack_into('<8I',e,52+32,1,o,base,base,len(e)-o,len(e)-o,7,0x10)
    return bytes(e)
def write(elfb=None,ents=None):
    """ents: {항목번호: 새 바이트}. 항목은 제자리에 들어가면 제자리, 아니면 파일 끝에 덧붙임"""
    ensure()
    with open(OUT,'r+b') as f:
        if elfb:
            assert len(elfb)<=3516*2048; f.seek(ELF_LBA*2048); f.write(elfb.ljust(3516*2048,b'\0')); setrec(f,b'SLPM_658.91;1',size=len(elfb))
        if ents:
            t=toc(); end=GD_SIZE
            for i,b in sorted(ents.items()):
                o,s=t[i]; nxt=min([x[0] for x in t if x[0]>o]+[GD_SIZE]); 
                if len(b)>nxt-o: raise SystemExit('항목 %d 가 자리(%d)보다 큼: %d'%(i,nxt-o,len(b)))
                f.seek(GD_LBA*2048+o); f.write(b)
                f.seek(GD_LBA*2048+16+8*i); f.write(struct.pack('<II',o,len(b)))
