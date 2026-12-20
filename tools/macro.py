# -*- coding: utf-8 -*-
"""말투 매크로 평가: 매크로 번호 -> (정중, 평어, 노장, 장비) 글. 표준 말투 나무가 아니면 None"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from codec import *
MS=msgs(ent(284)); C={}
def toks(i):
    if i not in C: C[i]=lex(MS[i])
    return C[i]
class NS(Exception): pass
def ev(e,env):
    """조건식 평가. env: dict"""
    h=e.hex()
    # 항 분해
    s=e; parts=[];op=None;i=0
    res=None
    while i<len(s):
        j=i
        L=opnd(s,i); a=s[i:i+L]; i+=L; cmpr=None
        if i<len(s) and s[i]==4:
            o=s[i+1]; i+=2; L=opnd(s,i); cmpr=(o,s[i:i+L]); i+=L
        v=atom(a,cmpr,env)
        res=v if res is None else ((res and v) if op=='&' else (res or v))
        if i<len(s): assert s[i]==6,s[i:]; op=chr(s[i+1]); i+=2
    return res
def atom(a,c,env):
    k=a.hex()+(('%02x'%c[0]+c[1].hex()) if c else '')
    if k in env: return env[k]
    g=a.hex()
    if g in('020b36','020c36','020d36','020e36'):  # 인물 번호 비교
        if c and c[1]==b'1' and g=='020b36': return env['jang']
        return False
    raise NS(k)
def run(i,env,depth=0):
    """문장 i 를 env 로 전개 -> 글(바이트 조각 목록)"""
    if depth>12: raise NS('깊이')
    t=toks(i); p=0; out=[]
    def skip_block(p):
        """p 부터 블록 하나(끝 표시 포함)를 건너뜀"""
        while True:
            k,b=t[p]; p+=1
            if k=='cond': p=skip_block(p); 
            elif k=='end': return p
    # 문법: block := {cond block}* txt end
    while p<len(t):
        k,b=t[p]; p+=1
        if k=='cond':
            if ev(b[3:],env): continue
            p=skip_block(p)
        elif k=='end': return out
        elif k=='jmp': return out+run(b[2]|b[3]<<8,env,depth+1)
        elif k=='mac': out+=run(b[2]|b[3]<<8,env,depth+1)
        elif k=='sel': raise NS('sel')
        elif k=='var': out.append(('var',b))
        else: out.append((k,b))
    raise NS('끝')
def base(**kw):
    e={'jang':False,'02e5020c':True,'02e5020b':True,'02e5020d':True,'020cd4':True,'020bd4':True,'020bcc':False,'020ccc':False,'020bcb':False,'020ccb':False,'020bc9':False,'020cc9':False,'020b753d36':False,'020c753d36':False,
       '020b583d30':False,'020b583d31':True,'020b583d32':False,'020b583d33':False,'020b783e253539':False}
    for f in range(0xd0,0xe5):
        for x,y in(('0b','0c'),('0c','0b')): e['02%02x02%s02%s'%(f,x,y)]=False
    e['02e1020b020c7d253330']=False; e['02c9253530']=True
    e.update(kw); return e
RUDE=base(); POL=base(); POL['020bd4']=False
OLD=base(); OLD['020b783e253539']=True; JANG=base(jang=True)
def s(x):
    o=[]
    for k,b in x:
        o.append(show(b) if k!='nl' else '\n')
    return ''.join(o)
def forms(i):
    try: return tuple(s(run(i,e)) for e in (POL,RUDE,OLD,JANG))
    except (NS,IndexError) as ex: return 'X:'+str(ex)
if __name__=='__main__':
    import collections
    use=collections.Counter()
    for i,m in enumerate(MS):
        if i<1180: continue
        for k,b in toks(i):
            if k=='mac': use[b[2]|b[3]<<8]+=1
    print(len(use))
    for i,n in sorted(use.items()): print(i,n,forms(i))
