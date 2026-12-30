import json
d=json.load(open('/workspace/mmx/k150_1230.json'))['data']['hk00100']['qfqday']
rows=[(x[0],float(x[1]),float(x[2]),float(x[3]),float(x[4]),float(x[5]),float(x[8])) for x in d]
closes=[r[2] for r in rows]+[186.2]
def ma(n,a): return round(sum(a[-n:])/n,2)
print('MA5',ma(5,closes),'MA10',ma(10,closes),'MA20',ma(20,closes))
h=[r[3] for r in rows]; l=[r[4] for r in rows]; c=[r[2] for r in rows]
trs=[]
for i in range(len(rows)-13,len(rows)):
    trs.append(max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1])))
trs.append(max(228.6-182.4,abs(228.6-227.4),abs(182.4-227.4)))
print('ATR14',round(sum(trs[-14:])/14,2),round(sum(trs[-14:])/14/186.2*100,1),'%')
# Wilder RSI14
g=0;ls=0
ch=[closes[i]-closes[i-1] for i in range(len(closes)-14,len(closes))]
for x in ch:
    if x>0: g+=x
    else: ls-=x
print('RSI(简单)约',round(100-100/(1+g/ls),1) if ls else None)
print('距269.6',round((186.2/269.6-1)*100,1),'距今日低182.4',round((182.4/269.6-1)*100,1))
print('距52周高1330',round((186.2/1330-1)*100,1),'%')
print('市值(亿)',round(186.2*3.5248,1))
print('振幅',round((228.6-182.4)/227.4*100,2),'%')
# 前低列表
for r in rows[-22:]:
    print(r[0],'开',r[1],'收',r[2],'高',r[3],'低',r[4])
