
import json, urllib.request
def load(code):
    url=f"https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param={code},day,,,30,qfq"
    d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=20).read())
    node=d["data"][code]
    arr=node.get("qfqday") or node.get("day")
    return [(r[0], float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in arr]
hsi=load("hkHSI"); hst=load("hkHSTECH"); st=load("hk00100")
def series(rows):
    out={}
    for i in range(1,len(rows)):
        out[rows[i][0]]=(rows[i][2], (rows[i][2]/rows[i-1][2]-1)*100, rows[i-1][2])
    return out
hs=series(hsi); ht=series(hst); ss=series(st)
dates=[r[0] for r in st][-10:]
print("date 00100%  HSI%  HSTECH%  rel(vs HSTECH)")
for d in dates:
    a=ss[d][1]; b=hs[d][1]; c=ht[d][1]
    print(d, f"{a:+.2f} {b:+.2f} {c:+.2f} {a-c:+.2f}")
print("10d cum: 00100 %.1f HSI %.1f HSTECH %.1f" % ((st[-1][2]/st[-11][2]-1)*100,(hsi[-1][2]/hsi[-11][2]-1)*100,(hst[-1][2]/hst[-11][2]-1)*100))
