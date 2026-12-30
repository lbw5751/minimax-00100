import json
d=json.load(open('/workspace/mmx/k150_1230.json'))
try:
    k=d['data']['hk00100']['qfqday']
except Exception:
    k=d['data']['hk00100']['day']
rows=[(x[0],float(x[1]),float(x[2]),float(x[3]),float(x[4]),float(x[5]),float(x[8])) for x in k]
print('历史最后3根(不含今日):',rows[-2:])
today=('2026-12-30',223.8,213.6,228.6,207.8,12029125.0,259493.77)
closes=[r[2] for r in rows]+[213.6]
import statistics
def ma(n,arr): return round(sum(arr[-n:])/n,2)
print('MA5',ma(5,closes),'MA10',ma(10,closes),'MA20',ma(20,closes))
# ATR14 含今日 (TR=max(high-low, |high-prevclose|, |low-prevclose|)) 粗略用前14根
c=[r[2] for r in rows]; h=[r[3] for r in rows]; l=[r[4] for r in rows]
trs=[]
for i in range(len(rows)-14,len(rows)):
    tr=max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1]))
    trs.append(tr)
trs.append(max(228.6-207.8,abs(228.6-227.4),abs(207.8-227.4)))
trs=trs[-14:]
print('ATR14含今日',round(sum(trs)/14,2),round(sum(trs)/14/213.6*100,1),'%')
# RSI14 近似
import math
gains=0;losses=0
ch=[c[i]-c[i-1] for i in range(len(c)-14,len(c))]
for x in ch:
    if x>0: gains+=x
    else: losses-=x
rs=gains/losses if losses else 99
print('RSI14含今日',round(100-100/(1+rs),1))
# 回撤
print('距12/28高269.6',round((213.6/269.6-1)*100,1),'% 距今日低207.8',round((207.8/269.6-1)*100,1),'%')
print('距12/29收盘',round((213.6/227.4-1)*100,2),'%','距昨日均价234.3',round((213.6/234.3-1)*100,1),'%')
# 今日振幅
print('振幅',round((228.6-207.8)/227.4*100,2),'%')
print('换手',round(12029125/352480183*100,2),'%（按总股本）, 按流通A股',round(12029125/271377649*100,2),'%')
print('市值(亿)',round(213.6*3.5248,1))
EOF=0
