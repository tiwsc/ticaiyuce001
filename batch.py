import json,subprocess,time
CIDS=[1,293,5,2,3,4,8,280,9,6,12,11,13,1055,16,14,651,291,275,127,140,122,502,15]
JOBS=[(1450934,"2026-12-05 12:00:00","西悉尼-珀斯"),
      (1415190,"2026-12-06 12:00:00","巴黎FC-勒芒"),
      (1414203,"2026-11-21 12:00:00","科莫-卡利亚里"),
      (1414272,"2026-11-28 12:00:00","国米-热那亚")]
TOP15=[1,293,5,2,3,4,8,280,9,6,12,11,13,1055,16]
N12=[3,293,2,6,14,8,12,4,5,280,9,651]
def calc(d,cids,label):
    rs=[d[str(c)] for c in cids if str(c) in d]
    if not rs: return
    avg=[sum(r[i] for r in rs)/len(rs) for i in range(3)]
    inv=sum(1/v for v in avg); p=[100/v/inv for v in avg]
    print(f"  {label}: 家{len(rs)} p={p[0]:.2f}/{p[1]:.2f}/{p[2]:.2f} 均{avg[0]:.3f}/{avg[1]:.3f}/{avg[2]:.3f}")
for fid,cut,name in JOBS:
    print(f"\n===== {name} fid={fid}")
    ok={}
    for c in CIDS:
        d=None
        for k in range(2):
            r=subprocess.run(["curl","-s","--compressed",
                f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={fid}&cid={c}&r=1&type=europe",
                "-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
                "-H",f"Referer: https://odds.500.com/fenxi/ouzhi-{fid}.shtml"],capture_output=True,text=True).stdout.strip()
            if r.startswith("[["):
                try: d=json.loads(r);break
                except: pass
            time.sleep(1.0)
        if d:
            rows=[x for x in d if len(x)>4 and x[4]<=cut]
            if rows: ok[c]=rows[0]
        time.sleep(0.45)
    json.dump(ok,open(f"snap_{fid}.json","w"))
    print(f"  家数 {len(ok)}｜澳门 {ok.get(5,['NA'])[:3]} @ {ok.get(5,['NA','NA','NA','NA','NA'])[4]}")
    calc(ok,[c for c in TOP15 if c!=1],"页面前15剔竞彩")
    calc(ok,N12,"固定12家")
