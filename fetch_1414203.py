import json,subprocess,time,sys
CIDS=[2,3,4,5,6,8,9,11,12,13,14,15,16,122,127,140,275,280,291,293,502,651,1055]
CUT="2026-11-21 12:00:00"
def get(c):
    for k in range(3):
        r=subprocess.run(["curl","-s","--compressed",
            f"https://odds.500.com/fenxi1/json/ouzhi.php?fid=1414203&cid={c}&r=1&type=europe",
            "-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
            "-H","Referer: https://odds.500.com/fenxi/ouzhi-1414203.shtml"],capture_output=True,text=True).stdout.strip()
        if r.startswith("[[") or r.startswith("[["):
            try: return json.loads(r)
            except: pass
        time.sleep(1.5)
    return None
ok={};fail=[]
for c in CIDS:
    d=get(c)
    if not d: fail.append(c); print("FAIL",c); continue
    rows=[x for x in d if len(x)>4 and x[4]<=CUT]
    if not rows: fail.append((c,"no<=12:00")); print("NOEARLY",c,len(d),d[-1][4]); continue
    last=rows[-1]
    ok[c]=last
    print(f"cid{c}\t{last[0]}\t{last[1]}\t{last[2]}\trr={last[3]}\t{last[4]}\tn={len(d)}")
    time.sleep(0.9)
json.dump(ok,open("snap_1414203_1200.json","w"))
print("OK",len(ok),"FAIL",fail)
