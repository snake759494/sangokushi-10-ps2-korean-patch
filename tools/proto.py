import sys;sys.path.insert(0,'work/tools')
from ktext import *; import font,engine,iso
from codec import lex
COMMON='이다는가을에한지로은의고기하습니그를도사있인어나시자정대장서리해보수무아라성병부군력전과일면스것으게만세상'
C2=COMMON+'합주공원요여제비조';t=''.join(dict.fromkeys(C2))[:64]; t+=''.join(c for c in font.KS if c not in t)[:64-len(t)]
def elf_engine(e,seg,lab):
    e=bytearray(e)
    def w(v,*xs):
        for i,x in enumerate(xs): struct.pack_into('<I',e,v-0x100000+0x80+4*i,x)
    J=lambda a,l=0:(2|l)<<26|a>>2&0x3ffffff
    w(0x19DF84,J(lab['one'],1))            # 1바이트 글자
    w(0x19DF44,0x2a4200a0)                 # slti v0,s2,0xA0
    w(0x19E0D4,J(lab['ctl']),0)            # 새 제어코드
    return iso.patch_elf(e,seg)
if __name__=='__main__':
    set_t1(t); seg,lab=engine.build(font.CODE,t,font.THR); print('코드',len(seg))
    m=msgs(ent(284)); n=0
    bad=sum(b''.join(b for _,b in lex(d))!=d for d in m)
    for i,d in enumerate(m):
        ks=[k for k,_ in lex(d)]
        if i<1180 or not set(ks)<={'txt','end','esc','col'} : 
            # 원문 유지: 1바이트 가나가 깨지므로 시험용
            continue
        m[i]=enc('%d번<은> [정중합니다/평어하네] 관우<으로> 말<으로> 성<이->다 %d<을> {9x}꿰뚫{d}<이>¶'%(i,i)); n+=1
    b=pack(m); print(n,bad,len(b))
    e=elf_engine(elf(),seg,lab)
    iso.ensure()
    iso.write(e,{282:font.build(),284:b[:1851392]})
