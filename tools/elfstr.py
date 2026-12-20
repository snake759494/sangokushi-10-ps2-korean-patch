import sys; sys.path.insert(0,'work/tools')
from s10 import *
import re,unicodedata
e=elf(); out=[];i=0
P=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n\t]|[\xa1-\xdf]|\x1b.|\x02.)+\0')
for m in P.finditer(e,0x560000):
    b=m.group()[:-1]
    if not re.search(rb'[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\xa6-\xdf]{2}',b) or len(b)<3: continue
    try: s=b.replace(b'\x1b',b'^').decode('cp932')
    except: continue
    out.append((m.start(),len(b),s))
open('work/iso/elfstr.txt','w',encoding='utf-8').write('\n'.join('%06X\t%d\t%r'%x for x in out))
print(len(out))
# 밀집 구간
import collections
c=collections.Counter(o>>14 for o,_,_ in out); print({hex(k<<14):v for k,v in sorted(c.items())})
