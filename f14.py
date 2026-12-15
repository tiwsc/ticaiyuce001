import json,subprocess,time,sys
FID=int(sys.argv[1]); CUT=sys.argv[2]
CIDS=[293,5,2,3,4,8,280,9,6,12,11,13,1055,16]
ok={};miss=[]
for c in CIDS:
    d=None
    for k in range(3):
        r=subprocess.run(["curl","-s","--compressed",
            f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={c}&r=1&type=europe",
            "-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "-H",f"Referer: https://odds.500.com/fenxi/ouzhi-{FID}.shtml"],capture_output=True,text=True).stdout.strip()
        if r.startswith("[["):
            try: d=json.loads(r);break
            except: pass
        time.sleep(1.0)
    if d:
        rows=[x for x in d if len(x)>4 and x[4]<=CUT]
        if rows: ok[c]=rows[0]
        else: miss.append((c,"无≤截面数据"))
    else: miss.append((c,"空"))
    time.sleep(0.4)
print("可用",len(ok),"缺",miss)
for c,v in sorted(ok.items()): print(c,v[0],v[1],v[2],v[3],v[4])
json.dump(ok,open(f"snap_{FID}.json","w"))
