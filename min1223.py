import json, collections
d=json.load(open('/workspace/.tmp_min1223.json'))['result']['data']
rows=[(r['m'],float(r['p']),int(float(r['v'])),float(r['a']),float(r['avg_p'])) for r in d]
lo=min(rows,key=lambda x:x[1]); hi=max(rows,key=lambda x:x[1])
print("first",rows[0],"last",rows[-1])
print("low",lo,"high",hi)
am=[r for r in rows if r[0]<'12:00']; pm=[r for r in rows if '12:00'<=r[0]<'16:00']; ca=[r for r in rows if r[0]>='16:00']
print("AM vol",sum(r[2] for r in am),"PM vol",sum(r[2] for r in pm),"CA",sum(r[2] for r in ca))
for t in ['09:30:00','09:45:00','10:00:00','10:15:00','10:30:00','11:00:00','11:30:00','13:00:00','13:15:00','13:30:00','14:00:00','14:30:00','15:00:00','15:30:00','15:45:00','15:59:00','16:08:00']:
    for r in rows:
        if r[0]==t: print(t, r[1], r[4], r[2])
b=collections.OrderedDict()
for r in rows:
    h,mi=r[0].split(':')[:2]
    key=h+":"+str((int(mi)//15)*15).zfill(2)
    b[key]=b.get(key,0)+r[2]
print(dict(b))
print("below prev close minutes", sum(1 for r in rows if r[1]<226.6), "of", len(rows))
print("minutes at/above 240", sum(1 for r in rows if r[1]>=240))
