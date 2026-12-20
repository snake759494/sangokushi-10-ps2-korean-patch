# -*- coding: utf-8 -*-
"""전개 엔진 확장 코드(0xF0000 적재): 1바이트 한글, 조사, 말투 선택"""
import keystone,struct
BASE=0xF0000
READ,UNREAD,PUT,EVAL=0x19D820,0x19D990,0x19D890,0x19EA70
TEXT=0xAB4980
ks=keystone.Ks(keystone.KS_ARCH_MIPS,keystone.KS_MODE_MIPS64)
def asm(src,base):
    """라벨 지원 간이 어셈블러(명령 하나=4바이트, 지연 슬롯 직접 작성)"""
    ls=[];lab={};pc=base
    for l in src.split('\n'):
        l=l.split('#')[0].strip()
        if not l: continue
        if l.endswith(':'): lab[l[:-1]]=pc;continue
        op,*r=l.split(None,1);r=r[0] if r else ''
        ls.append((pc,op,[x.strip() for x in r.split(',')] if r else []));pc+=4
    REG={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
    R=lambda x:REG[x]
    def V(x):
        if x in lab: return lab[x]
        return eval(x,{},dict(lab,hi=lambda a:(a+0x8000)>>16,lo=lambda a:a&0xffff,TEXT=TEXT))
    out=[]
    I={'addiu':9,'lw':35,'sw':43,'lbu':36,'sb':40,'lhu':37,'sltiu':11,'slti':10,'andi':12,'ori':13,'ld':55,'sd':63,'xori':14}
    S={'addu':33,'subu':35,'or':37,'sltu':43,'and':36,'daddu':45}
    for pc,op,a in ls:
        if op=='nop': w=0
        elif op in('lw','sw','lbu','sb','lhu','ld','sd'):
            o,b=a[1].rsplit('(',1);w=I[op]<<26|R(b[:-1])<<21|R(a[0])<<16|(V(o or '0')&0xffff)
        elif op in I: w=I[op]<<26|R(a[1])<<21|R(a[0])<<16|(V(a[2])&0xffff)
        elif op=='lui': w=15<<26|R(a[0])<<16|(V(a[1])&0xffff)
        elif op in S: w=R(a[1])<<21|R(a[2])<<16|R(a[0])<<11|S[op]
        elif op=='sll': w=R(a[1])<<16|R(a[0])<<11|V(a[2])<<6
        elif op=='move': w=R(a[1])<<21|R(a[0])<<11|45
        elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|(V(a[0])>>2)&0x3ffffff
        elif op=='jr': w=R(a[0])<<21|8
        elif op in('beq','bne'): w=(4 if op=='beq' else 5)<<26|R(a[0])<<21|R(a[1])<<16|((V(a[2])-pc-4)>>2)&0xffff
        elif op=='b': w=4<<26|((V(a[0])-pc-4)>>2)&0xffff
        else: raise ValueError(op)
        out.append(w)
    return struct.pack('<%dI'%len(out),*out),lab
def h(s): return bytes.fromhex(s)
# 말투 판정 목록: (조건식, 결과) 1=정중 2=평어 3=여성이면 정중
J=h('020b36043d31')
def eq(v,n): return h(v)+b'\x04='+(h(n) if n[:2]=='02' else n.encode())
AND=b'\x06&';OR=b'\x06|'
B,C='020b36','020c36'
L112=[(J,2),(eq('020bd4','0'),1),(eq('02e5020c','0')+OR+eq('020cd4','0'),3),
 (eq(B,'2')+AND+eq(C,'36'),1),(eq(B,'2')+AND+eq(C,'1'),3),(eq(B,'36')+AND+eq(C,'2'),3),(eq(B,'36')+AND+eq(C,'1'),3),
 (h('02d0020b020c')+AND+h('02d6020c020b'),1),(h('02dc020b020c')+OR+h('02d4020b020c'),3),(h('02db020b020c'),1),
 (h('02d1020b020c')+AND+eq(B,'137'),1),(h('02d1020b020c')+AND+h('020bcb'),1),(h('02d1020b020c'),3),
 (eq('02dd020b020c','0'),3),(h('020bcc'),3),(h('020ccc'),1),(h('02d8020b020c'),3),(h('02d9020b020c'),1),
 (h('02d7020b020c')+AND+h('02e1020b020c')+b'\x04}30',1),(b'1',3)]
L114=[(J,2),(b'1',3)]
L127=[(J,2),(eq('020bd4','0'),1),(b'1',3)]
SRC='''
one:                      # a0=ctx a1=byte(0xA0~0xDF)
 addiu sp,sp,-0x20
 sd ra,0(sp)
 sd a0,8(sp)
 addiu v0,a1,-0xA0
 sll v0,v0,1
 lui v1,hi(T1)
 addiu v1,v1,lo(T1)
 addu v0,v0,v1
 sd v0,0x10(sp)
 jal PUT
 lbu a1,0(v0)
 ld a0,8(sp)
 ld v0,0x10(sp)
 jal PUT
 lbu a1,1(v0)
 ld ra,0(sp)
 jr ra
 addiu sp,sp,0x20
ctl:                      # s2=ctx v1=byte, 프레임 sp+0x40~0x7f 사용 가능
 addiu v0,zero,0x13
 beq v1,v0,josa
 addiu v0,zero,0x11
 beq v1,v0,skipend
 addiu v0,v1,-0x0e
 sltiu v0,v0,3
 bne v0,zero,tone
 nop
ret:
 j 0x19e328
 nop
skipend:
 b skip
 addiu s0,zero,0x12
tone:
 addiu v0,v1,-0x0e
 sll v0,v0,2
 lui v1,hi(LT)
 addu v1,v1,v0
 lw s0,lo(LT)(v1)
 lw v0,0xf0c(s2)
 sw v0,0x40(sp)
tl:
 lw v0,0(s0)
 lui v1,hi(TEXT)
 addiu v1,v1,lo(TEXT)
 subu v0,v0,v1
 sw v0,0xf0c(s2)
 jal EVAL
 move a0,s2
 bne v0,zero,hit
 nop
 b tl
 addiu s0,s0,8
hit:
 lw v1,4(s0)
 addiu v0,zero,3
 bne v1,v0,tdone
 nop
 lui v0,hi(FEM)
 addiu v0,v0,lo(FEM)
 lui v1,hi(TEXT)
 addiu v1,v1,lo(TEXT)
 subu v0,v0,v1
 sw v0,0xf0c(s2)
 jal EVAL
 move a0,s2
 sltiu v0,v0,1
 addiu v1,v0,1
tdone:
 lw v0,0x40(sp)
 sw v0,0xf0c(s2)
 addiu v0,zero,1
 beq v1,v0,ret
 addiu s0,zero,0x11
skip:                     # s0 = 찾을 바이트
 jal READ
 move a0,s2
 beq v0,s0,ret
 addiu v1,zero,2
 beq v0,v1,sk1
 addiu v1,zero,1
 bne v0,v1,skip
 nop
 jal READ
 move a0,s2
 jal READ
 move a0,s2
sk1:
 jal READ
 move a0,s2
 b skip
 nop
josa:
 jal READ
 move a0,s2
 sll t3,v0,2
 lw t0,0xf18(s2)
 lw t1,0xf1c(s2)
 move t2,zero             # 마지막 글자
jl:
 sltu v0,t0,t1
 beq v0,zero,jd
 nop
 lbu v0,0(t0)
 addiu t0,t0,1
 addiu v1,zero,0x1b
 beq v0,v1,jesc
 sltiu v1,v0,0x81
 bne v1,zero,jone
 addiu v1,v0,-0xA0
 sltiu v1,v1,0x40
 bne v1,zero,jone
 lbu v1,0(t0)
 addiu t0,t0,1
 sll v0,v0,8
 or v0,v0,v1
 ori v1,zero,0x8165       # 닫는 따옴표·괄호류(8165~817A)는 건너뜀
 sltu v1,v0,v1
 bne v1,zero,jset
 ori v1,zero,0x817b
 sltu v1,v0,v1
 bne v1,zero,jl
 nop
jset:
 b jl
 move t2,v0
jone:
 sltiu v1,v0,0x30
 bne v1,zero,jl
 nop
 b jl
 move t2,v0
jesc:
 lbu v0,0(t0)
 addiu t0,t0,1
 sltiu v1,v0,0x40
 bne v1,zero,jesc
 addiu v1,zero,0x5b
 beq v0,v1,jesc
 nop
 b jl
 nop
jd:
 ori v0,zero,0x824f       # 전각 숫자 -> 반각
 subu v0,t2,v0
 sltiu v1,v0,10
 beq v1,zero,j1
 nop
 addiu t2,v0,0x30
j1:
 addiu v0,t2,-0x30
 sltiu v1,v0,10
 beq v1,zero,j2
 nop
 lui v1,hi(DIG)
 addu v1,v1,v0
 b jk
 lbu t2,lo(DIG)(v1)
j2:
 ori v0,zero,LL
 sltu v1,t2,v0
 beq v1,zero,j3
 nop
 b jk
 move t2,zero
j3:
 ori v0,zero,OO
 sltu v1,t2,v0
 bne v1,zero,jk
 addiu t2,zero,1
 ori v0,zero,EE
 lui v1,0
 addiu t2,zero,2
jk:                       # t2: 0 받침 없음 1 ㄹ 2 그 밖
 lui v1,hi(JT)
 addu v1,v1,t3
 addiu v1,v1,lo(JT)
 addiu v0,zero,20         # 5번(으로): ㄹ 은 없음 취급
 bne t3,v0,jp
 nop
 addiu v0,zero,1
 bne t2,v0,jp
 nop
 move t2,zero
jp:
 bne t2,zero,jq
 nop
 addiu v1,v1,2
jq:
 lbu a1,0(v1)
 beq a1,zero,ret
 nop
 sd v1,0x40(sp)
 jal PUT
 move a0,s2
 ld v1,0x40(sp)
 lbu a1,1(v1)
 jal PUT
 move a0,s2
 b ret
 nop
'''
def build(code,t1,thr):
    """code: 글자->2바이트 코드, t1: 64글자(0xA0~0xDF), thr=(ㄹ 시작,그밖 시작,끝)"""
    src=SRC
    for k,v in dict(READ=READ,PUT=PUT,EVAL=EVAL).items(): src=src.replace('jal '+k,'jal '+hex(v))
    src=src.replace('zero,LL','zero,'+hex(thr[0])).replace('zero,OO','zero,'+hex(thr[1])).replace('zero,EE','zero,'+hex(thr[2]))
    data=bytearray();lab={}
    n=sum(1 for l in src.split('\n') if l.split('#')[0].strip() and not l.split('#')[0].strip().endswith(':'))*4
    D=BASE+n
    def put(name,b,al=8):
        while len(data)%al: data.append(0)
        a=D+len(data);data.extend(b)
        if name: lab[name]=a
        return a
    put('T1',b''.join(code[c] for c in t1))
    put('DIG',bytes([2,1,0,2,0,0,2,1,1,0]))
    J=[('',''),('은','는'),('이','가'),('을','를'),('과','와'),('으',''),('이',''),('아','야')]
    put('JT',b''.join((code[x] if x else b'\0\0') for p in J for x in p))
    put('FEM',h('020bcb')+b'\0')
    ls=[]
    for L in(L112,L114,L127):
        es=[(put(None,e+b'\0',1),a) for e,a in L]
        ls.append(put(None,b''.join(struct.pack('<II',*x) for x in es)))
    put('LT',struct.pack('<3I',*ls))
    for k,v in sorted(lab.items(),key=lambda x:-len(x[0])):
        import re
        src=re.sub(r'\b(hi|lo)\(%s\)'%k,lambda m:m.group(1)+'(%d)'%v,src)
    c,l=asm(src,BASE); assert len(c)==n
    return c+bytes(data),l
if __name__=='__main__':
    import collections
    b,l=build(collections.defaultdict(lambda:b'\x88\x9f'),'가'*64,(0x8d00,0x8e00,0x94fd));print(len(b),{k:hex(v) for k,v in l.items()})
