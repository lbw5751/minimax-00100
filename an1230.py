import json
d=json.load(open('/workspace/.tmp_min1230.json'))
a=d['result']['data']
prev=227.4
# 逐分钟
rows=[]
for x in a:
    rows.append((x['m'],int(x['v']),float(x['p']),float(x['avg_p']),float(x['a'])))
totv=sum(r[1] for r in rows); tota=sum(r[4] for r in rows)
print('分钟数',len(rows),'累计量(万股)',round(totv/1e4,2),'累计额(亿)',round(tota/1e8,2),'VWAP',round(tota/totv,2))
# 高低点
hi=max(rows,key=lambda r:r[2]); lo=min(rows,key=lambda r:r[2])
print('分钟收盘最高',hi[0],hi[2],'最低',lo[0],lo[2])
# 分时段量能
def bucket(t0,t1):
    s=[r for r in rows if t0<=r[0][:5]<t1]
    return sum(r[1] for r in s)/1e4, sum(r[4] for r in s)/1e8, len(s)
for t0,t1 in [('09:30','09:38'),('09:38','09:45'),('09:45','09:52'),('09:52','10:00'),('10:00','10:10'),('10:10','10:20'),('10:20','10:30'),('10:30','10:40')]:
    v,am,n=bucket(t0,t1); print(t0,t1,'量(万股)',round(v,1),'额(亿)',round(am,2))
# 低于均价分钟
below=sum(1 for r in rows if r[2]<r[3])
print('分钟收盘低于均价',below,'/',len(rows))
# 破位时间点
for lvl in [223.2,221.0,218.2,214.0,211.2,209.0]:
    first=[r[0] for r in rows if r[2]<lvl]
    print('首次收低于',lvl,':',first[0] if first else '未破')
# 10:00后 量
v1000=sum(r[1] for r in rows if r[0]>='10:00')/1e4
print('10:00后量(万股)',round(v1000,1))
# 与昨日同期对比
d2=json.load(open('/workspace/.tmp_min1229h.json'))['result']['data']
r2=[(x['m'],int(x['v']),float(x['p']),float(x['avg_p']),float(x['a'])) for x in d2]
n=len(rows)
v2=sum(r[1] for r in r2[:n]); a2=sum(r[4] for r in r2[:n])
print('昨日前%d分钟 量(万股)'%n,round(v2/1e4,1),'额(亿)',round(a2/1e8,2),'昨同期价',r2[n-1][2],'均价',round(a2/v2,2))
print('今日量/昨日同期',round(totv/v2*100,1),'%')
print('昨日全天 量(万股)',round(sum(r[1] for r in r2)/1e4,1),'额(亿)',round(sum(r[4] for r in r2)/1e8,2))
print('今日已占昨日全天量',round(totv/sum(r[1] for r in r2)*100,1),'%')
# 近10分钟
last10=rows[-10:]
print('近10分钟',last10[0][0],last10[-1][0],'收',last10[-1][2],'均价',last10[-1][3])
