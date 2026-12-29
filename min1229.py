# -*- coding: utf-8 -*-
import json
d=json.load(open('/workspace/.tmp_min1229.json'))
data=d['result']['data']
print('n',len(data))
print('last', data[-1])
rows=[]
for x in data:
    t=x['m']; p=float(x['p']); v=float(x['v']); a=float(x['a']) if x.get('a') else 0; avg=float(x['avg_p']) if x.get('avg_p') else 0
    rows.append((t,p,v,a,avg))
for r in rows:
    print(r[0], r[1], int(r[2]), round(r[3]/1e4,1), r[4])
