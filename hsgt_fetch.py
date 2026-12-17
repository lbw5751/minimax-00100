
import json, urllib.request, urllib.parse
rows=[]
for page in [1,2,3]:
    url=("https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPT_MUTUAL_HOLD_DET"
         "&columns=ALL&filter="+urllib.parse.quote('(SECURITY_CODE="00100")')+
         "&pageNumber="+str(page)+"&pageSize=50&sortColumns=HOLD_DATE&sortTypes=-1")
    d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=20).read())
    data=d["result"]["data"] if d.get("result") else []
    rows+=data
    if len(data)<50: break
print("rows",len(rows))
from collections import defaultdict
agg=defaultdict(lambda: dict(num=0,ratio=0.0,cap=0.0,close=None,chg=None,parts=[]))
for r in rows:
    k=r["HOLD_DATE"][:10]
    a=agg[k]; a["num"]+=r["HOLD_NUM"]; a["ratio"]+=r["HOLD_SHARES_RATIO"]; a["cap"]+=r["HOLD_MARKET_CAP"]
    a["close"]=r["CLOSE_PRICE"]; a["chg"]=r["CHANGE_RATE"]; a["parts"].append((r["PARTICIPANT_CODE"],r["HOLD_NUM"],r["HOLD_SHARES_RATIO"]))
for k in sorted(agg, reverse=True)[:15]:
    a=agg[k]
    print(k, f"shares {a['num']/1e4:.2f}万 ratio {a['ratio']:.2f}% cap {a['cap']/1e8:.2f}亿 close {a['close']} chg {a['chg']} parts {a['parts']}")
json.dump({k:dict(num=agg[k]["num"],ratio=round(agg[k]["ratio"],2),cap=agg[k]["cap"],close=agg[k]["close"],chg=agg[k]["chg"]) for k in agg}, open("hsgt_hold.json","w"), ensure_ascii=False)
