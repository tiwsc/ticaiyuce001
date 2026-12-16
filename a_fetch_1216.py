import re, json, subprocess, datetime, sys
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
TGT=datetime.datetime(2026,12,15,12,0,0)
matches=[("1419400","鹿岛鹿角-町田泽维亚"),("1504389","水晶宫-桑德兰"),("1504390","利物浦-伯恩茅斯"),("1493547","那不勒斯-佛罗伦萨")]
for fid,tag in matches:
    raw_p=f"ouzhi-{fid}.raw"
    subprocess.run(["curl","-s","--compressed","-H",f"User-Agent: {UA}","-H","Referer: https://odds.500.com/",f"https://odds.500.com/fenxi/ouzhi-{fid}.shtml","-o",raw_p],timeout=60)
    raw=open(raw_p,"rb").read().decode("gb18030",errors="ignore")
    comps=[]
    for b in raw.split('<tr class="tr1"')[1:]:
        cid=re.search(r'id="(\d+)"',b).group(1)
        nm=re.search(r'title="([^"]*)"',b).group(1)
        c=re.search(r'class="gray">\(([^)]*)\)',b)
        comps.append((cid,nm,c.group(1) if c else "-"))
    rows=[]; drop=[]
    for cid,nm,ctry in comps:
        url=f"https://odds.500.com/fenxi1/json/ouzhi.php?fid={fid}&cid={cid}&r=1&type=europe"
        r=subprocess.run(["curl","-s","--compressed","-H",f"User-Agent: {UA}","-H","Referer: https://odds.500.com/",url],capture_output=True,timeout=30)
        try: arr=json.loads(r.stdout.decode("utf-8","ignore").strip())
        except Exception: print("FAIL",fid,cid,nm); continue
        snap=None
        for row in arr:
            t=datetime.datetime.strptime(row[4],"%Y-%m-%d %H:%M:%S")
            if t<=TGT: snap=row; break
        if not snap:
            print("NO SNAP",fid,cid,nm); continue
        name=f"{cid}|{nm}/{ctry}" if ctry!="-" else f"{cid}|{nm}"
        rows.append((name,snap[0],snap[1],snap[2],snap[3],snap[4]))
        if "竞彩" in nm or ctry=="中国" or "澳门" in ctry or nm.endswith("门"):
            drop.append(name)
    open(f"odds_1216_{tag}.csv","w",encoding="utf-8").write("\n".join(f"{r[0]},{r[1]},{r[2]},{r[3]}" for r in rows)+"\n")
    open(f"odds_1216_{tag}_meta.csv","w",encoding="utf-8").write("\n".join(",".join(map(str,r)) for r in rows)+"\n")
    print(fid,tag,"rows",len(rows),"drop",drop)
