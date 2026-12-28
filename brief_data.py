# -*- coding: utf-8 -*-
"""MINIMAX(00100.HK) 盯盘数据层：全部时序数字、指标、规则文案输入都从 JSON 现算。

跨日每日更新：daily_fetch.py（抓数）→ brief_data.load()（算）→ build_dashboard.py / build_miniapp.py（渲染）。
人工字段：manual_daily.json（south 南向净买入亿 / short 沽空金额亿 / sr 沽空比率%）、
events.json（新闻事件，date+text）、STATIC（股东、股本、未平仓空仓、IPO 价，变动不频繁）。
缺失的字段一律返回 None，由渲染层显示"数据未获取到"，不估算。
"""
import json, os, datetime as dt
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))

def _j(name, default=None):
    p = os.path.join(BASE, name)
    if not os.path.exists(p):
        return default
    return json.load(open(p))

def md(s):
    return s[5:].replace("-", "/") if s else "-"

STATIC = dict(
    name="MINIMAX-W", code="00100.HK",
    total_shares_wan=35248.02,      # A 271,377,649 + B 81,102,534
    a_shares_wan=27137.76, b_shares_wan=8110.25,
    ipo_price=165.0,
    # AAStocks 公司资料（更新 2026/12/10），人工维护
    holders=[dict(name="闫俊杰", tag="创始人/CEO（B 类 7,410.25 万 + A 类 500 万股）", pct=22.44),
             dict(name="阿里巴巴", tag="Alisoft 系（A 类 3,966.26 万股）", pct=11.25),
             dict(name="富途信托", tag="员工股份计划受托人（A 类 2,089.07 万股）", pct=5.93),
             dict(name="罗宇皓", tag="联合创始人（A 类）", pct=4.54)],
    yun_pct=1.99, other_pct=37.40,
    # 未平仓空仓（格隆汇 2026/12/14 口径；无自动接口，人工维护）
    oi=dict(date="2026-12-14", pct=6.68, shares_wan=2353.92, avg_cost=155.40),
)

def _kline(fname, code):
    raw = _j(fname)
    if not raw:
        return []
    node = raw["data"][code]
    arr = node.get("qfqday") or node.get("day") or []
    rows = []
    for r in arr:
        rows.append(dict(date=r[0], o=float(r[1]), c=float(r[2]), h=float(r[3]), l=float(r[4]),
                         v=float(r[5]), turn=float(r[7]), amt=float(r[8]) / 1e4))
    for i, r in enumerate(rows):
        r["chg"] = (r["c"] / rows[i - 1]["c"] - 1) * 100 if i else 0.0
        r["d"] = dt.datetime.strptime(r["date"], "%Y-%m-%d")
    return rows

