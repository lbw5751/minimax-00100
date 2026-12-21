#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MINIMAX(00100.HK) 每日数据抓取 + 交易日校验 + 一键重建。

用法:
  python3 daily_fetch.py            # 抓数、校验、写 daily.json 及各自数据文件
  python3 daily_fetch.py --rebuild  # 抓数后重建看板与小程序，并刷新发布包 dist/（live.html + 自动跳转的 index.html）

自动可抓: 腾讯日线(300日) + 恒指/恒生科技(130日)、东方财富港股通持股(全量)。
人工字段: 南向逐日净买入 / 全日沽空 -> manual_daily.json；新闻 -> events.json；
股东/股本/未平仓空仓等静态事实 -> brief_data.py 的 STATIC。
重建完全由数据驱动（brief_data.load()），缺少的人工字段在页面上显示"未获取到"，不估算。
"""
import json, os, sys, urllib.request, urllib.parse, datetime as dt, shutil, glob
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0"}
TZ = dt.timezone(dt.timedelta(hours=8))

def fetch(url, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()

def save(name, raw):
    with open(os.path.join(BASE, name), "wb") as f:
        f.write(raw)

HK_FLOAT_SHARES = 271377649  # 00100 港股本（与历史换手率口径一致）

def kline(code, n, fname):
    raw = fetch(f"https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param={code},day,,,{n},qfq")
    obj = json.loads(raw)
    node = obj["data"][code]
    rows = node.get("qfqday") or node.get("day")
    if code == "hk00100":
        # 腾讯日线偶发当日换手率字段为 0（如 2026-12-21），用成交量/港股本补齐
        for r in rows:
            try:
                if len(r) > 8 and float(r[7]) == 0 and float(r[5]) > 0:
                    r[7] = "%.2f" % (float(r[5]) / HK_FLOAT_SHARES * 100)
            except Exception:
                pass
        raw = json.dumps(obj, ensure_ascii=False).encode()
    save(fname, raw)
    return rows

def eastmoney_hold():
    rows = []
    for page in (1, 2, 3, 4):
        q = urllib.parse.quote('(SECURITY_CODE="00100")')
        url = ("https://datacenter-web.eastmoney.com/api/data/v1/get?reportName=RPT_MUTUAL_HOLD_DET"
               "&columns=ALL&filter=" + q + "&pageNumber=" + str(page) +
               "&pageSize=50&sortColumns=HOLD_DATE&sortTypes=-1")
        raw = fetch(url)
        if page == 1:
            save("hsgt_raw.json", raw)
        d = json.loads(raw)
        data = d["result"]["data"] if d.get("result") else []
        rows += data
        if len(data) < 50:
            break
    return rows

LOADER_HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0F1E33">
<meta name="robots" content="noindex">
<title>MINIMAX 盯盘</title>
<style>html,body{margin:0;height:100%;background:#E9EDF3;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
.box{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;color:#1F2328}
.dot{width:26px;height:26px;border:3px solid #C7D2E4;border-top-color:#3B82F6;border-radius:50%;animation:sp .8s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
.t{font-size:14px}a{color:#3B82F6;font-size:13px;text-decoration:none}</style></head>
<body><div class="box"><div class="dot"></div><div class="t">正在加载最新盯盘页…</div><a id="go" href="live.html">没有自动跳转？点这里</a></div>
<script>
(function(){
  var u = 'live.html?v=' + Date.now();
  var a = document.getElementById('go'); if (a) a.href = u;
  location.replace(u);
})();
</script></body></html>
"""


def write_dist():
    """发布包：dist/live.html = 真正的小程序页；dist/index.html = 自动跳转页。
    根网址固定 https://lbw5751.github.io/minimax-00100/ ：每次打开都带新的时间戳跳到 live.html?v=<now>，
    所以永远拿到最新页面，不用再手动改 ?v= 日期。"""
    os.makedirs(os.path.join(BASE, "dist"), exist_ok=True)
    app = open(os.path.join(BASE, "minimax_miniapp.html"), encoding="utf-8").read()
    open(os.path.join(BASE, "dist", "live.html"), "w", encoding="utf-8").write(app)
    open(os.path.join(BASE, "dist", "index.html"), "w", encoding="utf-8").write(LOADER_HTML)
    open(os.path.join(BASE, "dist", ".nojekyll"), "w").write("")


