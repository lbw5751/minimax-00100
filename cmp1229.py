# -*- coding: utf-8 -*-
import json,os
for f,lab in [('/workspace/.tmp_min1224.json','1224'),('/workspace/.tmp_min1228.json','1228'),('/workspace/.tmp_min1229b.json','1229')]:
    if not os.path.exists(f): print(lab,'missing'); continue
    d=json.load(open(f))['result']['data']
    rows=[(x['m'],float(x['p']),float(x['v']),float(x['a'])) for x in d]
    # first 16 minutes
    first=rows[:16]
    s=sum(r[2] for r in first); amt=sum(r[3] for r in first)/1e8
    print(lab,'n',len(rows),'last',rows[-1][0],rows[-1][1],'first16vol',int(s),'amt',round(amt,2))
    # peak/trough in first 16
    ps=[r[1] for r in first]
    print('  hi',max(ps),'lo',min(ps))
    print('  minute vols', [int(r[2]) for r in first])
