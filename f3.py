import json,subprocess,time,sys
FID=int(sys.argv[1]); CUT=sys.argv[2]
CIDS=[1,2,3,4,5,6,8,9,11,12,13,14,15,16,122,127,140,275,280,291,293,502,651,1055]
ok={};miss=[]
for c in CIDS:
    d=None
    for k in range(2):
        r=subprocess.run(["curl","-s","--compressed",
            f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={c}&r=1&type=europe",
            "-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "-H",f"Referer: https://odds.500.com/fenxi/ouzhi-{FID}.shtml"],capture_output=True,text=True).stdout.strip()
        if r.startswith("[["):
            try: d=json.loads(r);break
            except: pass
        time.sleep(1.2)
    if not d: miss.append(c);continue
    rows=[x for x in d if len(x)>4 and x[4]<=CUT]
    if rows: ok[c]=rows[0]
    time.sleep(0.55)
print("可用家数",len(ok),"缺",miss)
print("澳门cid5:",ok.get(5))
print("竞彩cid1:",ok.get(1))
json.dump(ok,open(f"snap_{FID}.json","w"))
for c,v in sorted(ok.items()):
    print(c,v[0],v[1],v[2],v[3],v[4])
