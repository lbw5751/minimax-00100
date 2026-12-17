
import json, urllib.request, datetime as dt, statistics, math
url="https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param=hk00100,day,,,400,qfq"
req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
d=json.loads(urllib.request.urlopen(req, timeout=20).read())
arr=d["data"]["hk00100"]["qfqday"]
rows=[]
for r in arr:
    rows.append(dict(date=r[0],o=float(r[1]),c=float(r[2]),h=float(r[3]),l=float(r[4]),v=float(r[5]),amt=float(r[8]) if len(r)>8 and r[8] else None))
print("n=",len(rows),rows[0]["date"],rows[-1]["date"])
for r in rows[-10:]:
    prev=rows[rows.index(r)-1]["c"]
    r["chg"]=(r["c"]/prev-1)*100
print("last 10 trading days:")
for r in rows[-10:]:
    print(r["date"], f"O {r['o']:.1f} H {r['h']:.1f} L {r['l']:.1f} C {r['c']:.1f} chg {r['chg']:+.2f}% vol {r['v']/1e6:.2f}M amt {r['amt']/1e4 if r['amt'] else 0:.1f}亿")

cl=[r["c"] for r in rows]
def ma(n): return sum(cl[-n:])/n
for n in [5,10,20,30,50,60,120]: print(f"MA{n}: {ma(n):.2f}  (price/MA {cl[-1]/ma(n)*100-100:+.1f}%)")
def rsi(vals,n=14):
    g=[];l=[]
    for i in range(1,len(vals)):
        c=vals[i]-vals[i-1]; g.append(max(c,0)); l.append(max(-c,0))
    ag=sum(g[:n])/n; al=sum(l[:n])/n
    for i in range(n,len(g)):
        ag=(ag*(n-1)+g[i])/n; al=(al*(n-1)+l[i])/n
    return 100-100/(1+ag/al) if al else 100
print("RSI14:", round(rsi(cl),1))
# ATR14 %
trs=[]
for i in range(1,len(rows)):
    a=rows[i]; p=rows[i-1]["c"]
    trs.append(max(a["h"]-a["l"], abs(a["h"]-p), abs(a["l"]-p))/p*100)
atr14=sum(trs[-14:])/14
print("ATR14 %%: %.2f ; last TR%%: %.2f" % (atr14, trs[-1]))
# 10d & 20d realized vol (annualized and daily)
for n in [5,10,20,60]:
    rr=[(rows[i]["c"]/rows[i-1]["c"]-1) for i in range(len(rows)-n,len(rows))]
    print(f"{n}d daily sd {statistics.stdev(rr)*100:.2f}%  ann {statistics.stdev(rr)*math.sqrt(252)*100:.0f}%")
# Bollinger
import statistics as st
for n in [20]:
    m=sum(cl[-n:])/n; sd=st.pstdev(cl[-n:]); print("BB20", round(m-sd,1), round(m,1), round(m+sd,1))
# MACD
def ema(vals,n):
    k=2/(n+1); e=vals[0]
    for v in vals[1:]: e=v*k+e*(1-k)
    return e
e12=ema(cl,12); e26=ema(cl,26)
# compute properly series
def ema_series(vals,n):
    k=2/(n+1); out=[vals[0]]
    for v in vals[1:]: out.append(v*k+out[-1]*(1-k))
    return out
e12s=ema_series(cl,12); e26s=ema_series(cl,26)
dif=[a-b for a,b in zip(e12s,e26s)]; dea=ema_series(dif,9)
print("MACD DIF %.2f DEA %.2f HIST %.2f" % (dif[-1], dea[-1], (dif[-1]-dea[-1])*2))
# volume avg
for n in [5,10,20]:
    av=sum(r["v"] for r in rows[-n-1:-1])/n
    print(f"avg vol prev {n}d: {av/1e6:.2f}M ; today ratio {rows[-1]['v']/av:.2f}x")
# --- empirical conditional stats over full history ---
rets=[]; 
for i in range(1,len(rows)):
    rets.append((rows[i]["c"]/rows[i-1]["c"]-1)*100)
nxt=[rets[i+1] if i+1<len(rets) else None for i in range(len(rets))]
# align: day i return rets[i] (i from 0 => day1..); next-day return rets[i+1]
allr=[r for r in rets]
print("\nALL: n=%d P(up)=%.1f%% mean=%.2f%% sd=%.2f%%" % (len(allr), sum(1 for x in allr if x>0)/len(allr)*100, sum(allr)/len(allr), statistics.stdev(allr)))
# conditional: today's return >= +3% and close in top half of day's range, and low < prev close (reversal)
def cond(name, f):
    sample=[]; n=len(rows)
    for i in range(1, n-1):
        if f(i): sample.append((rows[i+1]["c"]/rows[i]["c"]-1)*100)
    if not sample: print(name, "n=0"); return
    up=sum(1 for x in sample if x>0)/len(sample)*100
    print(f"{name}: n={len(sample)} P(next up)={up:.1f}% mean={sum(sample)/len(sample):+.2f}% median={statistics.median(sample):+.2f}%")
cond("today ret >= +3%", lambda i: (rows[i]["c"]/rows[i-1]["c"]-1)*100>=3)
cond("today ret between +3% and +10%", lambda i: 3<=(rows[i]["c"]/rows[i-1]["c"]-1)*100<=10)
cond("reversal: low<prev close, ret>+3%", lambda i: rows[i]["l"]<rows[i-1]["c"] and (rows[i]["c"]/rows[i-1]["c"]-1)*100>=3)
cond("after big drop(-8%+)", lambda i: (rows[i]["c"]/rows[i-1]["c"]-1)*100<=-8)
cond("5d ret>+15%", lambda i: (rows[i]["c"]/rows[i-5]["c"]-1)*100>15)
cond("5d ret>+15% and today ret>+3%", lambda i: (rows[i]["c"]/rows[i-5]["c"]-1)*100>15 and (rows[i]["c"]/rows[i-1]["c"]-1)*100>3)
cond("close below MA5 while above MA10 (ret>+3%)", lambda i: (lambda x: x>=3)( (rows[i]["c"]/rows[i-1]["c"]-1)*100 ))
print("\nToday: ret=%.2f%%, 5d=%.1f%%, low<prev close=%s, close in range=%.0f%%" % (rets[-1], (cl[-1]/cl[-6]-1)*100, rows[-1]["l"]<rows[-2]["c"], (rows[-1]["c"]-rows[-1]["l"])/(rows[-1]["h"]-rows[-1]["l"])*100))
