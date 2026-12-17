
import json, urllib.request, statistics as st, math
url="https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param=hk00100,day,,,400,qfq"
d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=20).read())
arr=d["data"]["hk00100"]["qfqday"]
rows=[dict(date=r[0],o=float(r[1]),c=float(r[2]),h=float(r[3]),l=float(r[4]),v=float(r[5])) for r in arr]
# sample of reversal days next-day outcomes
out=[]
for i in range(1,len(rows)-1):
    r=rows[i]; p=rows[i-1]["c"]
    ret=(r["c"]/p-1)*100
    if r["l"]<p and ret>=3:
        out.append(((rows[i+1]["c"]/r["c"]-1)*100))
print("reversal sample n=",len(out))
buckets=[("<-10%",-999,-10),("-10~-6%",-10,-6),("-6~-3%",-6,-3),("-3~0%",-3,0),("0~+3%",0,3),("+3~+6%",3,6),("+6~+10%",6,10),(">+10%",10,999)]
for name,lo,hi in buckets:
    cnt=sum(1 for x in out if lo<=x<hi)
    print(f"{name}: {cnt}/{len(out)} = {cnt/len(out)*100:.0f}%")
print("sorted:", [round(x,1) for x in sorted(out)])
# Normal model bucket calibration
from math import erf, sqrt
def cdf(z): return 0.5*(1+erf(z/sqrt(2)))
def probs(mu,s):
    b=[-999,-10,-6,-3,0,3,6,10,999]
    ps=[]
    for lo,hi in zip(b[:-1],b[1:]):
        zl=(lo-mu)/s if lo>-900 else -99; zh=(hi-mu)/s if hi<900 else 99
        ps.append((cdf(zh)-cdf(zl))*100)
    return ps
for mu,s in [(-1.0,10.0),(-0.5,10.5),(0,10.5),(-1.5,10.5)]:
    ps=probs(mu,s)
    print(f"mu={mu} s={s}: " + " ".join(f"{p:.0f}" for p in ps), "| P(up)=%.0f P(>3)=%.0f P(<-3)=%.0f" % (100-cdf(-mu/s)*100 if False else sum(ps[4:]), sum(ps[5:]), sum(ps[:4])))
