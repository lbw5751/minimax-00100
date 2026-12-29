# -*- coding: utf-8 -*-
import json
d=json.load(open('/workspace/mmx/k45_1229c.json'))
rows=d['data']['hk00100']['qfqday']
r=rows
closes=[float(x[2]) for x in r]; highs=[float(x[3]) for x in r]; lows=[float(x[4]) for x in r]
print('last', r[-1][0], closes[-1])
def ma(n): return round(sum(closes[-n:])/n,2)
print('MA5',ma(5),'MA10',ma(10),'MA20',ma(20))
trs=[]
for i in range(1,len(r)):
    tr=max(highs[i]-lows[i], abs(highs[i]-closes[i-1]), abs(lows[i]-closes[i-1])); trs.append(tr)
atr=sum(trs[-14:])/14
print('ATR14', round(atr,2), 'pct', round(atr/closes[-1]*100,2))
gains=[];losses=[]
for i in range(1,len(closes)):
    ch=closes[i]-closes[i-1]; gains.append(max(ch,0)); losses.append(max(-ch,0))
ag=sum(gains[:14])/14; al=sum(losses[:14])/14
for i in range(14,len(gains)):
    ag=(ag*13+gains[i])/14; al=(al*13+losses[i])/14
print('RSI14', round(100-100/(1+ag/al),1))
print('last 3 closes', closes[-3:])
# 跌幅 from 12/26? peak 269.6 on 12/28; low 223.2
print('from 12/28 high 269.6 to today low 223.2:', round((223.2/269.6-1)*100,2))
print('from 12/24 close 258.8 to 227.4:', round((227.4/258.8-1)*100,2))
print('market cap', round(227.4*352480183/1e8,1))
print('turnover today', round(24985019/271377649*100,2))
print('vol ratio vs 12/28', round(24985019/39779516*100,1), 'amt', round(585201.55/978965.51*100,1))
