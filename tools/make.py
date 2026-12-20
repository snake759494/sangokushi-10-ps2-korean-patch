# -*- coding: utf-8 -*-
"""최종 조립: 원본 ISO 를 새로 복사해 글꼴·본문·실행파일·그림·역사무장을 모두 기록"""
import sys,os,glob,pickle,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
import font,engine,iso,mbuild,elfbuild,ktext
def elf_engine(e,lab):
    def w(v,*xs):
        for i,x in enumerate(xs): struct.pack_into('<I',e,v-0x100000+0x80+4*i,x)
    J=lambda a,l=0:(2|l)<<26|a>>2&0x3ffffff
    w(0x19DF84,J(lab['one'],1)); w(0x19DF44,0x2a4200a0); w(0x19E0D4,J(lab['ctl']),0)
def ent161():
    d=bytearray(ent(161)); ls=[l.rstrip('\n').split('|') for l in open('work/trans/ent161.tsv',encoding='utf-8')]
    for i,(a,b,c,t) in enumerate(ls):
        o=0x55+264*i
        for k,s in enumerate((a,b,c)): x=elfbuild.okstr(s); assert len(x)<=4; d[o+5*k:o+5*k+5]=x.ljust(5,b'\0')
        d[o+15:o+26]=elfbuild.sortkey(a+b)[:10].ljust(11,b'\0')
        x=elfbuild.okstr(t); assert len(x)<=152,(i,len(x))
        n=d.index(b'\0',o+26)-o-26; d[o+26:o+26+max(n+1,len(x)+1)]=x.ljust(max(n+1,len(x)+1),b'\0')
    return bytes(d)
def main(fresh=True):
    txt,t1,_=mbuild.build(); assert len(txt)<=2097152,len(txt)
    seg,lab=engine.build(font.CODE,t1,font.THR); seg=seg.ljust((len(seg)+15)//16*16,b'\0')
    e,pool,left,fail,mv=elfbuild.build(elf(),0xF0000+len(seg)); assert not fail,fail
    e=bytearray(e); elf_engine(e,lab); seg+=pool; assert len(seg)<0xE000
    o=0x6dd800; e=e[:o]+seg+b'\0'*(-len(seg)%16)
    struct.pack_into('<I',e,32,0); struct.pack_into('<HHH',e,46,0,0,0); struct.pack_into('<8I',e,52+32,1,o,0xF0000,0xF0000,len(e)-o,len(e)-o,7,0x10)
    f282=bytearray(font.build())
    for c in range(0xa6,0xe0): f282[0x1E20+144*c:0x1E20+144*c+144]=b'\0'*144
    out,src=iso.OUT,iso.SRC
    if fresh or not os.path.exists(out): shutil.copyfile(src,out)
    T=toc(); pos=T[284][0]; new={282:(T[282][0],bytes(f282)),161:(T[161][0],ent161()),284:(pos,txt)}
    p=(pos+len(txt)+2047)//2048*2048
    for i in(285,286,287): b=ent(i); p=max(p,T[i][0]) if i==285 else p; new[i]=(p,b); p=(p+len(b)+2047)//2048*2048
    size=p; base=iso.GD_LBA*2048; elba=iso.GD_LBA+size//2048+8
    with open(out,'r+b') as f:
        for i,(a,b) in new.items():
            f.seek(base+a); f.write(b); f.seek(base+16+8*i); f.write(struct.pack('<II',a,len(b)))
        n=0
        for g in glob.glob('work/trans/gfx_*.pkl'):
            for a,b in pickle.load(open(g,'rb')).items(): f.seek(base+a); f.write(bytes(b)); n+=1
        for k in range(5):
            m='work/trans/mov/m%d.pss'%k
            if os.path.exists(m):
                f.seek(1000338*2048+16+8*k); o,l=struct.unpack('<II',f.read(8)); b=open(m,'rb').read(); assert len(b)==l,m
                f.seek(1000338*2048+o); f.write(b); print('영상',k,l)
        iso.setrec(f,b'GAMEDATA.BIN;1',size=size)
        assert (elba*2048+len(e))<=os.path.getsize(src)
        f.seek(elba*2048); f.write(e); iso.setrec(f,b'SLPM_658.91;1',lba=elba,size=len(e))
    print('그림',n,'GAMEDATA',size,'ELF',len(e),'LBA',elba,'풀',len(pool),'미번역 화면 글자',len(left))
if __name__=='__main__': main('-q' not in sys.argv)
