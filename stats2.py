import json
def load(fn, key):
    d=json.load(open(fn)); node=d["data"][key]; arr=node.get("qfqday") or node.get("day")
    return [{"date":r[0],"open":float(r[1]),"close":float(r[2]),"high":float(r[3]),"low":float(r[4]),"vol":float(r[5]),"amount":float(r[8]) if len(r)>8 and r[8] else None} for r in arr]
s=load("k00100.json","hk00100"); h=load("khstech.json","hkHSTECH"); hsi=load("khsi.json","hkHSI")
def between(a,d1,d2): return [r for r in a if d1<=r["date"]<=d2]
# print Sept-Oct data
for r in between(s,"2026-09-01","2026-10-12"):
    print(r["date"], r["open"], r["close"], r["high"], r["low"], round(r["vol"]/1e6,2))
print("--- relative since 11/25 close")
base=s[[i for i,r in enumerate(s) if r["date"]=="2026-11-25"][0]]["close"]
baseh=h[[i for i,r in enumerate(h) if r["date"]=="2026-11-25"][0]]["close"]
basei=hsi[[i for i,r in enumerate(hsi) if r["date"]=="2026-11-25"][0]]["close"]
print("base",base,baseh,basei)
print("00100 since 11/25 close: %.1f%%" % ((s[-1]["close"]/base-1)*100))
print("HSTECH since 11/25: %.1f%%" % ((h[-1]["close"]/baseh-1)*100))
print("HSI since 11/25: %.1f%%" % ((hsi[-1]["close"]/basei-1)*100))
print("00100 since 12/2 close: %.1f%%" % ((s[-1]["close"]/111.3-1)*100))
print("00100 Dec MTD (from 11/30 114.2): %.1f%%" % ((s[-1]["close"]/114.2-1)*100))
print("peak 240 -> 193: %.1f%%" % ((193/240-1)*100))
print("52w high 1330 -> 193: %.1f%%; vs IPO165: %.1f%%" % ((193/1330-1)*100,(193/165-1)*100))
print("max drawdown low 86.8 from 1330: %.1f%%" % ((86.8/1330-1)*100))
# 20d realized vol
import statistics, math
cl=[r["close"] for r in s]
rets=[cl[i]/cl[i-1]-1 for i in range(len(cl)-20,len(cl))]
print("20d ann vol: %.0f%%" % (statistics.stdev(rets)*math.sqrt(252)*100))
# avg true range last 10 days %
trs=[]
for i in range(len(s)-10,len(s)):
    trs.append((s[i]["high"]-s[i]["low"])/s[i-1]["close"]*100)
print("avg daily range last10: %.1f%%" % (sum(trs)/len(trs)))
# amount 12/15
print("12/15 amount(亿)", s[-1]["amount"]/1e4, "vol", s[-1]["vol"]/1e6)
