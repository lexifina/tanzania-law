"""Repair word-gap artefacts of the PDF text layer against the vocabulary of an independent extraction (pdftotext).
usage: tz_fixspace.py plain.txt dir  -- rewrites files in dir, prints each change"""
import re,sys,os
from collections import Counter
def toks(s): return re.findall(r'[^\W_]+',s.lower())
plain=open(sys.argv[1],encoding='utf8').read()
V=Counter(toks(re.sub(r'(?<=[a-z])-\s*\n\s*(?=[a-z])','',plain)))
log=[]
for f in sorted(os.listdir(sys.argv[2])):
    if not f.endswith('.md') or f in('README.md','structure.md'): continue
    p=os.path.join(sys.argv[2],f); L=open(p,encoding='utf8').read().split('\n'); ch=False
    for i,l in enumerate(L):
        if i==0 or not l: continue
        words=l.split(' '); out=[]; j=0
        while j<len(words):
            w=words[j]; lw=re.sub(r'[^\w]','',w).lower()
            if j+1<len(words):
                n=words[j+1]; ln=re.sub(r'[^\w]','',n).lower()
                if lw and ln and lw.isalpha() and ln.isalpha() and V[lw]==0 | 0 and False: pass
                if lw.isalpha() and ln.isalpha() and (V[lw]==0 or V[ln]==0) and V[lw+ln]>0 and not w[-1] in '.,;:)' :
                    out.append(w+n); log.append((f,w,n)); j+=2; ch=True; continue
            if lw.isalpha() and V[lw]==0:
                best=None
                for k in range(2,len(lw)-1):
                    if V[lw[:k]]>0 and V[lw[k:]]>0: best=(lw[:k],lw[k:])
                if best and len(lw)>5:
                    log.append((f,w,'SPLIT?'+' '.join(best)))
            out.append(w); j+=1
        if ch: L[i]=' '.join(out)
    if ch: open(p,'w',encoding='utf8',newline='\n').write('\n'.join(L))
for x in log: print(x)
