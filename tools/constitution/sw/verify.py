"""Independent check: every 6-word shingle of each output file occurs in the plain (xpdf reading order) text of the PDF.
usage: tz_verify.py plain.txt outdir"""
import re,sys,os
def norm(s): return re.sub(r'\s+',' ',s.replace(' ',' ')).strip()
plain=open(sys.argv[1],encoding='utf8').read()
plain=re.sub(r'(?m)^\s*\d{1,3}\s*$','',plain.replace('\f','\n')); plain=re.sub(r'(?m)^\s*Katiba ya Jamhuri ya Muungano wa Tanzania\s*$','',plain)
plain=re.sub(r'(?m)^\s*\d+[A-Z]?\s?\.?\s?-\s?\(',lambda m:'(',plain)
words=norm(plain.replace('\f',' ')).split()
sh=set(tuple(words[i:i+6]) for i in range(len(words)-5))
full=' '+norm(plain.replace('\f',' '))+' '
ok=bad=0; badl=[]; tot=0; matched=0
for f in sorted(os.listdir(sys.argv[2])):
    if not f.endswith('.md') or f=='README.md': continue
    t=open(os.path.join(sys.argv[2],f),encoding='utf8').read().split('\n')
    miss=[]
    for para in t[1:]:
        body=norm(para).split()
        if not body: continue
        if len(body)<6:
            tot+=1
            if ' '.join(body) in full: matched+=1
            else: miss.append(' '.join(body))
            continue
        for i in range(len(body)-5):
            tot+=1
            if tuple(body[i:i+6]) in sh: matched+=1
            else: miss.append(' '.join(body[i:i+6]))
    if not miss: ok+=1
    else: bad+=1; badl.append((f,len(miss),miss[0]))
print('files clean',ok,'with misses',bad,'shingles',matched,'/',tot)
for b in badl[:50]: print(b)
