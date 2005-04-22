"""Per-file ordered check: all words of each output file occur, in order, in the independent extraction (margin words may interleave).
usage: tz_subseq.py plain.txt outdir"""
import re,os,sys
def toks(s):
    s=re.sub(r'([a-zA-Z]+)-\s*([a-z]+)',lambda m:m.group(1)+m.group(2),s)
    return re.findall(r'[^\W_]+',s.lower())
plain=open(sys.argv[1],encoding='utf8').read()
plain=re.sub(r'(?m)^\s*\d{1,3}\s*$','',plain.replace('\f','\n')); plain=re.sub(r'(?m)^\s*Katiba ya Jamhuri ya Muungano wa Tanzania\s*$','',plain)
P=toks(plain); idx={}
for i,w in enumerate(P): idx.setdefault(w,[]).append(i)
tot=ok=0; bad=[]; pos=0
files=sorted([f for f in os.listdir(sys.argv[2]) if f.startswith('art-')])
for f in files:
    W=toks(' '.join(open(os.path.join(sys.argv[2],f),encoding='utf8').read().split('\n')[1:]))
    # find start: first occurrence of first 3 words
    starts=[i for i in idx.get(W[0],[]) if P[i:i+3]==W[:3]] if W else []
    best=0
    for s in starts:
        j=s; n=0
        for w in W:
            k=j
            lim=min(len(P),j+250)
            while k<lim and P[k]!=w: k+=1
            if k<lim: j=k+1; n+=1
            else: break
        best=max(best,n)
    tot+=1
    if best==len(W): ok+=1
    else: bad.append((f,best,len(W)))
print('files in-order match',ok,'/',tot); print(bad[:30])
