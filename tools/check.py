# -*- coding: utf-8 -*-
"""번역 검사: python work/tools/check.py 01  (work/trans/job/j01.tsv <-> work/trans/ko/j01*.tsv)"""
import sys,os,re,glob,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
KS={bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)}
SYM=set('　、。，．・：；？！々〇ー／～…（）［］｛｝《》「」『』【】＋－×÷＝＜＞％＆＊＠☆★○●◎◇◆□■△▲▽▼※〒→←↑↓ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ①②③④⑤⑥⑦⑧⑨⏎')|{chr(c) for c in range(0x20,0x7f)}|set('０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ')
JO={'은','는','이','가','을','를','과','와','으로','로','이-','아','야'}
TAG=re.compile(r'\{k\d+\||\{[^{}|]*\}')
CALL={'M4','M46','M57','M68','M79','M31','M1091'}
def width(s):
    w=0;i=0
    s=re.sub(r'\{k\d+\|([^}]*)\}',r'\1',s); s=re.sub(r'<[^>]*>','가',s)
    for m in re.finditer(r'\{([^}]*)\}|(.)',s):
        t,c=m[1],m[2]
        if c: w+=1 if ord(c)<0x80 else 2
        elif t[0]=='V': w+=6
        elif t in CALL: w+=8
        elif t[0]=='M' and len(t)>1: w+=4 if t in('M0','M16','M29') else 8
        elif t in('내','내가'): w+=4
        elif t[0]=='U': w+=2
    return w
def alts(line):
    """괄호의 정중/평어 두 꼴"""
    return [re.sub(r'\[([^\[\]/]*)/([^\[\]]*)\]',lambda m:m[k+1],line) for k in(0,1)]
def wrap(t,w):
    """어절 단위 줄바꿈(줄 끝 문장부호 하나는 걸침 허용 안 함)"""
    out=[]
    for para in t.split('⏎'):
        cur=''
        for wd in para.split(' '):
            n=(cur+' '+wd) if cur else wd
            if cur and width(n)>w: out.append(cur);cur=wd
            else: cur=n
        out.append(cur)
    return out
def tagset(t):
    c=collections.Counter()
    for x in TAG.findall(t):
        x=x.strip('{}|')
        if x in('M0','M16','내','내가'): continue
        c[x]+=1
    return c
def check(ja,ko,kd):
    e=[]
    bad=sorted({c for c in re.sub(r'\{k\d+\||\{[^{}|]*\}|\}|<[^>]*>','',ko) if c not in KS and c not in SYM})
    if bad: e.append('쓸 수 없는 글자 '+''.join(bad))
    for j in re.findall(r'<([^>]*)>',ko):
        if j not in JO: e.append('조사 표식 <%s>'%j)
    jt,kt=tagset(re.sub(r'\[([^\[\]/]*)/([^\[\]]*)\]',r'\1',ja)),None
    for a in alts(ko):
        kt=tagset(a)
        if kt!=jt: e.append('태그 다름: 빠짐 %s 남음 %s'%(dict(jt-kt),dict(kt-jt))); break
    if re.search(r'\[[^\]/]*\]|\[[^\]]*/[^\]]*/|\[[^\]]*⏎|\[[^\]]*\[',ko): e.append('말투 괄호 모양')
    if ko.count('[')!=ko.count(']'): e.append('괄호 짝')
    if '[' in ko and '[' not in ja: e.append('원문에 없는 말투 괄호')
    m=re.search(r'(\{[VM][^}]*\}|\{(?:V|M)[^}]*\}\{d\})(은|는|이|가|을|를|과|와|으로|로)(?![가-힣])',ko)
    if m: e.append('태그 뒤 일반 조사: '+m[0])
    if not ko.strip(): e.append('빈 번역')
    if kd in 'dh' and ko.count('⏎')!=ja.count('⏎'): e.append('줄 수 %d≠%d'%(ko.count('⏎')+1,ja.count('⏎')+1))
    if kd=='d':
        lim=max([36]+[width(x) for a in alts(ja) for x in a.split('⏎')])
        for a in alts(ko):
            for x in a.split('⏎'):
                if width(x)>lim: e.append('폭 %d>%d: %s'%(width(x),lim,x)); break
            else: continue
            break
    if kd[0]=='w':
        w,n=map(int,kd[1:].split('x')); L=wrap(ko,w)
        if len(L)>n: e.append('줄 %d>%d (더 줄일 것)'%(len(L),n))
        if any(width(x)>w for x in L): e.append('한 어절이 폭 초과')
    return e
def load(p):
    d={}
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if '\t' in l and l[0]!='#': a=l.split('\t'); d[a[0]]=a[1:]
    return d
if __name__=='__main__':
    for j in sys.argv[1:]:
        ja=load('work/trans/job/j%s.tsv'%j); ko={}
        for f in sorted(glob.glob('work/trans/ko/j%s*.tsv'%j)): ko.update(load(f))
        n=0;miss=[k for k in ja if k not in ko]
        for k,(kd,t) in ja.items():
            if k not in ko: continue
            e=check(t,ko[k][-1],kd)
            if e:
                n+=1
                if n<=80: print(k,' | '.join(e),'\n   원:',t[:160],'\n   역:',ko[k][-1][:160])
        print('작업 %s: 전체 %d, 번역 %d, 빠짐 %d %s, 오류 %d'%(j,len(ja),len(ja)-len(miss),len(miss),miss[:12],n))
