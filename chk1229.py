# -*- coding: utf-8 -*-
import json, math
d=json.load(open('/workspace/mmx/k45_1229.json'))
k=d['data']['hk00100']
rows=k.get('qfqday') or k.get('day')
print('rows',len(rows))
for r in rows[-22:]:
    print(r)
# indicators up to 12/28 close (exclude 12/29 incomplete bar if date == 2026-12-29)
full=[r for r in rows if r[0] < '2026-12-29']
closes=[float(r[2]) for r in full]
highs=[float(r[3]) for r in full]
lows=[float(r[4]) for r in full]
def ma(n): return round(sum(closes[-n:])/n,2)
print('last close', full[-1][0], closes[-1])
print('MA5',ma(5),'MA10',ma(10),'MA20',ma(20))
# ATR14
trs=[]
for i in range(1,len(full)):
    tr=max(highs[i]-lows[i], abs(highs[i]-closes[i-1]), abs(lows[i]-closes[i-1]))
    trs.append(tr)
atr=sum(trs[-14:])/14
print('ATR14', round(atr,2), 'pct', round(atr/closes[-1]*100,2))
# RSI14 Wilder
gains=[];losses=[]
for i in range(1,len(closes)):
    ch=closes[i]-closes[i-1]
    gains.append(max(ch,0)); losses.append(max(-ch,0))
ag=sum(gains[:14])/14; al=sum(losses[:14])/14
for i in range(14,len(gains)):
    ag=(ag*13+gains[i])/14; al=(al*13+losses[i])/14
print('RSI14', round(100-100/(1+ag/al),1) if al else 100)
# 10-day amplitude
amps=[]
for r in full[-10:]:
    h=float(r[3]); l=float(r[4]); pc=float(full[full.index(r)-1][2])
    amps.append(round((h-l)/pc*100,2))
print('amps10',amps, 'avg', round(sum(amps)/len(amps),2))
# volume last 10
for r in full[-10:]:
    print('V', r[0], r[5], r[8] if len(r)>8 else '')
