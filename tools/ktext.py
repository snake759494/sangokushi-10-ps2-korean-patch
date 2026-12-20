# -*- coding: utf-8 -*-
"""한국어 표기 -> 본문 바이트. 표기: ⏎ ¶ {태그} [정중/평어] <은><이><을><과><으><이->"""
import sys,os,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from codec import *
from font import CODE
JOSA={'은':1,'는':1,'이':2,'가':2,'을':3,'를':3,'과':4,'와':4,'으':5,'으로':5,'로':5,'이-':6,'아':7,'야':7}
TAGR=re.compile(r'\{[^{}]*\}')
class TE(Exception): pass
def tagbytes(t):
    """show() 가 만든 태그의 역변환"""
    t=t[1:-1]
    if re.fullmatch(r'\d*[A-Za-z]',t): return b'\2\x96'+t.encode()
    if t[0]=='M': return b'\x01C'+struct.pack('<H',int(t[1:]))
    if t[0]=='J' : return b'\x01J'+struct.pack('<H',int(t[1:]))
    if t[:2]=='S:': return b'\x01S'+bytes.fromhex(t[2:])
    if t[0]=='S' : return b'\x01S\x02\xca'+t[1:].encode('latin1')
    if t[0]=='?': return b'\5\5\4'+bytes.fromhex(t[1:])
    if t[0]=='V': return b'\2'+bytes.fromhex(t[1:])
    if t[0]=='L': return bytes.fromhex(t[1:])
    if t[0]=='B': return bytes.fromhex(t[1:])
    if t[0]=='E': return b'\x1b'+bytes.fromhex(t[2:])
    if t[0]=='U': return bytes.fromhex(t[2:])
    if re.fullmatch(r'\d*[A-Za-z]',t): return b'\2\x96'+t.encode()
    raise TE('태그 '+t)
T1=[]; T1I={}
def set_t1(s):
    T1[:]=list(s); T1I.clear(); T1I.update({c:bytes([0xa0+i]) for i,c in enumerate(s)})
def ch(c):
    if c in T1I: return T1I[c]
    if c in CODE: return CODE[c]
    if c=='\n' or c=='⏎': return b'\n'
    if c=='¶': return b'\5\5\5'
    if ' '<=c<='~': return c.encode()
    if c=='·': c='・'
    b=c.encode('cp932')
    if len(b)!=2 or b>=b'\x88\x9f': raise TE('글자 '+c)
    return b
def enc(s,tone=b'\x0e',pair=None):
    """pair(a,b)->매크로 호출 바이트 또는 None"""
    o=[];i=0
    while i<len(s):
        c=s[i]
        if c=='{': j=s.index('}',i)+1;o.append(tagbytes(s[i:j]));i=j
        elif c=='[':
            j=s.index(']',i); a,b=s[i+1:j].split('/'); r=pair and pair(tone,a,b)
            o.append(r if r else tone+enc(a)+b'\x11'+enc(b)+b'\x12'); i=j+1
        elif c=='<' and re.match(r'<[^>]{1,2}->|<[^>]{1,2}>',s[i:]):
            j=s.index('>',i); k=s[i+1:j]
            if k not in JOSA: raise TE('조사 '+k)
            o.append(bytes([0x13,JOSA[k]])+(ch('로') if JOSA[k]==5 else b'')); i=j+1
        else: o.append(ch(c));i+=1
    return b''.join(o)
def pack(msgs):
    """오프셋 공유(같은 내용)하며 284번 항목 생성"""
    seen={};body=bytearray();off=[];base=2+4*len(msgs)
    for m in msgs:
        if m not in seen: seen[m]=len(body);body+=m
        off.append(base+seen[m])
    return struct.pack('<H',len(msgs))+struct.pack('<%dI'%len(off),*off)+bytes(body)