def main():
    rebuild = "--rebuild" in sys.argv
    today = dt.datetime.now(TZ).strftime("%Y-%m-%d")

    a300 = kline("hk00100", 300, "k300_hk00100.json")
    kline("hkHSI", 130, "k130_hkHSI.json")
    kline("hkHSTECH", 130, "k130_hkHSTECH.json")

    rows = eastmoney_hold()
    agg = defaultdict(lambda: dict(num=0, ratio=0.0, cap=0.0, close=None, chg=None))
    for r in rows:
        k = r["HOLD_DATE"][:10]
        a = agg[k]
        a["num"] += r["HOLD_NUM"]; a["ratio"] += r["HOLD_SHARES_RATIO"]; a["cap"] += r["HOLD_MARKET_CAP"]
        a["close"] = r["CLOSE_PRICE"]; a["chg"] = r["CHANGE_RATE"]
    hs = {k: dict(num=agg[k]["num"], ratio=round(agg[k]["ratio"], 2), cap=agg[k]["cap"],
                  close=agg[k]["close"], chg=agg[k]["chg"]) for k in agg}
    json.dump(hs, open(os.path.join(BASE, "hsgt_hold.json"), "w"), ensure_ascii=False)
    hdates = sorted(hs)

    last, prev = a300[-1], a300[-2]
    c, pc = float(last[2]), float(prev[2])
    bar = dict(date=last[0], open=float(last[1]), close=c, high=float(last[3]), low=float(last[4]),
               amt=round(float(last[8]) / 1e4, 2), turn=float(last[7]),
               chg_pct=round((c / pc - 1) * 100, 2), prev_close=pc)

    manual_file = os.path.join(BASE, "manual_daily.json")
    manual = json.load(open(manual_file)) if os.path.exists(manual_file) else {}
    m_today = manual.get(bar["date"], {})
    missing_manual = [k for k in ("south", "short", "sr") if m_today.get(k) is None]

    out = dict(
        fetched_at=dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S +08"),
        today=today, latest_trade_date=bar["date"], is_fresh=(bar["date"] == today),
        bar=bar,
        hsgt=dict(latest_date=hdates[-1], num_wan=round(hs[hdates[-1]]["num"] / 1e4, 2),
                  ratio=hs[hdates[-1]]["ratio"], days_available=len(hdates), t_minus_2_note=True),
        manual_missing=missing_manual,
    )
    json.dump(out, open(os.path.join(BASE, "daily.json"), "w"), ensure_ascii=False, indent=1)

    print(f"[{out['fetched_at']}] 最新交易日 {bar['date']}  收 {c:.2f}  {bar['chg_pct']:+.2f}%  "
          f"成交 {bar['amt']:.2f} 亿  换手 {bar['turn']:.2f}%")
    print(f"行情是否更新到今日({today}): {'是' if out['is_fresh'] else '否 —— 非交易日或数据尚未更新'}")
    print(f"港股通持股最新 {hdates[-1]}：{out['hsgt']['num_wan']:.2f} 万股 / {out['hsgt']['ratio']:.2f}% "
          f"（可回溯 {len(hdates)} 个交易日，T-2 口径）")
    if missing_manual:
        print(f"⚠ 人工字段缺失（{bar['date']}）：{', '.join(missing_manual)} 未补录（manual_daily.json），页面将显示\"未获取到\"")
    print("→ 已写 daily.json / k300_hk00100.json / k130_*.json / hsgt_hold.json / hsgt_raw.json")

    if rebuild:
        if not out["is_fresh"]:
            print("⚠ 最新交易日不是今天（可能非交易日/数据未出），仍按最新可得数据重建")
        import subprocess
        for script in ("build_dashboard.py", "build_miniapp.py"):
            r = subprocess.run([sys.executable, script], cwd=BASE)
            if r.returncode != 0:
                print("✗", script, "失败"); sys.exit(1)
        write_dist()
        dash = sorted(glob.glob(os.path.join(BASE, "minimax_dashboard_*.html")))[-1]
        print("→ 已重建", os.path.basename(dash), "/ minimax_miniapp.html，并刷新 dist/live.html + dist/index.html（自动跳转页）")

if __name__ == "__main__":
    main()
