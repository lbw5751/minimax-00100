# -*- coding: utf-8 -*-
import json, collections
d=json.load(open('/workspace/.tmp_min1229h.json'))['result']['data']
rows=[(r['m'],float(r['p']),int(float(r['v'])),float(r['a']),float(r['avg_p'])) for r in d]
print('n',len(rows))
print('first',rows[0],'last',rows[-1])
hi=max(rows,key=lambda x:x[1]); lo=min(rows,key=lambda x:x[1])
print('high',hi,'low',lo)
am=[r for r in rows if r[0]<'12:00']; pm=[r for r in rows if '12:00'<=r[0]<'16:00']; ca=[r for r in rows if r[0]>='16:00']
print('AM vol',sum(r[2] for r in am),'PM vol',sum(r[2] for r in pm),'CA vol',sum(r[2] for r in ca))
for t in ['09:30:00','09:38:00','09:45:00','09:50:00','10:00:00','10:15:00','10:30:00','10:45:00','11:00:00','11:15:00','11:30:00','11:45:00','12:00:00','13:00:00','13:15:00','13:30:00','13:45:00','14:00:00','14:15:00','14:30:00','14:45:00','15:00:00','15:15:00','15:30:00','15:45:00','15:59:00','16:08:00']:
    for r in rows:
        if r[0]==t: print(t,r[1],r[4],r[2])
# 15-min buckets
b=collections.OrderedDict()
for r in rows:
    h,mi=r[0].split(':')[:2]
    k=h+":"+str((int(mi)//15)*15).zfill(2)
    b[k]=b.get(k,0)+r[2]
print(dict(b))
print('minutes above 240.8:',sum(1 for r in rows if r[1]>=240.8),'/',len(rows))
print('minutes below 230:',sum(1 for r in rows if r[1]<230),'/',len(rows))
print('minutes below avg:',sum(1 for r in rows if r[1]<r[4]))
# time above/below prev close 230
print('above 230 minutes', sum(1 for r in rows if r[1]>=230))
# where did high 243 occur
for r in rows:
    if r[1]>=241: print('hi', r)
print('--- tail 30 min')
for r in rows[-20:]: print(r[0], r[1], r[2], r[3]/1e4)
