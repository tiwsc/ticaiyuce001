import subprocess, json, statistics
FID=1414251; TGT="2026-09-20 12:00:00"
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
CIDS=[1,2,3,4,5,6,8,9,11,12,127,14,140,16,275,280,291,293,502,651,1055]
def get(cid):
    url=f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={cid}&r=1&type=europe"
    r=subprocess.run(["curl","-s","-A",UA,"-H",f"Referer: https://odds.500.com/fenxi/ouzhi-{FID}.shtml",url],capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except: return []
rows=[]; init=[]; fin=[]
for cid in CIDS:
    d=get(cid)
    if not d: print("EMPTY cid",cid); continue
    cand=[x for x in d if x[4]<=TGT]
    last=cand[0] if cand else None
    if last: rows.append((cid,last[0],last[1],last[2],last[3],last[4]))
    init.append((cid,d[-1][0],d[-1][1],d[-1][2],d[-1][3],d[-1][4]))
    fin.append((cid,d[0][0],d[0][1],d[0][2],d[0][3],d[0][4]))
def summ(name,data):
    dd=[x for x in data if x[0]!=1]
    h=statistics.mean(x[1] for x in dd); dr=statistics.mean(x[2] for x in dd); a=statistics.mean(x[3] for x in dd)
    ret=statistics.mean(x[4] for x in dd)
    s=1/h+1/dr+1/a
    ph=(1/h)/s*100; pd=(1/dr)/s*100; pa=(1/a)/s*100
    print(f"{name}: n={len(dd)} H={h:.4f} D={dr:.4f} A={a:.4f} ret={ret:.2f}% -> p {ph:.2f}/{pd:.2f}/{pa:.2f}")
    return h,dr,a,ret,ph,pd,pa
print("12:00 明细:",len(rows))
for x in rows: print(x)
summ("12:00",rows); summ("初盘",init); summ("终盘",fin)
