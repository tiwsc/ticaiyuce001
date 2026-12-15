import re, json, subprocess, datetime, sys
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
FID, OUT = sys.argv[1], sys.argv[2]
TGT = datetime.datetime(*map(int, sys.argv[3].split("-")), 12, 0, 0) if len(sys.argv)>3 else datetime.datetime(2026,12,8,12,0,0)
raw = open(f"ouzhi-{FID}.raw","rb").read().decode("gb18030", errors="ignore")
comps = []
for b in raw.split('<tr class="tr1"')[1:]:
    cid = re.search(r'id="(\d+)"', b); nm = re.search(r'title="([^"]*)"', b)
    if cid: comps.append((cid.group(1), nm.group(1) if nm else "?"))
snap_rows, init_rows = [], []
for cid, name in comps:
    url = f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={FID}&cid={cid}&r=1&type=europe"
    try:
        arr = json.loads(subprocess.run(["curl","-s","--compressed","-H",f"User-Agent: {UA}","-H","Referer: https://live.500.com/",url],capture_output=True,timeout=30).stdout.decode("utf-8","ignore").strip())
    except Exception as e:
        print("SKIP", cid, name); continue
    snap = next((r for r in arr if datetime.datetime.strptime(r[4],'%Y-%m-%d %H:%M:%S') <= TGT), None)
    if cid == "1":
        print("drop 竞彩官方", snap[0] if snap else "-", snap[1] if snap else "-", snap[2] if snap else "-")
        continue
    if snap: snap_rows.append((cid,name,snap))
    init_rows.append((cid,name,arr[-1]))
def stat(rows):
    n=len(rows)
    h=sum(float(r[2][0]) for r in rows)/n; d=sum(float(r[2][1]) for r in rows)/n; a=sum(float(r[2][2]) for r in rows)/n
    ret=sum(float(r[2][3]) for r in rows)/n
    inv=[1/h,1/d,1/a]; s=sum(inv); p=[x/s*100 for x in inv]
    d8778=[87.78/x for x in p]
    return h,d,a,ret,p,d8778
with open(OUT,"w") as f:
    for cid,name,s in snap_rows: f.write(f"{name},{s[0]},{s[1]},{s[2]}\n")
h,d,a,ret,p,d8 = stat(snap_rows)
print(f"12:00 {len(snap_rows)}家: {h:.4f} / {d:.4f} / {a:.4f}   返还率 {ret:.2f}%")
print(f"去水p: {p[0]:.2f} / {p[1]:.2f} / {p[2]:.2f}")
print(f"折87.78: {d8[0]:.4f} / {d8[1]:.4f} / {d8[2]:.4f}")
h2,d2,a2,ret2,p2,_ = stat(init_rows)
print(f"初盘 {len(init_rows)}家: {h2:.4f} / {d2:.4f} / {a2:.4f}   返还率 {ret2:.2f}%")
print(f"初盘p: {p2[0]:.2f} / {p2[1]:.2f} / {p2[2]:.2f}")
print(f"赔率变动: 主 {(h-h2)/h2*100:+.2f}%  平 {(d-d2)/d2*100:+.2f}%  客 {(a-a2)/a2*100:+.2f}%")
print(f"p变动: 主 {p[0]-p2[0]:+.2f}pp  平 {p[1]-p2[1]:+.2f}pp  客 {p[2]-p2[2]:+.2f}pp")
