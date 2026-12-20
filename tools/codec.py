# -*- coding: utf-8 -*-
"""삼국지10 본문(284번) 코덱. 바이트 <-> 토큰 <-> 태그 문자열(무손실)"""
import re,sys,os,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
H={};K={}
for b in list(range(0xa6,0xb0))+list(range(0xb1,0xde)):
    k=unicodedata.normalize('NFKC',bytes([b]).decode('cp932')); K[bytes([b])]=k
    for m,c in((0xde,'\u3099'),(0xdf,'\u309a')):
        z=unicodedata.normalize('NFC',k+c)
        if len(z)==1: K[bytes([b,m])]=z
hira=lambda s:''.join(chr(ord(c)-0x60) if 0x30a1<=ord(c)<=0x30f6 else c for c in s)
for b,k in K.items(): H[b]=hira(k)
def lead(b): return 0x81<=b<=0x9f or 0xe0<=b<=0xfc
def evar(d,i):
    """d[i]==2: 변수 하나의 길이 (함수 인자 포함)"""
    c=d[i+1]
    if c==0x96: return 2+len(re.match(rb'\d*[A-Za-z]',d[i+2:i+8]).group())
    if c<0x83: return 3
    if c<0x96: return 2
    if c in(0xcc,0xcd,0xce): return 2
    n=2
    if c in(0xc9,0xca): return n+opnd(d,i+n)
    if c in ONE: return n+2
    if 0xd0<=c<=0xe4: return n+4
    return n
ONE={0xdf,0xe5,0xe6,0xe8,0xe9}
def expr(d,i):
    s=i
    while 1:
        i+=opnd(d,i)
        while d[i]==3: i+=2+opnd(d,i+2)
        if d[i]==4:
            i+=2+opnd(d,i+2)
            while d[i]==3: i+=2+opnd(d,i+2)
        if d[i]==6 and d[i+1] in b'&|': i+=2; continue
        return i-s
def opnd(d,i):
    if d[i]==2: return evar(d,i)
    m=re.match(rb'%?\d+',d[i:i+8]); return len(m.group()) if m else 0
def lex(d):
    """토큰: txt var col mac jmp sel cond(05 05 04 식 05 05) end(05 05 05) nl esc ctl"""
    t=[];i=0;n=len(d);s=None
    def fl(e):
        nonlocal s
        if s is not None and e>s: t.append(('txt',d[s:e]))
        s=None
    while i<n:
        b=d[i]
        if d[i:i+3]==b'\5\5\5': fl(i);t.append(('end',d[i:i+3]));i+=3
        elif d[i:i+3]==b'\5\5\4':
            fl(i); L=3+expr(d,i+3); t.append(('cond',d[i:i+L])); i+=L
        elif b==2:
            fl(i);L=evar(d,i)
            while i+L+1<n and d[i+L]==3: L+=2+opnd(d,i+L+2)
            t.append(('col' if d[i+1]==0x96 else 'var',d[i:i+L]));i+=L
        elif b==1:
            fl(i);c=d[i+1]
            if c in(0x43,0x4a): t.append(('mac' if c==0x43 else 'jmp',d[i:i+4]));i+=4
            elif c==0x53: L=2+evar(d,i+2);t.append(('sel',d[i:i+L]));i+=L
            else: raise ValueError((c,i))
        elif b==0x1b: fl(i);t.append(('esc',d[i:i+2]));i+=2
        elif b in(0x1c,0x1d): fl(i);L=2 if d[i+1]!=0x5b else 3;t.append(('lnk',d[i:i+L]));i+=L
        elif b<0x20 and b!=10: fl(i);t.append(('ctl',d[i:i+1]));i+=1
        else:
            if s is None:s=i
            i+=2 if lead(b) and i+1<n else 1
    fl(n);return t
def txt(b,mode):
    o=[];i=0;T=K if mode==1 else H
    while i<len(b):
        c=b[i]
        if c==10:o.append('\n');i+=1
        elif lead(c) and i+1<len(b):
            try:
                ch=b[i:i+2].decode('cp932'); assert not 0xe000<=ord(ch)<=0xf8ff
            except: ch='{U:%04X}'%(b[i]<<8|b[i+1])
            o.append(ch);i+=2
        elif 0xa6<=c<=0xdd and c!=0xb0:
            if b[i:i+2] in T and i+1<len(b): o.append(T[b[i:i+2]]);i+=2
            else:o.append(T[b[i:i+1]]);i+=1
        elif 0xa1<=c<=0xdf:o.append(bytes([c]).decode('cp932'));i+=1
        else:o.append(chr(c));i+=1
    return ''.join(o)
def tok(k,b,mode=0):
    if k=='txt':return txt(b,mode)
    if k=='esc':return '' if b[1] in b'HKk' else '{E:%02X}'%b[1]
    if k=='end':return '¶'
    if k=='mac':return '{M%d}'%(b[2]|b[3]<<8)
    if k=='jmp':return '{J%d}'%(b[2]|b[3]<<8)
    if k=='sel':return '{S%s}'%b[4:].decode('latin1') if b[3]==0xca else '{S:%s}'%b[2:].hex()
    if k=='cond':return '{?%s}'%b[3:].hex()
    if k=='col':return '{%s}'%b[2:].decode()
    if k=='var':return '{V%s}'%b[1:].hex()
    if k=='lnk':return '{L%s}'%b.hex()
    return '{B%s}'%b.hex()
def show(d):
    """사람이 읽는 꼴"""
    o=[];mode=0
    for k,b in lex(d):
        if k=='esc': mode=1 if b[1]==0x4b else 0
        o.append(tok(k,b,mode))
    return ''.join(o)
if __name__=='__main__':
    m=msgs(ent(284)); bad=0
    f=open('work/iso/msg.txt','w',encoding='utf-8')
    for i,d in enumerate(m):
        try:
            assert b''.join(b for _,b in lex(d))==d; f.write('%d\t%s\n'%(i,show(d).replace('\n','⏎')))
        except Exception as e:
            bad+=1; f.write('%d\t!!%r %s\n'%(i,e,d.hex(' '))); 
            if bad<12: print(i,repr(e),d[:60].hex(' '))
    print(len(m),'bad',bad)
