import json
d=json.load(open('/workspace/mmx/k45.json'))['data']['hk00100']['qfqday']
rows=[(r[0],float(r[1]),float(r[2]),float(r[3]),float(r[4])) for r in d]
rows.append(('2026-12-24',254.0,258.8,263.8,249.2))
closes=[r[2] for r in rows]; highs=[r[3] for r in rows]; lows=[r[4] for r in rows]
def ma(n): return round(sum(closes[-n:])/n,2)
print("MA5",ma(5),"MA10",ma(10),"MA20",ma(20))
trs=[max(highs[i]-lows[i],abs(highs[i]-closes[i-1]),abs(lows[i]-closes[i-1])) for i in range(1,len(rows))]
print("ATR14",round(sum(trs[-14:])/14,2))
g=[max(closes[i]-closes[i-1],0) for i in range(1,len(rows))]; l=[max(closes[i-1]-closes[i],0) for i in range(1,len(rows))]
print("RSI14",round(100-100/(1+(sum(g[-14:])/14)/(sum(l[-14:])/14)),1))
print("20d high",max(highs[-20:]))
