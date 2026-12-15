import json,subprocess,time
CIDS=[1,2,3,4,5,6,8,9,11,12,13,14,15,16,122,127,140,275,280,291,293,502,651,1055]
res={}
for c in CIDS:
    for k in range(2):
        r=subprocess.run(["curl","-s","--compressed",
            f"https://odds.500.com/fenxi1/json/ouzhi.php?fid=1414203&cid={c}&r=1&type=europe",
            "-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "-H","Referer: https://odds.500.com/fenxi/ouzhi-1414203.shtml"],capture_output=True,text=True).stdout.strip()
        if r.startswith("[["):
            try:
                res[c]=json.loads(r); break
            except: pass
        time.sleep(1.2)
    time.sleep(0.5)
json.dump(res,open("final_1414203.json","w"))
print("got",len(res))
for c,d in res.items():
    print(c, d[0][:3], d[0][4], "|初", d[-1][:3], d[-1][4])
