"""Word-bag reconciliation: every word of the independent extraction is either in the output files or in the margin column.
usage: tz_bag.py plain.txt outdir sw_pages.json"""
import re,os,json,sys
from collections import Counter
def toks(s):
    s=re.sub(r'([a-zA-Z]+)-\s*([a-z]+)',lambda m:m.group(1)+m.group(2),s)
    return re.findall(r'[^\W_]+',s.lower())
plain=open(sys.argv[1],encoding='utf8').read()
plain=re.sub(r'(?m)^\s*\d{1,3}\s*$','',plain.replace('\f','\n')); plain=re.sub(r'(?m)^\s*Katiba ya Jamhuri ya Muungano wa Tanzania\s*$','',plain)
P=Counter(toks(plain)); mine=''
for f in os.listdir(sys.argv[2]):
    if f.endswith('.md') and f not in('README.md',):
        mine+=' '.join(open(os.path.join(sys.argv[2],f),encoding='utf8').read().split('\n'))+' '
M=Counter(toks(mine)); d=json.load(open(sys.argv[3],encoding='utf8'))
MG=Counter(toks(' '.join(' '.join(p.get('margin',[])) for p in d[15:208])))
tot=M+MG
print('source words',sum(P.values()),'output',sum(M.values()),'margin',sum(MG.values()))
miss=P-tot; extra=M-P
print('source words not accounted',sum(miss.values()),miss.most_common(15))
print('output words not in source',sum(extra.values()),extra.most_common(15))
