"""Build Kiswahili constitution files from sw_pages.json (tz_extract.py output).
usage: python -I -X utf8 tz_build.py sw_pages.json outdir"""
import json,re,sys,os
d=json.load(open(sys.argv[1],encoding='utf8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
# ---- TOC: article numbers, titles, headings
arts=[]; heads=[]
cur=None
NUMRE=re.compile(r'^(\d+[A-Z]?)\.?\s+(.*)$')
for p in d[:15]:
    ls=[(x,re.sub(r'^(\d)\s(\d)',r'\1\2',t)) for x,y,t in p['toc']]
    nx=[x for x,t in ls if NUMRE.match(t) and not t.isupper()]
    numx=min(nx) if nx else None
    for x,t in ls:
        m=NUMRE.match(t)
        if m and numx is not None and abs(x-numx)<=2:
            cur=[m.group(1),m.group(2)]; arts.append(cur); continue
        if cur and numx is not None and abs(x-(numx+24))<=3:
            cur[1]+=' '+t; continue
        heads.append((t,len(arts)))
nums=[a[0] for a in arts]; titles={a[0]:a[1] for a in arts}
json.dump({'nums':nums,'titles':titles},open(out+'/toc.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
subheads=set(re.sub(r'\s+',' ',h[0]) for h in heads if not h[0].isupper() and not h[0].startswith('[') and not h[0].rstrip().endswith('.'))
# ---- body lines
def isfoot(t): return t.startswith('*') or t.startswith('____') or t.startswith('Sheria Na-')
body=[]  # (x,text,page)
for p in d[15:208]:
    ls=p['body']
    base=min([l[0] for l in ls if not l[2].isupper()] or [0]) if ls else 0
    for x,y,t in ls: body.append((x,t,p['p'],base))
# find schedule start
si=next(i for i,b in enumerate(body) if b[1]=='NYONGEZA YA KWANZA')
main=body[:si]; sched=body[si:]
# split title / preamble / articles
# title = first lines up to '[26 Aprili, 1977]'
ti=next(i for i,b in enumerate(main) if b[1].startswith('[26 Aprili'))
title=main[:ti+1]
rest=[b for b in main[ti+1:] if not isfoot(b[1]) and not re.match(r'^(\d+ (ya|na|za) \d{4};?|\d+ ya \d{4};|T\. ?S\.? ?Na\.? ?\d+ ya \d{4})',b[1])]
def spaced(s): return re.sub(r'\b([A-Z]) (?=[A-Z]{2,}\b)',r'\1',s)
paras=[]  # (kind,text,startx)
structure=[]
pending_head=None
exp=0
unit=None  # current article or preamble
files={}  # name->list of paragraphs
order=[]
curname='preamble'; files['preamble']=[]; order.append('preamble')
i=0; headbuf=[]
def flush_head():
    global headbuf
    if headbuf:
        structure.append((' | '.join(headbuf),None)); headbuf=[]
last_head=None
for x,t,pg,base in rest:
    t=re.sub(r'\s+',' ',t.strip())
    if t in ('UTANGULIZI',): continue
    # heading detection
    if re.match(r'^(SURA|SEHEMU) YA ',t) and t.isupper():
        flush_head(); headbuf=[t]; last_head='main'; continue
    if t.isupper() and not re.match(r'^\d',t) and len(t)>3:
        if last_head=='main' or (headbuf and last_head=='cont'):
            headbuf.append(t); last_head='cont'; continue
        if curname=='preamble': files['preamble'].append(('h',t,x)); continue
    if t in subheads and x>base+15:
        flush_head(); headbuf=[t]; flush_head(); structure[-1]=(structure[-1][0],'pending'); last_head=None; continue
    if last_head in('main','cont'): last_head=None
    flush_head()
    # article start?
    if exp<len(nums):
        m=re.match(r'^(\d+[A-Z]?) ?(?:\.(?=\s|-)|(?=-\s?\())\s*(.*)$',t)
        if m and m.group(1)==nums[exp]:
            curname='art-'+nums[exp].lower().zfill(3 if nums[exp][-1].isdigit() else 4); files[curname]=[]; order.append(curname)
            structure=[(s,('A'+nums[exp]) if v in (None,'pending') else v) for s,v in structure]
            exp+=1; files[curname].append(('p',t if True else t,x)); continue
    prev=files[curname][-1][1] if files[curname] else ''
    punct=prev.rstrip().endswith(('.',';',':',' -','—')) or not prev
    newp=(re.match(r'^\(\w{1,5}\)(\s|$)',t) and (x>base+6 or punct)) or (x>base+6 and punct) or (t.startswith('“') and punct)
    files[curname].append(('p' if newp else 'c',t,x))
print('articles found',exp,'of',len(nums))
json.dump({'structure':structure},open(out+'/struct.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
def para_join(items):
    res=[]
    for k,t,x in items:
        if k=='h': res.append(t); continue
        if k=='p' or not res: res.append(t)
        else: res[-1]+=' '+t
    return res
res={}
for name in order:
    res[name]=[re.sub(r'\s+',' ',spaced(p)).strip() for p in para_join(files[name])]
pre=[]
for k,t,x in files['preamble']:
    pre.append(re.sub(r'\s+',' ',spaced(t)).strip())
j=pre.index('MISINGI YA KATIBA') if 'MISINGI YA KATIBA' in pre else None
print('preamble raw',pre[:3] if j is None else 'ok')
pp=[]
for t in pre[j+1:] if j is not None else pre:
    pass
# rebuild preamble paragraphs from raw items after the heading
raw=[re.sub(r'\s+',' ',spaced(t)).strip() for k,t,x in files['preamble']]
text=[]
for t in raw:
    if t.startswith(('KWA KUWA','NA KWA KUWA','KWA HIYO, BASI')) or not text: text.append(t)
    else: text[-1]+=' '+t
res['preamble']=[t for t in text if not re.match(r'^\d+ (ya|na) ',t)]
# normalise article first paragraph "N.-(1) text" -> "(1) text"; "N. text" -> text
for name in order:
    if name.startswith('art-'):
        n=nums[order.index(name)-1]
        res[name][0]=re.sub(r'^'+re.escape(n)+r'\s?\.?\s*-?\s*','',res[name][0])
json.dump(res,open(out+'/parsed.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
# schedules
sp=[]
for x,t,pg,base in sched:
    if pg>=207 and t.startswith(('KATIBA YA JAMHURI','TANZANIA YA MWAKA')): continue
    sp.append((x,t,pg,base))
json.dump([(x,t,pg) for x,t,pg,b in sp],open(out+'/sched.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
json.dump([t for x,t,pg,b in title],open(out+'/title.json','w',encoding='utf8'),ensure_ascii=False)
