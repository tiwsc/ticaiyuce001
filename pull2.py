import json,csv,os,time,statistics as st,sys
import urllib.request
CIDS=[293,5,2,3,4,8,280,9,6,12,11,13,1055,16]
def get(fid,c):
    cache='cache_%s_%s.json'%(fid,c)
    if os.path.exists(cache):
        try: return json.load(open(cache))
        except: pass
    u=f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={fid}&cid={c}&r=1&type=europe"
    for k in range(3):
        try:
            rq=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':f'https://odds.500.com/fenxi/ouzhi-{fid}.shtml'})
            t=urllib.request.urlopen(rq,timeout=12).read().decode('utf-8','ignore').strip()
            if t.startswith('[['):
                d=json.loads(t); json.dump(d,open(cache,'w')); time.sleep(0.45); return d
        except Exception: pass
        time.sleep(2.0+k*2)
    time.sleep(0.45); return None
def dew(o):
    s=sum(1/x for x in o); return [100/x/s for x in o]
def agg(rows):
    ps=[dew(o) for o in rows]; return [st.mean(p[i] for p in ps) for i in range(3)]
for line in open('pair.txt'):
    d,name,fid=line.strip().split('\t')
    S={}
    for c in CIDS:
        v=get(fid,c)
        if v: S[c]=v
    if len(S)<10:
        print('%s %-14s %s 家数%d 数据不足'%(d,name,fid,len(S))); continue
    op=agg([v[-1][:3] for v in S.values()]); cl=agg([v[0][:3] for v in S.values()])
    print('%s %-14s %s n=%2d 初 %.1f/%.1f/%.1f  收 %.1f/%.1f/%.1f  位移 %+.1f/%+.1f/%+.1f'%(
        d,name,fid,len(S),op[0],op[1],op[2],cl[0],cl[1],cl[2],cl[0]-op[0],cl[1]-op[1],cl[2]-op[2]),flush=True)
