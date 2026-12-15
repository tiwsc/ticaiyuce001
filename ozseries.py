import json,subprocess,time,sys
FID=sys.argv[1]
CIDS=[293,5,2,3,4,8,280,9,6,12,11,13,1055,16]
for c in CIDS:
    r=subprocess.run(["curl","-s","--compressed",
        f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={c}&r=1&type=europe",
        "-H","User-Agent: Mozilla/5.0","-H",f"Referer: https://odds.500.com/fenxi/ouzhi-{FID}.shtml"],
        capture_output=True,text=True).stdout.strip()
    if not r.startswith("[["):
        print(c,"空"); continue
    d=json.loads(r)
    print(c,"n=%d"%len(d),"初",d[0][1:5],"末",d[-1][1:5])
    time.sleep(0.3)
