import re, datetime, urllib.request, concurrent.futures as cf, csv, time

UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120","Referer":"https://live.500.com/"}

def fetch(d):
    err=''
    for k in range(3):
        try:
            req=urllib.request.Request(f"https://live.500.com/?e={d}",headers=UA)
            raw=urllib.request.urlopen(req,timeout=30).read().decode('gb18030',errors='ignore')
            m=re.search(r'周[一二三四五六日]001</td>(.*?)</tr>',raw,re.S)
            if not m: return d,None
            row=m.group(1)
            sc=re.search(r'class="pk"><a[^>]*class="clt1"[^>]*>(\d+)</a>.*?class="clt3"[^>]*>(\d+)</a>',row,re.S)
            if not sc: return d,'NOSCORE'
            lg=re.search(r'liansai\.500\.com/zuqiu-\d+/">([^<]+)</a>',row)
            res=re.search(r'class="red">\s*(胜|平|负)\s*<',row)
            h,a=int(sc.group(1)),int(sc.group(2))
            return d,(lg.group(1) if lg else '',h,a)
        except Exception as e:
            err=repr(e); time.sleep(1+k)
    return d,('ERR',err)

start=datetime.date(2025,12,4); end=datetime.date(2026,12,3)
ds=[]; x=start
while x<=end:
    ds.append(x.isoformat()); x+=datetime.timedelta(days=1)

out={}
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for d,r in ex.map(fetch,ds):
        out[d]=r

ok={d:v for d,v in out.items() if isinstance(v,tuple) and len(v)==3 and isinstance(v[1],int)}
bad=[(d,v) for d,v in out.items() if d not in ok]
print('days',len(ds),'ok',len(ok),'bad',len(bad))
print('bad sample',bad[:5])

with open('竞彩001近一年_赛果.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['日期','联赛','主队进球','客队进球','结果'])
    for d in sorted(ok):
        lg,h,a=ok[d]
        w.writerow([d,lg,h,a,'平' if h==a else ('主胜' if h>a else '客胜')])