def load():
    kf = "k300_hk00100.json" if os.path.exists(os.path.join(BASE, "k300_hk00100.json")) else "k130_hk00100.json"
    K = _kline(kf, "hk00100")
    HSI = _kline("k130_hkHSI.json", "hkHSI")
    HST = _kline("k130_hkHSTECH.json", "hkHSTECH")
    n = len(K)
    closes = np.array([r["c"] for r in K]); vols = np.array([r["v"] for r in K])
    last = K[-1]; c = last["c"]

    def ma(p):
        out = [None] * n
        for i in range(p - 1, n):
            out[i] = float(np.mean(closes[i - p + 1:i + 1]))
        return out
    MA = {p: ma(p) for p in (5, 10, 20, 50, 60, 120, 250)}

    def rsi(p=14):
        d = np.diff(closes); up = np.clip(d, 0, None); dn = np.clip(-d, 0, None)
        def sm(x):
            o = np.zeros(len(x)); o[p - 1] = x[:p].mean()
            for i in range(p, len(x)): o[i] = (o[i - 1] * (p - 1) + x[i]) / p
            return o
        au, ad = sm(up), sm(dn)
        if ad[-1] == 0: return 100.0
        return float(100 - 100 / (1 + au[-1] / ad[-1]))

    tr = [max(K[i]["h"] - K[i]["l"], abs(K[i]["h"] - closes[i - 1]), abs(K[i]["l"] - closes[i - 1]))
          for i in range(1, n)]
    atr14 = float(np.mean(tr[-14:])); atr_pct = atr14 / c * 100

    def ema(x, p):
        a = 2 / (p + 1); o = [float(x[0])]
        for v in x[1:]: o.append(o[-1] + a * (float(v) - o[-1]))
        return np.array(o)
    e12, e26 = ema(closes, 12), ema(closes, 26)
    dif = e12 - e26; dea = ema(dif, 9); hist = (dif - dea) * 2

    ret20 = np.diff(np.log(closes[-21:])); vol20 = float(np.std(ret20, ddof=1) * np.sqrt(252) * 100)
    boll_mid = float(closes[-20:].mean()); boll_std = float(closes[-20:].std(ddof=0))
    boll_up = boll_mid + 2 * boll_std; boll_dn = boll_mid - 2 * boll_std

    win52 = K[-250:]
    hi52 = max(r["h"] for r in win52); hi52d = [r["date"] for r in win52 if r["h"] == hi52][-1]
    lo52 = min(r["l"] for r in win52); lo52d = [r["date"] for r in win52 if r["l"] == lo52][-1]
    dd52 = (c / hi52 - 1) * 100; vs_ipo = (c / STATIC["ipo_price"] - 1) * 100
    vr = float(vols[-1] / np.mean(vols[-11:-1])) if n > 11 else None

    W10 = K[-10:]; dates10 = [r["date"] for r in W10]
    chg10 = (c / K[-11]["c"] - 1) * 100 if n > 10 else None
    amp = (last["h"] - last["l"]) / K[-2]["c"] * 100
    pos = (c - last["l"]) / (last["h"] - last["l"]) * 100 if last["h"] > last["l"] else 50.0
    mcap = c * STATIC["total_shares_wan"] / 1e4; fcap = c * STATIC["a_shares_wan"] / 1e4

    # 指数与相对表现
    def cmap(rows):
        return {r["date"]: r["c"] for r in rows}
    hm, tm = cmap(HSI), cmap(HST)
    def pchg(m):
        ks = sorted(m); return {ks[i]: (m[ks[i]] / m[ks[i - 1]] - 1) * 100 for i in range(1, len(ks))}
    hchg, tchg = pchg(hm), pchg(tm)
    def prevkey(m, d):
        ks = [x for x in sorted(m) if x < d]; return ks[-1] if ks else None
    base_d = prevkey(hm, dates10[0]); base_s = K[-11]["c"] if n > 10 else None
    rel10 = []
    for r in W10:
        d = r["date"]
        if d in hm and d in tm and base_d:
            rel10.append(dict(d=d, s=(r["c"] / base_s - 1) * 100, h=(hm[d] / hm[base_d] - 1) * 100,
                              k=(tm[d] / tm[base_d] - 1) * 100))
        else:
            rel10.append(dict(d=d, s=None, h=None, k=None))
    idx_rows = [dict(d=r["date"], s=r["chg"], h=hchg.get(r["date"]), k=tchg.get(r["date"])) for r in W10]
    hst_today = tchg.get(last["date"]); hsi_today = hchg.get(last["date"])
    rel_today = (last["chg"] - hst_today) if hst_today is not None else None
    rel10_tot = (rel10[-1]["s"] - rel10[-1]["k"]) if rel10[-1]["s"] is not None else None

    # 人工字段：南向 / 沽空（缺失 = None）
    manual = _j("manual_daily.json", {})
    def mm(d, key):
        v = manual.get(d, {}).get(key)
        return None if v is None else float(v)
    for r in W10:
        d = r["date"]
        r["south"] = mm(d, "south"); r["short"] = mm(d, "short"); r["sr"] = mm(d, "sr")
    # 累计净买入与连买天数
    cum = 0.0; streak = 0
    for r in W10:
        if r["south"] is None:
            r["cum"] = None; r["streak"] = None; streak = 0
        else:
            cum += r["south"]; r["cum"] = cum
            streak = streak + 1 if r["south"] > 0 else 0
            r["streak"] = streak
    south_vals = [r["south"] for r in W10 if r["south"] is not None]
    cum_avail = round(sum(south_vals), 2) if south_vals else None
    south_missing = [md(r["date"]) for r in W10 if r["south"] is None]
    short_vals = [r["short"] for r in W10 if r["short"] is not None]
    sr_vals = [r["sr"] for r in W10 if r["sr"] is not None]
    avg_short = round(float(np.mean(short_vals)), 2) if short_vals else None
    avg_sr = round(float(np.mean(sr_vals)), 2) if sr_vals else None
    latest_south = W10[-1]["south"]; latest_short = W10[-1]["short"]; latest_sr = W10[-1]["sr"]
    # 连买天数：跨窗口用全量交易日回溯，避免 10 日窗口内被截断
    Kdates = [x["date"] for x in K]
    idx_last = None
    for i in range(len(Kdates) - 1, -1, -1):
        if manual.get(Kdates[i], {}).get("south") is not None:
            idx_last = i; break
    streak_last = None; streak_date = None; streak_sum = None
    if idx_last is not None:
        streak_date = Kdates[idx_last]; streak_last = 0; ssum = 0.0; kk = idx_last
        while kk >= 0:
            v = manual.get(Kdates[kk], {}).get("south")
            if v is None or float(v) <= 0: break
            streak_last += 1; ssum += float(v); kk -= 1
        streak_sum = round(ssum, 2) if streak_last else None

    # 港股通持股（T-2，已是 multidate 全量）
    hs_raw = _j("hsgt_hold.json", {})
    HS = sorted([dict(date=kk, num=v["num"] / 1e4, ratio=float(v["ratio"]), cap=v["cap"] / 1e8,
                      close=v["close"], chg=v["chg"]) for kk, v in hs_raw.items()], key=lambda x: x["date"])
    for i, x in enumerate(HS):
        x["dv"] = round(x["num"] - HS[i - 1]["num"], 2) if i else 0.0
    hlast = HS[-1] if HS else None
    hs_prev5 = HS[-6] if len(HS) >= 6 else (HS[0] if HS else None)
    hs_ratio_chg5 = round(hlast["ratio"] - hs_prev5["ratio"], 2) if hlast and hs_prev5 else None
    hs_a_ratio = round(hlast["num"] / STATIC["a_shares_wan"] * 100, 2) if hlast else None

    # 事件（人工 + 自动行情摘要兜底）
    events = _j("events.json", [])
    ev_map = {}
    for e in events:
        ev_map.setdefault(e["date"], []).append(e["text"])
    timeline = []
    for r in W10:
        d = r["date"]
        txt = "；".join(ev_map[d]) if d in ev_map else None
        if not txt:
            parts = [f"收 {r['c']:.2f}（{r['chg']:+.2f}%）", f"成交 {r['amt']:.2f} 亿", f"换手 {r['turn']:.2f}%"]
            parts.append(f"南向 {('+' + format(r['south'], '.2f') + ' 亿') if r['south'] is not None else '数据未获取到'}")
            parts.append(f"沽空比率 {(format(r['sr'], '.2f') + '%') if r['sr'] is not None else '数据未获取到'}")
            txt = " · ".join(parts) + "（自动摘要）"
        timeline.append(dict(d=d, text=txt, auto=d not in ev_map))
    timeline = timeline[-8:]

    # 关键位：由均线、当日与近期高低点推导
    res, sup = [], []
    cands = [("今高", last["h"]), ("今开", last["o"]), ("今低", last["l"]),
             ("MA5", MA[5][-1]), ("MA10", MA[10][-1]), ("MA20", MA[20][-1]), ("MA60", MA[60][-1]),
             ("近5日高", max(r["h"] for r in K[-5:])), ("近5日低", min(r["l"] for r in K[-5:])),
             ("近20日高", max(r["h"] for r in K[-20:])), ("近20日低", min(r["l"] for r in K[-20:])),
             ("上市以来高", hi52), ("上市以来低", lo52)]
    for nm, v in cands:
        if v is None: continue
        (res if v > c * 1.001 else sup if v < c * 0.999 else []).append((nm, v))
    # 合并同价位
    def merge(lst, asc):
        lst = sorted(lst, key=lambda x: x[1], reverse=not asc)
        out = []
        for nm, v in lst:
            if out and abs(out[-1]["v"] - v) / v < 0.002:
                out[-1]["names"].append(nm)
            else:
                out.append(dict(v=v, names=[nm]))
        return out
    res = merge(res, True)[:4]; sup = merge(sup, False)[:4]

    # 多空信号（规则生成）
    bull, bear, watch = [], [], []
    if streak_last and streak_last >= 2:
        bull.append(f"南向连续 {streak_last} 日净买入，区间累计 {streak_sum:.2f} 亿港元（截至 {md(streak_date)}）")
    elif latest_south is not None and latest_south > 0:
        bull.append(f"今日南向净买入 +{latest_south:.2f} 亿港元")
    elif latest_south is not None and latest_south < 0:
        bear.append(f"今日南向净卖出 {abs(latest_south):.2f} 亿港元")
    if hlast and hs_ratio_chg5 is not None and hs_ratio_chg5 > 0.2:
        bull.append(f"港股通持股比例 {hlast['ratio']:.2f}%（{md(hlast['date'])}，T-2），较 5 个交易日前 +{hs_ratio_chg5:.2f}pct")
    elif hlast and hs_ratio_chg5 is not None and hs_ratio_chg5 < -0.2:
        bear.append(f"港股通持股比例 {hlast['ratio']:.2f}%（{md(hlast['date'])}，T-2），较 5 个交易日前 {hs_ratio_chg5:.2f}pct")
    above = [nm for nm in ("MA5", "MA10", "MA20", "MA60") if MA[int(nm[2:])][-1] is not None and c > MA[int(nm[2:])][-1]]
    below = [nm for nm in ("MA5", "MA10", "MA20", "MA60") if MA[int(nm[2:])][-1] is not None and c < MA[int(nm[2:])][-1]]
    if above: bull.append(f"收盘 {c:.2f} 站在 {'、'.join(above)} 之上")
    if below: bear.append(f"收盘 {c:.2f} 低于 {'、'.join(below)}")
    if rel_today is not None and rel_today > 0.3:
        bull.append(f"今日跑赢恒生科技 {rel_today:+.2f}pct（恒科 {hst_today:+.2f}%，恒指 {hsi_today:+.2f}%）")
    elif rel_today is not None and rel_today < -0.3:
        bear.append(f"今日跑输恒生科技 {rel_today:+.2f}pct（恒科 {hst_today:+.2f}%）")
    if vr is not None:
        if vr >= 1.2: bull.append(f"量比 {vr:.2f}×，成交较近 10 日均量放大")
        else: bear.append(f"量比 {vr:.2f}×，成交较近 10 日均量缩小")
    if latest_sr is not None and avg_sr is not None:
        if latest_sr > avg_sr + 1: bear.append(f"沽空比率 {latest_sr:.2f}%，高于 10 日均值 {avg_sr:.2f}%（沽空金额 {latest_short:.2f} 亿）")
        elif latest_sr < avg_sr - 1: bull.append(f"沽空比率 {latest_sr:.2f}%，低于 10 日均值 {avg_sr:.2f}%")
    if rsi() >= 70: bear.append(f"RSI14 {rsi():.1f}，短线超买")
    elif rsi() <= 30: bull.append(f"RSI14 {rsi():.1f}，短线超卖")
    if vol20 >= 80: bear.append(f"20 日年化波动率 {vol20:.0f}%，波动极大")
    if dd52 <= -50: bear.append(f"距上市以来高 {hi52:.1f} 回撤 {dd52:.1f}%")
    if chg10 is not None and chg10 >= 30: bear.append(f"近 10 日累计 {chg10:+.1f}%，获利盘丰厚")
    if not bull: bull.append("暂无由数据触发的偏多信号")
    if not bear: bear.append("暂无由数据触发的偏空信号")
    def lvl(lst):
        return " → ".join("%.1f（%s）" % (x["v"], "/".join(x["names"])) for x in lst)
    watch.append("上方压力：" + lvl(res) if res else "上方压力：已创新高，无近期压力位")
    watch.append("下方支撑：" + lvl(sup) if sup else "下方支撑：无近期支撑位")
    if streak_date == last["date"] and streak_last:
        watch.append(f"南向能否连续第 {streak_last + 1} 日净买入（今日为第 {streak_last} 日）")
    if latest_sr is not None and avg_sr is not None:
        watch.append(f"沽空比率能否回落（今日 {latest_sr:.2f}%，10 日均值 {avg_sr:.2f}%）")
    if hlast:
        watch.append(f"港股通持股（T-2）下一披露日能否延续 {'抬升' if hs_ratio_chg5 and hs_ratio_chg5 > 0 else '变化'}（最新 {hlast['ratio']:.2f}%，{md(hlast['date'])}）")

    # 近 100 日窗口与相对表现
    K100 = K[-100:]
    b100s = K[-101]["c"] if n > 100 else K[0]["c"]
    bd100 = prevkey(hm, K100[0]["date"])
    rel100 = [dict(d=x["date"], s=(x["c"] / b100s - 1) * 100,
                   h=(hm[x["date"]] / hm[bd100] - 1) * 100 if bd100 else None,
                   k=(tm[x["date"]] / tm[bd100] - 1) * 100 if bd100 else None) for x in K100]
    rel100_tot = dict(s=rel100[-1]["s"], h=rel100[-1]["h"], k=rel100[-1]["k"])
    w100 = K100
    hi100 = max(w100, key=lambda x: x["h"]); lo100 = min(w100, key=lambda x: x["l"])
    mxu100 = max(w100, key=lambda x: x["chg"]); mxd100 = min(w100, key=lambda x: x["chg"])
    b100 = K[len(K) - 101] if n > 100 else K[0]

    # 近 100 日单日涨跌分布（经验频率，非预测）
    win100 = K[-100:]
    buckets = [("大涨 ≥ +5%", lambda x: x >= 5, "#D64541"), ("小涨 0 ~ +5%", lambda x: 0 < x < 5, "#E8A3A1"),
               ("小跌 0 ~ -5%", lambda x: -5 < x < 0, "#8FCFB6"), ("大跌 -5% ~ -10%", lambda x: -10 < x <= -5, "#3DAE84"),
               ("重挫 ≤ -10%", lambda x: x <= -10, "#1E9E6E")]
    dist = [dict(label=lab, n=sum(1 for r in win100 if f(r["chg"])), pct=round(sum(1 for r in win100 if f(r["chg"])) / len(win100) * 100, 1), color=col)
            for lab, f, col in buckets]
    up_days = sum(1 for r in win100 if r["chg"] > 0)

    return dict(
        date=last["date"], o=last["o"], c=c, h=last["h"], l=last["l"], v=last["v"], amt=last["amt"], turn=last["turn"],
        chg=last["chg"], amp=amp, pos=pos, mcap=mcap, fcap=fcap, vr=vr, chg10=chg10,
        K=K, W10=W10, dates10=dates10, MA=MA, rsi=rsi(), atr_pct=atr_pct, dif=float(dif[-1]), dea=float(dea[-1]),
        hist=float(hist[-1]), vol20=vol20, boll_up=boll_up, boll_dn=boll_dn, hi52=hi52, lo52=lo52, hi52d=hi52d,
        lo52d=lo52d, dd52=dd52, vs_ipo=vs_ipo, rel10=rel10, idx_rows=idx_rows, hst_today=hst_today, hsi_today=hsi_today,
        rel_today=rel_today, rel10_tot=rel10_tot, south_missing=south_missing, cum_avail=cum_avail,
        avg_short=avg_short, avg_sr=avg_sr, latest_south=latest_south, latest_short=latest_short, latest_sr=latest_sr,
        streak_last=streak_last, streak_date=streak_date, streak_sum=streak_sum,
        HS=HS, hlast=hlast, hs_ratio_chg5=hs_ratio_chg5, hs_a_ratio=hs_a_ratio, timeline=timeline,
        res=res, sup=sup, bull=bull, bear=bear, watch=watch, dist=dist, up_days=up_days, n100=len(win100),
        K100=K100, rel100=rel100, rel100_tot=rel100_tot, hi100=hi100, lo100=lo100, mxu100=mxu100, mxd100=mxd100,
        b100=b100, static=STATIC, manual=manual,
    )

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-VF.otf.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
]
FONT_FAMILY = "Noto Sans CJK JP"


