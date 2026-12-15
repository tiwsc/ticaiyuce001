import json,subprocess,time
CIDS=[3,293,2,6,14,8,12,4,5,280,9,651]
FID=1414272; CUT="2026-11-28 12:00:00"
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
        time.sleep(1.5)
    if not d: miss.append(c);print("FAIL",c);continue
    rows=[x for x in d if len(x)>4 and x[4]<=CUT]
    if not rows: miss.append((c,"no<=12"));print("NOEARLY",c,d[-1][4]);continue
    ok[c]=rows[-1]
    print(f"cid{c}\t{rows[-1][0]}\t{rows[-1][1]}\t{rows[-1][2]}\trr{rows[-1][3]}\t{rows[-1][4]}\tn{len(d)}")
    time.sleep(0.8)
json.dump(ok,open("snap_1414272.json","w"))
print("OK",len(ok),"MISS",miss)
