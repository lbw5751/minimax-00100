import json
d=json.load(open('/workspace/mmx/k150_1230.json'))['data']['hk00100']['qfqday']
for x in d[-16:]:
    print(x[0], '开', x[1], '收', x[2], '高', x[3], '低', x[4], '量万股', round(float(x[5])/1e4,1), '额亿', round(float(x[8])/1e4,2))
