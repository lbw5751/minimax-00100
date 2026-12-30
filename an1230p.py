import json
d=json.load(open('/workspace/.tmp_min1230p.json'))['result']['data']
rows=[(x['m'][:5],int(x['v']),float(x['p']),float(x['avg_p']),float(x['a'])) for x in d]
prev=227.4
print('条数',len(rows),'首条',rows[0][0],'末条',rows[-1][0])
# 上午/下午分段
am=[r for r in rows if r[0]<'12:00']; pm=[r for r in rows if r[0]>='13:00']
for name,seg in [('上午',am),('下午',pm)]:
    if seg:
        v=sum(r[1] for r in seg); a=sum(r[4] for r in seg)
        print(name,seg[0][0],'→',seg[-1][0],'量万股',round(v/1e4,1),'额亿',round(a/1e8,2),'收',seg[-1][2],'均价',round(a/v,2))
# 全天高/低与时间
hi=max(rows,key=lambda r:r[2]); lo=min(rows,key=lambda r:r[2])
print('分钟收盘最高',hi[0],hi[2],'最低',lo[0],lo[2])
# 关键时点
for hh in ['10:40','10:50','11:00','11:15','11:30','13:00','13:05','13:15','13:30','13:45','14:00','14:15','14:30','14:45']:
    hit=[r for r in rows if r[0]==hh]
    if hit: print(hh, '价',hit[0][2],'均',hit[0][3],'量',hit[0][1])
# 半小时量能
import collections
b=collections.OrderedDict()
for r in rows:
    hh,mm=r[0].split(':'); mm=int(mm)
    key=hh+':'+('%02d'%(mm//30*30))
    b.setdefault(key,[0,0,[]])
    b[key][0]+=r[1]; b[key][1]+=r[4]; b[key][2].append(r[2])
print('半小时量能:')
for k,v in b.items():
    print(' ',k,'量万股',round(v[0]/1e4,1),'额亿',round(v[1]/1e8,2),'段末价',v[2][-1])
# 破位点
for lvl in [201.5,196,193,192.2,186,185,182.4]:
    f=[r[0] for r in rows if r[2]<lvl]
    print('首次收低于',lvl,':',f[0] if f else '未破')
# 低于均价分钟数
below=sum(1 for r in rows if r[2]<r[3]); print('低于均价分钟',below,'/',len(rows))
# 尾段：14:00后反弹
seg=[r for r in rows if r[0]>='14:00']
print('14:00后最低',min(r[2] for r in seg),'14:48现',seg[-1][2])
