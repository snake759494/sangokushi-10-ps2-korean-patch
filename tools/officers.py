# -*- coding: utf-8 -*-
"""실행파일 인물 이름 표: 성/이름/자/읽기 포인터 배열 3묶음(652, 100, 12명)"""
import sys,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s10 import *
VA=lambda o:o+0xFFF80
TABS=[(0x60f6e0,652),(0x60f6e0+652*16,100),(0x60f6e0+752*16,12)]
def rows(e=None):
    e=e or elf(); g=lambda p:e[p-0xFFF80:e.index(b'\0',p-0xFFF80)] if p else b''
    out=[]
    for o,n in TABS:
        for i in range(n):
            p=[struct.unpack_from('<I',e,o+4*(n*k+i))[0] for k in range(4)]; out.append((o,n,i,p,[g(x).decode('cp932') for x in p]))
    return out
