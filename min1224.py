import json
d=json.load(open('/workspace/.tmp_min1224.json'))['result']['data']
rows=[(r['m'],float(r['p']),int(float(r['v'])),float(r['a']),float(r['avg_p'])) for r in d]
lo=min(rows,key=lambda x:x[1]); hi=max(rows,key=lambda x:x[1])
print("first",rows[0],"last",rows[-1])
print("low",lo,"high",hi)
am=[r for r in rows if r[0]<'12:00']; ca=[r for r in rows if r[0]>='12:00']
print("AM vol",sum(r[2] for r in am),"CA",sum(r[2] for r in ca),"total",sum(r[2] for r in rows))
for t in ['09:30:00','09:45:00','10:00:00','10:15:00','10:30:00','10:45:00','11:00:00','11:15:00','11:30:00','11:45:00','11:59:00','12:08:00']:
    for r in rows:
        if r[0]==t: print(t,r[1],r[4],r[2])
import collections
b=collections.OrderedDict()
for r in rows:
    h,mi=r[0].split(':')[:2]
    k=h+":"+str((int(mi)//15)*15).zfill(2)
    b[k]=b.get(k,0)+r[2]
print(dict(b))
print("minutes below 254 (open)", sum(1 for r in rows if r[1]<254.0), "of", len(rows))
print("minutes above 256.4", sum(1 for r in rows if r[1]>256.4))
print("last30min vol", sum(r[2] for r in rows if '11:30'<=r[0]<'12:00'))
