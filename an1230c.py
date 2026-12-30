import json
d=json.load(open('/workspace/.tmp_min1230c.json'))['result']['data']
rows=[(x['m'][:5],int(x['v']),float(x['p']),float(x['avg_p']),float(x['a'])) for x in d]
prev=227.4
print('条数',len(rows))
am=[r for r in rows if r[0]<'12:00']; pm=[r for r in rows if '13:00'<=r[0]<'16:00']; ca=[r for r in rows if r[0]>='16:00']
for nm,seg in [('上午',am),('下午',pm),('收市竞价',ca)]:
    v=sum(r[1] for r in seg); a=sum(r[4] for r in seg)
    print(nm,seg[0][0],'→',seg[-1][0],'量万股',round(v/1e4,1),'额亿',round(a/1e8,2),'收',seg[-1][2],'均价',round(a/v,2))
totv=sum(r[1] for r in rows); tota=sum(r[4] for r in rows)
print('全天',round(totv/1e4,1),'万股',round(tota/1e8,2),'亿 VWAP',round(tota/totv,2),'收盘',rows[-1][2],round((rows[-1][2]/prev-1)*100,2),'%')
print('最高(分钟收)',max(r[2] for r in rows),'最低',min(r[2] for r in rows))
# 下午走势
for t in ['13:00','13:30','14:00','14:30','14:33','14:40','14:50','15:00','15:04','15:08','15:15','15:30','15:45','15:55','15:59']:
    hit=[r for r in rows if r[0]==t]
    if hit: print(t,'价',hit[0][2],'均',hit[0][3],'量',hit[0][1])
# 15:00 后
s=[r for r in rows if r[0]>='15:00']
print('15:00后量万股',round(sum(r[1] for r in s)/1e4,1),'额亿',round(sum(r[4] for r in s)/1e8,2),'最低',min(r[2] for r in s),'最高',max(r[2] for r in s))
# 最后15分钟
s2=[r for r in rows if '15:45'<=r[0]<'16:00']
print('15:45-15:59 量万股',round(sum(r[1] for r in s2)/1e4,1),'收盘',s2[-1][2])
# 低于均价分钟
print('低于均价分钟',sum(1 for r in rows if r[2]<r[3]),'/',len(rows))
# 半小时量能
import collections
b=collections.OrderedDict()
for r in rows:
    hh,mm=r[0].split(':'); mm=int(mm)
    key=hh+':'+('%02d'%(mm//30*30)) if hh<'16' else '拍卖'
    b.setdefault(key,[0,0,[]]); b[key][0]+=r[1]; b[key][1]+=r[4]; b[key][2].append(r[2])
for k,v in b.items(): print(' ',k,'量万股',round(v[0]/1e4,1),'额亿',round(v[1]/1e8,2),'段末价',v[2][-1])