def setup_font():
    """注册一个可用的中文字体，返回 font.family 名称。
    沙箱 / GitHub Actions / 本机没有 Noto CJK 时自动找系统里别的中文字体；
    都找不到就退回 matplotlib 默认字体（不抛错，只是中文会显示成方框）。"""
    global FONT_FAMILY
    import warnings
    from matplotlib import font_manager as _fm

    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                _fm.fontManager.addfont(p)
                FONT_FAMILY = _fm.FontProperties(fname=p).get_name()
                return FONT_FAMILY
            except Exception:
                continue

    for name in ("Noto Sans CJK JP", "Noto Sans CJK SC", "WenQuanYi Zen Hei",
                 "PingFang SC", "Microsoft YaHei", "SimHei", "Arial Unicode MS"):
        try:
            _fm.findfont(_fm.FontProperties(family=name), fallback_to_default=False)
            FONT_FAMILY = name
            return FONT_FAMILY
        except Exception:
            continue

    warnings.warn("未找到中文字体，图表中文可能显示为方框（Linux 可 apt-get install fonts-noto-cjk）")
    return FONT_FAMILY


if __name__ == "__main__":
    d = load()
    print("date", d["date"], "close", d["c"], "chg", round(d["chg"], 2), "amt", d["amt"], "turn", d["turn"])
    print("vr", round(d["vr"], 2), "chg10", round(d["chg10"], 2), "rsi", round(d["rsi"], 1), "atr%", round(d["atr_pct"], 1))
    print("MA", {k: (round(v[-1], 2) if v[-1] else None) for k, v in d["MA"].items()})
    print("52w", d["hi52"], d["hi52d"], d["lo52"], d["lo52d"], "dd", round(d["dd52"], 1))
    print("rel today", round(d["rel_today"], 2) if d["rel_today"] is not None else None, "rel10", round(d["rel10_tot"], 2) if d["rel10_tot"] is not None else None)
    print("south latest", d["latest_south"], "missing", d["south_missing"], "avg_sr", d["avg_sr"], "streak", d["streak_last"], d["streak_date"])
    print("hs", d["hlast"]["date"], d["hlast"]["ratio"], d["hlast"]["num"], "chg5", d["hs_ratio_chg5"])
    print("res", [(round(x["v"], 1), x["names"]) for x in d["res"]])
    print("sup", [(round(x["v"], 1), x["names"]) for x in d["sup"]])
    print("dist", [(x["label"], x["pct"]) for x in d["dist"]], "up", d["up_days"])
    print("bull", d["bull"][:3]); print("bear", d["bear"][:3])
