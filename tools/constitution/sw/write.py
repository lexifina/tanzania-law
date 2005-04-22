"""Write Kiswahili files from tz_build.py output. usage: tz_write.py builddir outdir"""
import json,re,sys,os
b,out=sys.argv[1],sys.argv[2]
_pl=open(sys.argv[3],encoding='utf8').read()
V0=set(re.findall(r'[^\W_]+',re.sub(r'(?<=[a-z])-\s*\n\s*(?=[a-z])',' ',_pl).lower()))
os.makedirs(out,exist_ok=True)
P=json.load(open(b+'/parsed.json',encoding='utf8')); T=json.load(open(b+'/toc.json',encoding='utf8'))
S=json.load(open(b+'/struct.json',encoding='utf8'))['structure']; SC=json.load(open(b+'/sched.json',encoding='utf8'))
def fix(t):
    t=re.sub(r'\bT anzania','Tanzania',t)
    def hy(m):
        a,b=m.group(1),m.group(2)
        return a+b if (a+b).lower() in V0 else a+'-'+b
    t=re.sub(r'([a-zA-Z]+)- (?=[a-z])([a-z]+)',hy,t)
    t=re.sub(r'(\s*)(?:-\s*){2,}',lambda m:m.group(1)+'- ',t)
    return re.sub(r'\s+',' ',t).strip()
def w(name,lines):
    lines=lines[:1]+[fix(l) for l in lines[1:]]
    open(os.path.join(out,name),'w',encoding='utf8',newline='\n').write('\n'.join(lines)+'\n')
w('title.md',['# KATIBA YA JAMHURI YA MUUNGANO WA TANZANIA YA MWAKA 1977','[26 Aprili, 1977]'])
w('preamble.md',['# Utangulizi','MISINGI YA KATIBA']+P['preamble'])
n=0
for k,paras in P.items():
    if not k.startswith('art-'): continue
    num=T['nums'][n]; n+=1
    assert k=='art-'+num.lower().zfill(3 if num[-1].isdigit() else 4),(k,num)
    w(k+'.md',['# %s. %s'%(num,T['titles'][num].strip())]+paras)
st=['# Sura na sehemu']
for t,a in S:
    parts=t.split(' | ',1); h=parts[0]+(': '+parts[1].replace(' | ',' ') if len(parts)>1 else '')
    h=re.sub(r'\s+',' ',h)
    st.append('%s (kutoka Ibara %s)'%(h,a[1:] if a else '?'))
w('structure.md',st)
# schedules
def sched(items):
    res=[];prev=''
    for x,t,pg in items:
        t=re.sub(r'\s+',' ',t).strip()
        if re.fullmatch(r'_+',t): continue
        new=(not res) or bool(re.match(r'^\d+\. ',t)) or t.isupper() or t.startswith('(') or t.startswith('[') and prev.endswith(('.',']',';',')')) or prev.endswith(('.',']',';',')')) and not prev.endswith('..') or prev.isupper()
        if new: res.append(t)
        else: res[-1]+=' '+t
        prev=t if not new else t
        prev=res[-1]
    return res
i2=next(i for i,(x,t,pg) in enumerate(SC) if t=='NYONGEZA YA PILI')
s1=sched(SC[1:i2]); s2=sched(SC[i2+1:])
w('sch-1.md',['# Nyongeza ya Kwanza']+s1)
w('sch-2.md',['# Nyongeza ya Pili']+s2)
print('wrote',n,'articles')
