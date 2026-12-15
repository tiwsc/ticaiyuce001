import json,csv,re,statistics as st
from concurrent.futures import ThreadPoolExecutor
import urllib.request
CIDS=[293,5,2,3,4,8,280,9,6,12,11,13,1055,16]
def fetch(args):
    fid,c=args
    u=f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={fid}&cid={c}&r=1&type=europe"
    try:
        rq=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':f'https://odds.500.com/fenxi/ouzhi-{fid}.shtml'})
        t=urllib.request.urlopen(rq,timeout=12).read().decode('utf-8','ignore').strip()
        if t.startswith('[['): return fid,c,json.loads(t)
    except Exception: pass
    return fid,c,None
def dew(o): 
    s=sum(1/x for x in o); return [100/x/s for x in o]
def agg(rows):
    ps=[dew(o) for o in rows]; return [st.mean(p[i] for p in ps) for i in range(3)]
pairs=[]
for line in open('pair.txt'):
    d,name,fid=line.strip().split('\t'); pairs.append((d,name,fid))
jobs=[(fid,c) for _,_,fid in pairs for c in CIDS]
res={}
with ThreadPoolExecutor(10) as ex:
    for fid,c,d in ex.map(fetch,jobs):
        if d: res.setdefault(fid,{})[c]=d
out=[]
for d,name,fid in pairs:
    S=res.get(fid,{})
    if len(S)<10: out.append([d,name,fid,len(S),'','','','','','','','','','数据不足']); continue
    op=agg([v[-1][:3] for v in S.values()]); cl=agg([v[0][:3] for v in S.values()])
    out.append([d,name,fid,len(S)]+[round(x,1) for x in op]+[round(x,1) for x in cl]+[round(cl[i]-op[i],1) for i in range(3)])
with open('九月1段_初盘收盘.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['日期','场次','fid','家数','主初','平初','客初','主收','平收','客收','主位移','平位移','客位移'])
    [w.writerow(r) for r in out]
for r in out: print(r)
