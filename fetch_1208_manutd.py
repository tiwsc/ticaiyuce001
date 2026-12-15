import re, json, subprocess, datetime

FID = "1480026"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

raw = open("ouzhi-1480026.raw","rb").read().decode("gb18030", errors="ignore")
blocks = raw.split('<tr class="tr1"')
comps = []
for b in blocks[1:]:
    m = re.search(r'<tr id="(\d+)"', b)
    t = re.search(r'class="tb_plgs" title="([^"]*)"', b)
    if m and t:
        comps.append((m.group(1), t.group(1)))
print("公司数", len(comps))

# 12:00:00 CST 2026-12-08
ts = int(datetime.datetime(2026,12,8,12,0,0).timestamp())
print("target ts", ts)

rows = []
early = []
for cid, name in comps:
    url = f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={cid}&r=1&type=europe"
    try:
        out = subprocess.run(["curl","-s","--compressed","-H",f"User-Agent: {UA}","-H","Referer: https://live.500.com/",url],capture_output=True,timeout=30).stdout
    except Exception as e:
        print("ERR", name, e); continue
    txt = out.decode("utf-8","ignore").strip()
    if not txt or len(txt) < 10:
        print("EMPTY", name, txt[:40]); continue
    try:
        arr = json.loads(txt)
    except Exception as e:
        print("BADJSON", name, txt[:80]); continue
    snap = None
    for rec in arr:
        if int(rec[4]) <= ts:
            snap = rec
            break
    init = arr[-1]
    rows.append((name, snap))
    early.append((name, init))
    print(f"{name}\t{len(arr)}\t" + (f"{snap[0]} {snap[1]} {snap[2]} ret={snap[3]} t={snap[4]}" if snap else "NO_SNAP"))

DROP = ("竞彩官方","北单","香港马会","竞彩","马会")
keep = [(n,s) for n,s in rows if s and not any(k in n for k in DROP)]
with open("odds_1208_manutd_leipzig.csv","w") as f:
    for n,s in keep:
        f.write(f"{n},{s[0]},{s[1]},{s[2]}\n")
print("保留", len(keep))
keep2 = [(n,s) for n,s in early if s and not any(k in n for k in DROP)]
with open("odds_1208_manutd_leipzig_init.csv","w") as f:
    for n,s in keep2:
        f.write(f"{n},{s[0]},{s[1]},{s[2]}\n")
print("初盘保留", len(keep2))
