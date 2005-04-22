"""Extract the body and TOC of the Kiswahili Revised Edition PDF into per-page body lines (margin notes dropped).
usage: python -I -X utf8 tz_extract.py in.pdf out.json"""
import pypdf, re, sys, json
from collections import defaultdict
def items_of(page):
    items=[]
    def v(t,cm,tm,fd,fs):
        if t.strip(): items.append([round(tm[4]),round(tm[5]),t.strip()])
    page.extract_text(visitor_text=v)
    return [i for i in items if 262<i[1]<575]
def split_margin(items,pn):
    # margin column: right (x>=340) on even page indexes, left (x<=190) on odd ones (verified for all body pages)
    if pn%2==0: m=[i for i in items if i[0]>=340]
    else: m=[i for i in items if i[0]<=190]
    b=[i for i in items if i not in m]
    return b,m
def lines(items):
    items=sorted(items,key=lambda i:(-i[1],i[0]))
    out=[]
    for x,y,t in items:
        if out and abs(out[-1][1]-y)<=2: out[-1][2]+=' '+t if not t.startswith('-') else t; 
        else: out.append([x,y,t])
    return out
if __name__=='__main__':
    r=pypdf.PdfReader(sys.argv[1]); res=[]
    for pn,p in enumerate(r.pages):
        it=items_of(p)
        if pn<=14: res.append({'p':pn,'toc':[list(i) for i in lines(it)] }); continue
        b,m=split_margin(it,pn)
        res.append({'p':pn,'body':lines(b),'margin':[i[2] for i in lines(m)]})
    json.dump(res,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False)
