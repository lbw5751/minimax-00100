import json
d=json.load(open('/workspace/mmx/k45.json'))['data']['hk00100']['qfqday']
rows=[(r[0],float(r[1]),float(r[2]),float(r[3]),float(r[4])) for r in d]
closes=[r[2] for r in rows]; highs=[r[3] for r in rows]; lows=[r[4] for r in rows]
print("n",len(rows),"first",rows[0][0],"last",rows[-1][0])
def ma(n): return round(sum(closes[-n:])/n,2)
print("MA5",ma(5),"MA10",ma(10),"MA20",ma(20),"MA30",ma(30))
trs=[]
for i in range(1,len(rows)):
    trs.append(max(highs[i]-lows[i],abs(highs[i]-closes[i-1]),abs(lows[i]-closes[i-1])))
print("ATR14",round(sum(trs[-14:])/14,2))
# 近10日振幅均值
amps=[round((highs[i]-lows[i])/closes[i-1]*100,2) for i in range(len(rows)-10,len(rows))]
print("amps10",amps,"avg",round(sum(amps)/len(amps),2))
# RSI14
gains=[];losses=[]
for i in range(1,len(rows)):
    ch=closes[i]-closes[i-1]
    gains.append(max(ch,0));losses.append(max(-ch,0))
ag=sum(gains[-14:])/14; al=sum(losses[-14:])/14
print("RSI14",round(100-100/(1+ag/al),1))
print("last row",rows[-1])
print("20d high",max(highs[-20:]),"20d low",min(lows[-20:]))
