import json, datetime

def load(fn, key):
    d = json.load(open(fn))
    node = d["data"][key]
    arr = node.get("qfqday") or node.get("day")
    rows = []
    for r in arr:
        rows.append({
            "date": r[0], "open": float(r[1]), "close": float(r[2]),
            "high": float(r[3]), "low": float(r[4]), "vol": float(r[5]),
            "turnover": float(r[7]) if len(r) > 7 and r[7] else None,
            "amount_wan": float(r[8]) if len(r) > 8 and r[8] else None,
        })
    return rows

s = load("k00100.json", "hk00100")
hsi = load("khsi.json", "hkHSI")
hst = load("khstech.json", "hkHSTECH")
print("rows", len(s), s[0]["date"], s[-1]["date"])
print("latest 45 days:")
print("date       open    close   high    low     chg%    vol(M)  amount(亿)  turnover%")
for i in range(max(0, len(s)-45), len(s)):
    r = s[i]; p = s[i-1]["close"] if i>0 else r["open"]
    chg = (r["close"]/p-1)*100
    print(f"{r['date']} {r['open']:7.2f} {r['close']:7.2f} {r['high']:7.2f} {r['low']:7.2f} {chg:7.2f} {r['vol']/1e6:8.2f} {r['amount_wan']/1e4 if r['amount_wan'] else 0:9.2f} {r['turnover']:8.2f}")

def ret(arr, n):
    if len(arr) <= n: return None
    return (arr[-1]["close"]/arr[-1-n]["close"]-1)*100

for name, a in [("00100", s), ("HSI", hsi), ("HSTECH", hst)]:
    print(name, "last", a[-1]["date"], a[-1]["close"], {f"{n}d": round(ret(a,n),2) if ret(a,n) is not None else None for n in [1,5,10,20,40,60,120]})

# MAs
closes = [r["close"] for r in s]
for n in [5,10,20,30,50,60,120,250]:
    if len(closes) >= n:
        print(f"MA{n}: {sum(closes[-n:])/n:.2f}")

# 52w high/low
recent = s[-250:]
hi = max(recent, key=lambda r: r["high"]); lo = min(recent, key=lambda r: r["low"])
print("52w high", hi["date"], hi["high"], "low", lo["date"], lo["low"])
# drawdown from 52w high
print("drawdown from 52w high: %.2f%%" % ((closes[-1]/hi["high"]-1)*100))
# last 60d high/low
r60 = s[-60:]
h60 = max(r60, key=lambda r: r["high"]); l60 = min(r60, key=lambda r: r["low"])
print("60d high", h60["date"], h60["high"], "low", l60["date"], l60["low"])
# last 20d high/low
r20 = s[-20:]
print("20d high", max(r20, key=lambda r: r["high"]), "20d low", min(r20, key=lambda r: r["low"]))

# volume stats
import statistics
v60 = [r["vol"] for r in s[-61:-1]]
print("avg vol 60d (prev, M): %.2f" % (sum(v60)/len(v60)/1e6))
print("last vol M: %.2f, ratio to avg: %.2f" % (s[-1]["vol"]/1e6, s[-1]["vol"]/(sum(v60)/len(v60))))

# biggest moves last 40 days
print("big moves (>8%) last 40d:")
for i in range(len(s)-40, len(s)):
    if i <= 0: continue
    chg = (s[i]["close"]/s[i-1]["close"]-1)*100
    if abs(chg) >= 8:
        print(s[i]["date"], round(chg,2), "close", s[i]["close"], "volM", round(s[i]["vol"]/1e6,2))

# amount stats
a60 = [r["amount_wan"] for r in s[-61:-1] if r["amount_wan"]]
print("avg amount 60d (亿): %.2f" % (sum(a60)/len(a60)/1e4))
