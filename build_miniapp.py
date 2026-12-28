# -*- coding: utf-8 -*-
"""MINIMAX 盯盘小程序（数据驱动版）：数字/图表/信号/时间线全部来自 brief_data，跨日可自动重建。"""
import io, os, base64, json, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm
import numpy as np
import brief_data as B

plt.rcParams["font.family"] = B.setup_font()
plt.rcParams["axes.unicode_minus"] = False
INK = "#1F2328"; MUT = "#6B7280"; GRID = "#E8EAEE"; UP = "#D64541"; DN = "#1E9E6E"; BLUE = "#3B82F6"; GOLD = "#F0A202"

D = B.load(); md = B.md; ST = D["static"]; W = D["W10"]; dates = D["dates10"]; d0, d1 = dates[0], dates[-1]
MISS = "未获取到"
HS = D["HS"]; hs = D["hlast"]; H10 = HS[-10:]; W100 = D["K100"]; K = D["K"]

def f2(v, dec=2):
    return "—" if v is None else f"{v:,.{dec}f}"
def pct(v, dec=2, sign=True):
    if v is None: return MISS
    return (f"{v:+.{dec}f}%" if sign else f"{v:.{dec}f}%")

def to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, facecolor="white", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()

def style(ax, xlab=True):
    ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
    ax.tick_params(colors=MUT, labelsize=5.8)
    if not xlab: ax.tick_params(axis="x", labelbottom=False)

def month_ticks(ds, min_gap=4):
    """交易日等距横轴的月份刻度：每个月第一个交易日的位置与 %m/%d 标签。
    若起始那个月只剩几天（与下一个刻度距离 < min_gap 个交易日），去掉它以免标签重叠。"""
    pos, lab, prev = [], [], None
    for i, d in enumerate(ds):
        m = d.strftime("%Y-%m")
        if m != prev:
            pos.append(i); lab.append(d.strftime("%m/%d")); prev = m
    while len(pos) > 1 and pos[1] - pos[0] < min_gap:
        pos.pop(0); lab.pop(0)
    return pos, lab

# ---------- m1: 10日 K ----------
fig = plt.figure(figsize=(4.1, 3.05))
gs = fig.add_gridspec(2, 1, height_ratios=[2.7, 1], hspace=0.10, left=0.085, right=0.985, top=0.94, bottom=0.11)
ax = fig.add_subplot(gs[0]); xs = list(range(len(W)))   # 交易日序号：等距排列，剔除周末/休市空档
for i, r in enumerate(W):
    up = r["c"] >= r["o"]; col = UP if up else DN
    ax.vlines(i, r["l"], r["h"], color=col, lw=0.9, zorder=2)
    ax.add_patch(Rectangle((i - 0.32, min(r["o"], r["c"])), 0.64,
                           max(abs(r["c"] - r["o"]), 0.4), facecolor=col, edgecolor=col, lw=0.4, zorder=3))
ax.plot(xs, D["MA"][5][-10:], color=GOLD, lw=1.1, label="MA5 %.1f" % (D["MA"][5][-1] or 0), zorder=4)
ax.plot(xs, D["MA"][10][-10:], color=BLUE, lw=1.1, label="MA10 %.1f" % (D["MA"][10][-1] or 0), zorder=4)
lo_w = min(r["l"] for r in W); hi_w = max(r["h"] for r in W); pad = (hi_w - lo_w) * 0.08
ax.set_ylim(lo_w - pad, hi_w + pad * 1.8)
ax.set_xlim(-0.7, len(W) - 0.3)
style(ax, False); ax.set_ylabel("港元", fontsize=6.8, color=MUT)
ax.legend(loc="upper left", fontsize=6.2, frameon=False, ncol=2)
axv = fig.add_subplot(gs[1], sharex=ax)
axv.bar(xs, [r["amt"] for r in W], width=0.62, color=[UP if r["c"] >= r["o"] else DN for r in W], alpha=0.7)
axv.set_ylabel("成交额(亿)", fontsize=6.3, color=MUT); style(axv)
axv.set_ylim(0, max(r["amt"] for r in W) * 1.2)
axv.set_xticks(xs); axv.set_xticklabels([md(r["date"]) for r in W], fontsize=5.2, color=MUT)
m1 = to_b64(fig)

# ---------- m2: 南向 10日 ----------
fig, ax = plt.subplots(figsize=(4.1, 2.0)); fig.subplots_adjust(left=0.105, right=0.90, top=0.90, bottom=0.16)
xsn = np.arange(10)
sb = [r["south"] if r["south"] is not None else 0 for r in W]
ax.bar(xsn, sb, width=0.56, color=[UP if v >= 0 else DN for v in sb], alpha=0.85, zorder=3)
for xi, r in zip(xsn, W):
    if r["south"] is None: ax.text(xi, 0.2, "—", ha="center", fontsize=7, color="#9CA3AF")
    else: ax.text(xi, max(r["south"], 0) + 0.2, "%.2f" % r["south"], ha="center", fontsize=5.8, color=INK)
vmax = max([abs(v) for v in sb] + [1])
ax.set_ylim(min(0, min(sb)) * 1.15 - 0.3, vmax * 1.5)
ax.set_ylabel("当日净买入(亿)", fontsize=6.4, color=MUT)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=5.6, color=MUT)
style(ax)
ax2 = ax.twinx(); cums = [r["cum"] if r["cum"] is not None else np.nan for r in W]
ax2.plot(xsn, cums, color="#111827", lw=1.1, marker="o", ms=2, zorder=5)
cv = [c for c in cums if not np.isnan(c)] or [1]
ax2.set_ylim(0, max(cv) * 1.25)
ax2.set_ylabel("累计(亿)", fontsize=6.4, color="#374151"); ax2.tick_params(colors="#374151", labelsize=5.8)
ax2.spines["top"].set_visible(False)
m2 = to_b64(fig)

# ---------- m3: 沽空 10日 ----------
fig, ax = plt.subplots(figsize=(4.1, 2.0)); fig.subplots_adjust(left=0.105, right=0.90, top=0.90, bottom=0.16)
sa = [r["short"] if r["short"] is not None else 0 for r in W]
ax.bar(xsn, sa, width=0.56, color="#8B5CF6", alpha=0.82, zorder=3)
for xi, r in zip(xsn, W):
    if r["short"] is None: ax.text(xi, 0.2, "—", ha="center", fontsize=7, color="#9CA3AF")
    else: ax.text(xi, r["short"] + 0.2, "%.1f" % r["short"], ha="center", fontsize=5.6, color="#4C3D8F")
ax.set_ylim(0, max(sa + [1]) * 1.35)
ax.set_ylabel("沽空金额(亿)", fontsize=6.4, color=MUT)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=5.6, color=MUT)
style(ax)
ax2 = ax.twinx(); srs = [r["sr"] if r["sr"] is not None else np.nan for r in W]
ax2.plot(xsn, srs, color=GOLD, lw=1.3, marker="o", ms=2.2, zorder=5)
sv = [x for x in srs if not np.isnan(x)] or [1]
ax2.set_ylim(0, max(max(sv) * 1.35, 5)); ax2.set_ylabel("沽空比率(%)", fontsize=6.4, color="#9A6700")
ax2.tick_params(colors="#9A6700", labelsize=5.8); ax2.spines["top"].set_visible(False)
m3 = to_b64(fig)

# ---------- m4: 相对 10日 ----------
fig, ax = plt.subplots(figsize=(4.1, 1.85)); fig.subplots_adjust(left=0.10, right=0.98, top=0.88, bottom=0.17)
rl = D["rel10"]
def arr(key): return [x[key] if x[key] is not None else np.nan for x in rl]
ax.plot(xsn, arr("s"), color=UP, lw=1.5, label="00100")
ax.plot(xsn, arr("k"), color=BLUE, lw=1.0, label="恒生科技")
ax.plot(xsn, arr("h"), color="#9CA3AF", lw=1.0, label="恒生指数")
ax.axhline(0, color="#C9CDD4", lw=0.6)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=5.6, color=MUT)
style(ax); ax.legend(loc="upper left", fontsize=5.9, frameon=False)
m4 = to_b64(fig)

# ---------- m5: 港股通持股 10期 ----------
fig, ax = plt.subplots(figsize=(4.1, 2.0)); fig.subplots_adjust(left=0.105, right=0.90, top=0.90, bottom=0.16)
xsh = np.arange(len(H10)); dv = [x["dv"] for x in H10]
ax.bar(xsh, dv, width=0.56, color=[UP if v >= 0 else DN for v in dv], alpha=0.72, zorder=3)
ax.set_ylim(min(dv + [0]) * 2.2 - 30, max(dv + [1]) * 1.45); ax.axhline(0, color="#C9CDD4", lw=0.6)
ax.set_ylabel("变动(万股)", fontsize=6.4, color=MUT)
ax.set_xticks(xsh); ax.set_xticklabels([md(x["date"]) for x in H10], fontsize=5.4, color=MUT)
style(ax)
ax2 = ax.twinx(); rr = [x["ratio"] for x in H10]
ax2.plot(xsh, rr, color="#111827", lw=1.2, marker="o", ms=2, zorder=5)
ax2.set_ylim(min(rr) - 1.5, max(rr) + 1.6); ax2.set_ylabel("占比(%)", fontsize=6.4, color="#374151")
ax2.tick_params(colors="#374151", labelsize=5.8); ax2.spines["top"].set_visible(False)
ax2.annotate("%.2f%%" % rr[-1], xy=(len(H10) - 1, rr[-1]), xytext=(len(H10) - 3.6, rr[-1] + 0.6), fontsize=6.2,
             color="#111827", fontweight="bold", arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.5))
m5 = to_b64(fig)

# ---------- m6: 股权结构 ----------
struct = []
if hs: struct.append(("港股通", hs["ratio"], "#D64541"))
for h, col in zip(ST["holders"], ["#0F1E33", "#F0A202", "#8B5CF6", "#3B82F6"]):
    struct.append((h["name"], h["pct"], col))
struct.append(("其他公众", round(100 - sum(v for _, v, _ in struct), 2), "#CBD5E1"))
fig, ax = plt.subplots(figsize=(4.1, 1.95)); fig.subplots_adjust(left=0.185, right=0.955, top=0.90, bottom=0.18)
ys3 = np.arange(len(struct))
ax.barh(ys3, [v for _, v, _ in struct], height=0.60, color=[c for _, _, c in struct], alpha=0.92, zorder=3)
for y, (_, v, _) in zip(ys3, struct): ax.text(v + 0.8, y, "%.2f%%" % v, va="center", fontsize=6.4, color=INK, fontweight="bold")
ax.set_yticks(ys3); ax.set_yticklabels([n for n, _, _ in struct], fontsize=6.4, color=INK)
ax.invert_yaxis(); ax.set_xlim(0, max(v for _, v, _ in struct) * 1.25)
ax.set_xlabel("占总股本(%)", fontsize=6.4, color=MUT)
ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=5.6)
m6 = to_b64(fig)

# ---------- m7: 100日 K ----------
i0 = len(K) - 100
fig = plt.figure(figsize=(4.1, 2.75))
gs = fig.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.08, left=0.085, right=0.985, top=0.94, bottom=0.13)
ax = fig.add_subplot(gs[0]); xd = list(range(len(W100)))   # 交易日序号：等距排列
for i, r in enumerate(W100):
    up = r["c"] >= r["o"]; col = UP if up else DN
    ax.vlines(i, r["l"], r["h"], color=col, lw=0.45, zorder=2)
    ax.add_patch(Rectangle((i - 0.38, min(r["o"], r["c"])), 0.76,
                           max(abs(r["c"] - r["o"]), 0.3), facecolor=col, edgecolor=col, lw=0.25, zorder=3))
ax.plot(xd, D["MA"][5][-100:], color=GOLD, lw=0.65, label="MA5", zorder=4)
ax.plot(xd, D["MA"][20][-100:], color=BLUE, lw=0.65, label="MA20", zorder=4)
ax.plot(xd, D["MA"][60][-100:], color="#8B5CF6", lw=0.65, label="MA60", zorder=4)
lo1 = D["lo100"]["l"]; hi1 = D["hi100"]["h"]
ax.set_ylim(lo1 * 0.90, hi1 * 1.12)
ax.set_xlim(-1.2, len(W100) - 0.2)
style(ax, False); ax.set_ylabel("港元", fontsize=6.2, color=MUT)
ax.legend(loc="upper right", fontsize=5.4, frameon=False, ncol=3)
hi_pos = next(i for i, r in enumerate(W100) if r["date"] == D["hi100"]["date"]); lo_pos = next(i for i, r in enumerate(W100) if r["date"] == D["lo100"]["date"])
ax.scatter([hi_pos], [hi1], s=8, color=UP, zorder=6); ax.scatter([lo_pos], [lo1], s=8, color=DN, zorder=6)
axv = fig.add_subplot(gs[1], sharex=ax)
axv.bar(xd, [r["amt"] for r in W100], width=1.0, color=[UP if r["c"] >= r["o"] else DN for r in W100], alpha=0.7)
axv.set_ylabel("成交额(亿)", fontsize=5.8, color=MUT); style(axv)
tp, tl = month_ticks([r["d"] for r in W100]); axv.set_xticks(tp); axv.set_xticklabels(tl, fontsize=5.4, color=MUT)
m7 = to_b64(fig)

# ---------- m8: 相对 100日 ----------
fig, ax = plt.subplots(figsize=(4.1, 2.05)); fig.subplots_adjust(left=0.105, right=0.98, top=0.94, bottom=0.19)
r100 = D["rel100"]
ax.plot(xd, [x["s"] for x in r100], color=UP, lw=1.25, label="00100", zorder=4)
ax.plot(xd, [x["h"] if x["h"] is not None else np.nan for x in r100], color="#9CA3AF", lw=0.9, label="恒指", zorder=3)
ax.plot(xd, [x["k"] if x["k"] is not None else np.nan for x in r100], color=BLUE, lw=0.9, label="恒科", zorder=3)
ax.axhline(0, color="#C9CDD4", lw=0.6)
style(ax); tp, tl = month_ticks([r["d"] for r in W100]); ax.set_xticks(tp); ax.set_xticklabels(tl, fontsize=5.4, color=MUT)
ax.legend(loc="upper right", fontsize=5.6, frameon=False, ncol=3)
m8 = to_b64(fig)

# ---------- m9: 港股通全序列 ----------
fig, ax = plt.subplots(figsize=(4.1, 2.05)); fig.subplots_adjust(left=0.10, right=0.90, top=0.94, bottom=0.185)
hdt = [dt.datetime.strptime(x["date"], "%Y-%m-%d") for x in HS]; hx = list(range(len(HS))); hy = [x["ratio"] for x in HS]   # 交易日序号等距
ax.fill_between(hx, hy, min(hy) * 0.94, color="#D64541", alpha=0.10)
ax.plot(hx, hy, color="#111827", lw=1.25, zorder=4)
ax.set_ylim(min(hy) * 0.94, max(hy) * 1.08); ax.set_ylabel("占比(%)", fontsize=6.2, color=MUT)
style(ax); tp, tl = month_ticks(hdt); ax.set_xticks(tp); ax.set_xticklabels(tl, fontsize=5.4, color=MUT)
ax.text(hx[-1], hy[-1] * 1.02, "%.2f%%" % hy[-1], fontsize=5.8, color="#111827", ha="right", fontweight="bold")
ax.text(hx[0], hy[0] * 0.97, "%.2f%%" % hy[0], fontsize=5.4, color="#6B7280", ha="left", va="top")
m9 = to_b64(fig)

# ---------- JS 数据 ----------
D10 = json.dumps([dict(d=md(r["date"]), c=round(r["c"], 2), chg=round(r["chg"], 2), h=round(r["h"], 2), l=round(r["l"], 2),
                        amt=round(r["amt"], 2), turn=round(r["turn"], 2), south=r["south"], cum=r["cum"], short=r["short"],
                        sr=r["sr"], streak=r["streak"], hsi=None if D["idx_rows"][i]["h"] is None else round(D["idx_rows"][i]["h"], 2),
                        hst=None if D["idx_rows"][i]["k"] is None else round(D["idx_rows"][i]["k"], 2))
                   for i, r in enumerate(W)], ensure_ascii=False)
K100J = json.dumps([dict(d=md(r["date"]), c=round(r["c"], 2), chg=round(r["chg"], 2), h=round(r["h"], 1), l=round(r["l"], 1),
                          amt=round(r["amt"], 2), turn=round(r["turn"], 2)) for r in W100], ensure_ascii=False)
R100J = json.dumps([dict(d=md(x["d"]), a=round(x["s"], 2), h=None if x["h"] is None else round(x["h"], 2),
                          k=None if x["k"] is None else round(x["k"], 2)) for x in r100], ensure_ascii=False)
H100J = json.dumps([dict(d=md(x["date"]), n=round(x["num"], 2), r=x["ratio"], dv=x["dv"], c=x["close"]) for x in HS], ensure_ascii=False)
HDATA = json.dumps([dict(d=md(x["date"]), n=round(x["num"], 2), r=x["ratio"], dv=x["dv"], cap=round(x["cap"], 2), chg=round(x["chg"], 2)) for x in H10], ensure_ascii=False)

# ---------- 预计算文本 ----------
vol_wan = D["v"] / 1e4; v10 = D["v"] / D["vr"] / 1e4 if D["vr"] else None
low_pct = (D["l"] / K[-2]["c"] - 1) * 100
ma_gap5 = (D["c"] / D["MA"][5][-1] - 1) * 100; ma_gap10 = (D["c"] / D["MA"][10][-1] - 1) * 100
south_vals = [r["south"] for r in W if r["south"] is not None]
s_other = ("连续 %d 日净买入 · 累计 %.2f 亿" % (D["streak_last"], D["streak_sum"])) if D["streak_last"] else "（无连续净买入记录）"
south_kpi = ("%+.2f 亿" % D["latest_south"]) if D["latest_south"] is not None else MISS
south_note = (s_other + "（截至 %s）" % md(D["streak_date"])) if D["latest_south"] is not None else ("%s 未采集（人工字段）；最近有数据日 %s：%s" % (md(d1), md(D["streak_date"]) if D["streak_date"] else "-", s_other))
short_kpi = ("%.2f 亿" % D["latest_short"]) if D["latest_short"] is not None else MISS
short_note = ("比率 %.2f%%（前值 %.2f%%）" % (D["latest_sr"], [r["sr"] for r in W if r["sr"] is not None][-2] if len([r for r in W if r["sr"] is not None]) > 1 else 0)) if D["latest_short"] is not None else ("%s 未采集；10日均值 %.2f 亿 / 比率 %.2f%%" % (md(d1), D["avg_short"] or 0, D["avg_sr"] or 0))
sr_vals = [r["sr"] for r in W if r["sr"] is not None]
short_max = max(sr_vals) if sr_vals else None; short_min = min(sr_vals) if sr_vals else None
short_maxd = [md(r["date"]) for r in W if r["sr"] == short_max][0] if short_max else "-"
short_mind = [md(r["date"]) for r in W if r["sr"] == short_min][0] if short_min else "-"
bull_li = "".join("<li>" + x + "</li>" for x in D["bull"][:5])
bear_li = "".join("<li>" + x + "</li>" for x in D["bear"][:5])
watch_li = "".join("<li>" + x + "</li>" for x in D["watch"][:5])
ev_html = "".join('<div class="ev' + (' today' if e["d"] == d1 else '') + '"><b>' + md(e["d"]) + '</b><span>' + e["text"] + '</span></div>' for e in D["timeline"])
res_chips = "".join('<span class="chip p">%.1f %s</span>' % (x["v"], "/".join(x["names"])) for x in D["res"]) or '<span class="chip p">已创新高</span>'
sup_chips = "".join('<span class="chip s">%.1f %s</span>' % (x["v"], "/".join(x["names"])) for x in D["sup"]) or '<span class="chip s">无近期支撑</span>'
dist_html = "".join('<div class="prow"><span>' + x["label"] + '</span><div class="pbar"><i style="width:' + str(min(100, x["pct"] * 2.2)) + '%;background:' + x["color"] + '"></i></div><b>' + ("%.1f%%" % x["pct"]) + '</b></div>' for x in D["dist"])
holders_rows = "".join('<div class="row"><span class="k">' + h["name"] + " · " + h["tag"].split("（")[0] + '</span><b>' + ("%.2f%%" % h["pct"]) + '</b></div>' for h in ST["holders"])
H100_first = HS[0]; H100_last = hs
hs_ret = (H100_last["num"] / H100_first["num"] - 1) * 100
miss_days = sum(1 for x in W100 if x["date"] < HS[0]["date"])
mxs = max(HS, key=lambda x: x["dv"]); mns = min(HS, key=lambda x: x["dv"])
rel_min = min(D["rel100"], key=lambda x: x["s"])
rel_min_d = [x["d"] for x in D["rel100"] if x["s"] == rel_min["s"]][0]
avg_amt100 = sum(x["amt"] for x in W100) / len(W100); avg_turn100 = sum(x["turn"] for x in W100) / len(W100)
dd_from_hi = (D["c"] / D["hi100"]["h"] - 1) * 100; rebound = (D["c"] / D["lo100"]["l"] - 1) * 100
rel100_rel = D["rel100_tot"]["s"] - D["rel100_tot"]["k"]
range_amp = D["hi100"]["h"] / D["lo100"]["l"]
b100d = md(D["b100"]["date"])
oi = ST["oi"]; oi_txt = "空头浮%s约 %.0f%%" % ("亏" if D["c"] >= oi["avg_cost"] else "盈", abs(D["c"] / oi["avg_cost"] - 1) * 100)

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{background:#E9EDF3;font-family:"Noto Sans CJK SC","Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;color:#1F2328;display:flex;justify-content:center;min-height:100vh}
.app{width:100%;max-width:430px;min-height:100vh;background:#F3F5F9;position:relative;padding-bottom:86px;box-shadow:0 0 40px rgba(15,30,51,.12)}
.top{background:linear-gradient(135deg,#0F1E33 0%,#1A3150 60%,#23426B 100%);color:#fff;padding:18px 16px 20px;border-radius:0 0 22px 22px;position:relative;overflow:hidden}
.top:after{content:"";position:absolute;right:-50px;top:-60px;width:190px;height:190px;border-radius:50%;background:radial-gradient(circle,rgba(100,160,255,.28),transparent 70%)}
.topbar{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:#B7C7DB}
.brand{font-size:17px;font-weight:800;letter-spacing:.4px;display:flex;align-items:center;gap:8px;color:#fff}
.brand i{display:inline-block;width:8px;height:8px;border-radius:50%;background:#FF6B66;box-shadow:0 0 10px #FF6B66}
.pill{font-size:10.5px;padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.18);color:#DCE7F5}
.priceRow{display:flex;align-items:flex-end;justify-content:space-between;margin-top:14px;position:relative;z-index:2}
.price{font-size:44px;font-weight:800;letter-spacing:.5px;line-height:1}
.chg{font-size:15px;font-weight:700;margin-left:4px}
.up{color:#D64541}.down{color:#0E8F64}
.top .up{color:#FF8A86}.top .down{color:#4FD1A5}
.rangeWrap{margin-top:16px;position:relative;z-index:2}
.rangeLabels{display:flex;justify-content:space-between;font-size:10.5px;color:#A9BCD2}
.rangeBar{height:6px;border-radius:6px;background:rgba(255,255,255,.16);margin:6px 0 4px;position:relative}
.rangeFill{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:linear-gradient(90deg,#58C79E,#F0A202,#FF7A75)}
.rangeDot{position:absolute;top:50%;width:12px;height:12px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 0 0 3px rgba(255,255,255,.25)}
.subMeta{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px;position:relative;z-index:2}
.subMeta span{font-size:10.5px;color:#C7D6E8;background:rgba(255,255,255,.08);border-radius:7px;padding:4px 8px}
.page{padding:14px 14px 0;display:none}
.page.active{display:block;animation:fade .18s ease}
@keyframes fade{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.secTitle{display:flex;align-items:baseline;justify-content:space-between;margin:14px 2px 8px}
.secTitle h2{font-size:15px;font-weight:800;letter-spacing:.2px}
.secTitle span{font-size:10.5px;color:#7A8494}
.card{background:#fff;border:1px solid #E5E9F0;border-radius:16px;padding:13px 13px 12px;box-shadow:0 2px 8px rgba(15,30,51,.04);margin-bottom:12px}
.card img{width:100%;display:block;border-radius:8px}
.kpi2{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
.kpi{background:#fff;border:1px solid #E5E9F0;border-radius:14px;padding:11px 12px;box-shadow:0 2px 8px rgba(15,30,51,.04)}
.kpi .lab{font-size:11px;color:#6B7280}
.kpi .num{font-size:20px;font-weight:800;margin-top:4px;font-variant-numeric:tabular-nums}
.kpi .note{font-size:10.5px;color:#7A8494;margin-top:4px;line-height:1.4}
.rows{display:flex;flex-direction:column}
.row{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 2px;border-bottom:1px dashed #E8EBF0;font-size:12.5px}
.row:last-child{border-bottom:none}
.row b{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
.row .k{color:#5B6472}
table{width:100%;border-collapse:collapse;font-size:11.3px;font-variant-numeric:tabular-nums}
th{background:#F5F7FA;color:#5B6472;font-weight:600;font-size:10.5px;padding:7px 4px;text-align:right;white-space:nowrap;border-bottom:1px solid #E5E9F0}
th:first-child,td:first-child{text-align:left;padding-left:8px}
td{padding:7px 4px;text-align:right;border-bottom:1px solid #F0F2F6;white-space:nowrap}
tr.hot td{background:#FFF6F5;font-weight:700}
tr.hot td:first-child{border-left:3px solid #D64541}
.muted{font-size:10.5px;color:#7A8494;line-height:1.55;margin-top:8px}
.badge{display:inline-block;font-size:10px;padding:2px 7px;border-radius:999px;background:#FEF3C7;color:#92400E;font-weight:700}
.badge.red{background:#FDE8E8;color:#B91C1C}.badge.green{background:#E6F6EF;color:#047857}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-size:11px;padding:5px 9px;border-radius:8px;background:#F5F7FA;border:1px solid #E5E9F0;color:#374151;font-variant-numeric:tabular-nums}
.chip.p{background:#FFF3F2;border-color:#F6D5D4;color:#B91C1C}
.chip.s{background:#EEF9F4;border-color:#CDE9DC;color:#047857}
.sig{border-radius:14px;padding:12px 13px;font-size:12.3px;line-height:1.7;margin-bottom:10px}
.sig h4{font-size:13px;margin-bottom:5px}
.sig.bull{background:#FFF6F5;border:1px solid #F6D9D8}
.sig.bear{background:#F0FAF6;border:1px solid #CDE9DC}
.sig ul{padding-left:16px}
.sig li{margin-bottom:2px}
.tl{font-size:12.2px;line-height:1.6}
.ev{display:grid;grid-template-columns:40px 1fr;gap:6px;padding:6px 0;border-bottom:1px dashed #E8EBF0}
.ev:last-child{border-bottom:none}
.ev b{color:#334155;font-variant-numeric:tabular-nums}
.ev.today b{color:#B91C1C}
.prob{display:flex;flex-direction:column;gap:8px}
.prow{display:grid;grid-template-columns:104px 1fr 42px;align-items:center;gap:8px;font-size:11.5px}
.pbar{height:10px;border-radius:6px;background:#EEF1F5;overflow:hidden}
.pbar i{display:block;height:100%;border-radius:6px}
.prow b{text-align:right;font-variant-numeric:tabular-nums}
.nav{position:fixed;bottom:0;left:50%;transform:translateX(-50%);width:100%;max-width:430px;background:rgba(255,255,255,.94);backdrop-filter:blur(12px);border-top:1px solid #E3E8EF;display:flex;padding:8px 6px calc(8px + env(safe-area-inset-bottom));z-index:50}
.nav button{flex:1;background:none;border:none;font-family:inherit;font-size:10.5px;color:#8A93A2;display:flex;flex-direction:column;align-items:center;gap:3px;padding:4px 0;cursor:pointer}
.nav button .ic{width:22px;height:22px;display:flex;align-items:center;justify-content:center;border-radius:8px;font-size:13px;line-height:1}
.nav button.on{color:#0F1E33;font-weight:800}
.nav button.on .ic{background:#0F1E33;color:#fff}
.foot{font-size:10px;color:#8A93A2;padding:8px 6px 14px;line-height:1.6;text-align:center}
.more{display:flex;justify-content:space-between;align-items:center;margin-top:9px;padding-top:8px;border-top:1px dashed #E8EBF0;font-size:11px;color:#2563EB;font-weight:700}
.more .r{color:#9CA3AF;font-weight:500;font-size:10px}
.na{color:#9CA3AF}
body.lock{overflow:hidden}
.detail{position:fixed;top:0;left:50%;width:100%;max-width:430px;height:100vh;background:#F3F5F9;z-index:80;transform:translateX(-50%) translateX(135%);transition:transform .24s ease;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;box-shadow:-8px 0 30px rgba(15,30,51,.18)}
.detail.on{transform:translateX(-50%)}
.dhead{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.96);backdrop-filter:blur(10px);border-bottom:1px solid #E3E8EF;display:flex;align-items:center;gap:9px;padding:12px 14px;font-size:13.5px}
.dhead b{font-weight:800;letter-spacing:.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dhead .dsub{margin-left:auto;font-size:10.5px;color:#7A8494;white-space:nowrap}
.back{border:none;background:#EEF1F6;color:#0F1E33;width:28px;height:28px;min-width:28px;border-radius:9px;font-size:18px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center;padding-bottom:3px}
.dbody{padding:12px 14px 34px}
.notice{background:#FFF8E8;border:1px solid #F3D9A6;color:#8A4B08;border-radius:14px;padding:11px 12px;font-size:11.8px;line-height:1.62;margin-bottom:12px}
.notice b{color:#7C2D12}
.tw{max-height:330px;overflow-y:auto;overflow-x:hidden;border-radius:8px}
.tw th{position:sticky;top:0;z-index:2}
.tw::-webkit-scrollbar{width:4px}
.tw::-webkit-scrollbar-thumb{background:#CBD2DC;border-radius:4px}
"""

hero_pos = D["pos"]
hero_cls = "up" if D["chg"] >= 0 else "down"
body = f'''
<div class="app">
  <div class="top">
    <div class="topbar"><div class="brand"><i></i>MINIMAX 盯盘</div><span class="pill">00100.HK · {md(d1)} 收盘</span></div>
    <div class="priceRow">
      <div><span class="price">{D["c"]:.2f}</span></div>
      <div style="text-align:right"><div class="chg {hero_cls}">{D["chg"] * K[-2]["c"] / 100:+.2f}&nbsp;&nbsp;{D["chg"]:+.2f}%</div><div style="font-size:10.5px;color:#A9BCD2;margin-top:4px">总市值 {D["mcap"]:.2f} 亿港元</div></div>
    </div>
    <div class="rangeWrap">
      <div class="rangeLabels"><span>最低 {D["l"]:.2f}</span><span>收盘位于区间 {hero_pos:.0f}%</span><span>最高 {D["h"]:.2f}</span></div>
      <div class="rangeBar"><div class="rangeFill" style="width:{hero_pos:.1f}%"></div><div class="rangeDot" style="left:{hero_pos:.1f}%"></div></div>
    </div>
    <div class="subMeta"><span>开 {D["o"]:.2f}</span><span>高 {D["h"]:.2f}</span><span>低 {D["l"]:.2f}</span><span>振幅 {D["amp"]:.2f}%</span><span>成交额 {D["amt"]:.2f} 亿</span></div>
  </div>

  <div class="page active" id="p-home">
    <div class="kpi2">
      <div class="kpi"><div class="lab">成交额 / 量比</div><div class="num">{D["amt"]:.2f} 亿</div><div class="note">{vol_wan:,.0f} 万股 · 量比 {D["vr"]:.2f}×（10日均量 {v10:,.0f} 万股）</div></div>
      <div class="kpi"><div class="lab">换手率 / 流通市值</div><div class="num">{D["turn"]:.2f}%</div><div class="note">流通市值 {D["fcap"]:.2f} 亿</div></div>
      <div class="kpi"><div class="lab">近10日累计</div><div class="num {hero_cls}">{D["chg10"]:+.1f}%</div><div class="note">{K[-11]["c"]:.1f} → {D["c"]:.2f} · 距上市以来高 {D["dd52"]:.1f}%</div></div>
      <div class="kpi"><div class="lab">RSI14 / ATR14</div><div class="num">{D["rsi"]:.1f} / {D["atr_pct"]:.1f}%</div><div class="note">收在 MA5 {D["MA"][5][-1]:.1f} 的 {ma_gap5:+.1f}%</div></div>
    </div>
    <div class="secTitle"><h2>盘中速览</h2><span>今日 vs 前日</span></div>
    <div class="kpi2">
      <div class="kpi"><div class="lab">南向资金 净买入</div><div class="num {("up" if D["latest_south"] is not None and D["latest_south"] >= 0 else "")}">{south_kpi}</div><div class="note">{south_note}</div></div>
      <div class="kpi"><div class="lab">沽空金额 / 比率</div><div class="num" style="color:#B45309">{short_kpi}</div><div class="note">{short_note}</div></div>
    </div>
    <div class="card" onclick="openD('kline')" style="cursor:pointer">
      <div class="secTitle" style="margin-top:0"><h2>近10日走势</h2><span>{md(d0)} – {md(d1)}</span></div>
      <img src="data:image/png;base64,{m1}">
      <div class="more"><span>查看近 100 个交易日 ›</span><span class="r">点图表展开</span></div>
    </div>
    <div class="card">
      <div class="secTitle" style="margin-top:0"><h2>多空信号</h2><span>底部「信号」看全文</span></div>
      <div class="rows">
        <div class="row"><span class="k">南向资金</span><span><span class="badge red">{("%d连买 %.2f亿" % (D["streak_last"], D["streak_sum"])) if D["streak_last"] else "无连续净买"}</span></span></div>
        <div class="row"><span class="k">沽空比率</span><span><span class="badge">{("%.2f%% · 10日均值 %.2f%%" % (D["latest_sr"], D["avg_sr"])) if D["latest_sr"] is not None else "今日数据未获取到"}</span></span></div>
        <div class="row"><span class="k">均线位置</span><span><span class="badge {("green" if ma_gap5 >= 0 else "")}">MA5 {D["MA"][5][-1]:.1f}（{ma_gap5:+.1f}%）</span></span></div>
        <div class="row"><span class="k">港股通持股</span><span><span class="badge red">{hs["ratio"]:.2f}% · {md(hs["date"])}</span></span></div>
      </div>
      <div class="muted">偏多：{D["bull"][0]}。<br>偏空：{D["bear"][0]}。</div>
    </div>
    <div class="foot">数据截至 {D["date"]} 收盘 · 仅为公开信息整理，不构成投资建议</div>
  </div>

  <div class="page" id="p-quote">
    <div class="secTitle" style="margin-top:2px"><h2>K线 · 成交额 · 均线</h2><span>前复权</span></div>
    <div class="card" onclick="openD('kline')" style="cursor:pointer"><img src="data:image/png;base64,{m1}">
      <div class="more"><span>查看近 100 个交易日 ›</span><span class="r">点图表展开</span></div></div>
    <div class="secTitle"><h2>相对表现</h2><span>{md(d0)} 前收 = 0</span></div>
    <div class="card" onclick="openD('rel')" style="cursor:pointer"><img src="data:image/png;base64,{m4}">
      <div class="more"><span>查看近 100 个交易日 ›</span><span class="r">点图表展开</span></div></div>
    <div class="secTitle"><h2>近10日行情明细</h2><span>红涨绿跌</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <table id="tQuote"><thead><tr><th>日期</th><th>收盘</th><th>涨跌</th><th>最高</th><th>最低</th><th>成交额(亿)</th><th>换手</th></tr></thead><tbody></tbody></table>
    </div>
    <div class="secTitle"><h2>个股 vs 指数</h2><span>逐日涨跌幅</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <table id="tIdx"><thead><tr><th>日期</th><th>MINIMAX</th><th>恒指</th><th>恒科</th><th>相对恒科</th></tr></thead><tbody></tbody></table>
      <div class="muted" style="padding:0 6px">近10日累计：MINIMAX {pct(D["chg10"],1)} ｜ 恒指 {pct(D["rel10"][-1]["h"] if D["rel10"][-1]["h"] is not None else None,1)} ｜ 恒生科技 {pct(D["rel10"][-1]["k"] if D["rel10"][-1]["k"] is not None else None,1)}</div>
    </div>
    <div class="foot">数据来源：腾讯财经日线（前复权，{D["date"]} 收盘）· 不构成投资建议</div>
  </div>

  <div class="page" id="p-flow">
    <div class="kpi2" style="margin-top:2px">
      <div class="kpi"><div class="lab">今日南向净买入</div><div class="num {("up" if D["latest_south"] is not None and D["latest_south"] >= 0 else ("down" if D["latest_south"] is not None else ""))}">{south_kpi}</div><div class="note">{south_note}</div></div>
      <div class="kpi"><div class="lab">连续净买入</div><div class="num">{("%d 日" % D["streak_last"]) if D["streak_last"] else "—"}</div><div class="note">累计 {f2(D["streak_sum"])} 亿（截至 {md(D["streak_date"]) if D["streak_date"] else "-"}）</div></div>
    </div>
    <div class="secTitle"><h2>南向资金趋势</h2><span>当日柱 / 累计线</span></div>
    <div class="card" onclick="openD('south')" style="cursor:pointer"><img src="data:image/png;base64,{m2}">
      <div class="more"><span>查看近 100 个交易日 ›</span><span class="r">当前仅有 10 日</span></div></div>
    <div class="card">
      <div class="rows">
        <div class="row"><span class="k">区间累计净买入</span><b class="up">{f2(D["cum_avail"])} 亿</b></div>
        <div class="row"><span class="k">已采集天数 / 缺失</span><b>{len(south_vals)} 日 / {len(D["south_missing"])} 日</b></div>
        <div class="row"><span class="k">单日最大净买入</span><b>{("%.2f 亿（%s）" % (max(south_vals), [md(r["date"]) for r in W if r["south"] == max(south_vals)][0])) if south_vals else MISS}</b></div>
        <div class="row"><span class="k">单日最小净买入</span><b>{("%.2f 亿（%s）" % (min(south_vals), [md(r["date"]) for r in W if r["south"] == min(south_vals)][0])) if south_vals else MISS}</b></div>
        <div class="row"><span class="k">未平仓空仓占流通股（{md(oi["date"])}）</span><b>{oi["pct"]:.2f}%（{oi["shares_wan"]:,.2f} 万股）</b></div>
        <div class="row"><span class="k">空仓平均成本 / {oi_txt}</span><b>{oi["avg_cost"]:.2f} / {D["c"]:.0f}</b></div>
      </div>
    </div>
    <div class="secTitle"><h2>逐日净买入明细</h2><span>证券时报·数据宝口径（人工）</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <table id="tSouth"><thead><tr><th>日期</th><th>净买入(亿)</th><th>累计(亿)</th><th>连续天数</th><th>当日涨跌</th></tr></thead><tbody></tbody></table>
      <div class="muted" style="padding:0 6px">注：标注"未获取到"的日期为人工字段未补录，不做估算；未平仓空仓为 {md(oi["date"])} 口径（人工维护）。</div>
    </div>
    <div class="foot">来源：证券时报·数据宝 / 格隆汇 · 不构成投资建议</div>
  </div>

  <div class="page" id="p-hold">
    <div class="kpi2" style="margin-top:2px">
      <div class="kpi"><div class="lab">港股通持股占比</div><div class="num up">{hs["ratio"]:.2f}%</div><div class="note">{hs["num"]:,.2f} 万股 · {md(hs["date"])}（T-2 披露）</div></div>
      <div class="kpi"><div class="lab">较 5 个交易日前</div><div class="num up">{D["hs_ratio_chg5"]:+.2f}pct</div><div class="note">占 A 类股份 {D["hs_a_ratio"]:.2f}%</div></div>
    </div>
    <div class="secTitle"><h2>港股通持股趋势</h2><span>{md(H10[0]["date"])} – {md(H10[-1]["date"])}</span></div>
    <div class="card" onclick="openD('hsgt')" style="cursor:pointer"><img src="data:image/png;base64,{m5}">
      <div class="muted">柱为逐日持股变动（万股），线为占总股本比例。可回溯 {len(HS)} 个交易日（{md(HS[0]["date"])} 起），接口更早数据未获取到。</div>
      <div class="more"><span>查看可回溯区间 ›</span><span class="r">{len(HS)} 个交易日</span></div>
    </div>
    <div class="card">
      <div class="rows">
        <div class="row"><span class="k">最新持股（{md(hs["date"])}）</span><b>{hs["num"]:,.2f} 万股</b></div>
        <div class="row"><span class="k">持股市值（按 {hs["close"]:.2f} 收盘）</span><b>{hs["cap"]:.2f} 亿港元</b></div>
        <div class="row"><span class="k">占已发行股本 / A 类</span><b>{hs["ratio"]:.2f}% / {D["hs_a_ratio"]:.2f}%</b></div>
        <div class="row"><span class="k">最近一期单日变动</span><b>{hs["dv"]:+,.2f} 万股</b></div>
        <div class="row"><span class="k">披露口径</span><b>东方财富 · 沪+深合计 · T-2</b></div>
      </div>
    </div>
    <div class="secTitle"><h2>股权结构</h2><span>占总股本</span></div>
    <div class="card"><img src="data:image/png;base64,{m6}">
      <div class="muted">总股本 3.5248 亿股：A 类 2.7138 亿 + B 类 8,110.25 万股（同股不同权 -W）。B 类全部由闫俊杰（7,410.25 万股）与员烨祎（700 万股）持有；“其他公众”为余额推算。</div>
    </div>
    <div class="card">
      <div class="rows">{holders_rows}</div>
      <div class="muted">主要股东来自 AAStocks 公司资料（更新 2026/12/10，人工维护），与招股文件交叉核对。港股通为动态数据（{md(hs["date"])}，T-2），与主要股东统计日期不同，不构成同一笔股份的重复计算。</div>
    </div>
    <div class="secTitle"><h2>港股通逐日持股</h2><span>T-2 披露</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <table id="tHgt"><thead><tr><th>日期</th><th>持股(万股)</th><th>占比</th><th>变动(万股)</th><th>市值(亿)</th><th>涨跌</th></tr></thead><tbody></tbody></table>
      <div class="muted" style="padding:0 6px">注：占比按已发行股本 3.5248 亿股计；最新披露日 {md(hs["date"])}（T-2）。</div>
    </div>
    <div class="foot">来源：东方财富数据中心 · AAStocks 公司资料 · 招股文件 · 不构成投资建议</div>
  </div>

  <div class="page" id="p-short">
    <div class="kpi2" style="margin-top:2px">
      <div class="kpi"><div class="lab">今日沽空金额</div><div class="num" style="color:#B45309">{short_kpi}</div><div class="note">{("%s 较 10 日均值 %.2f 亿" % ("%.2f×" % (D["latest_short"] / D["avg_short"]) if D["avg_short"] else "—", D["avg_short"] or 0)) if D["latest_short"] is not None else "今日数据未获取到"}</div></div>
      <div class="kpi"><div class="lab">今日沽空比率</div><div class="num" style="color:#B45309">{("%.2f%%" % D["latest_sr"]) if D["latest_sr"] is not None else MISS}</div><div class="note">10日均值 {f2(D["avg_sr"])}%</div></div>
    </div>
    <div class="secTitle"><h2>沽空趋势</h2><span>金额柱 / 比率线</span></div>
    <div class="card" onclick="openD('short')" style="cursor:pointer"><img src="data:image/png;base64,{m3}">
      <div class="more"><span>查看近 100 个交易日 ›</span><span class="r">当前仅有 10 日</span></div></div>
    <div class="card">
      <div class="rows">
        <div class="row"><span class="k">今日沽空金额 / 比率</span><b>{("%.2f 亿 / %.2f%%" % (D["latest_short"], D["latest_sr"])) if D["latest_short"] is not None else MISS}</b></div>
        <div class="row"><span class="k">10日沽空金额均值</span><b>{f2(D["avg_short"])} 亿</b></div>
        <div class="row"><span class="k">10日沽空比率均值</span><b>{f2(D["avg_sr"])}%</b></div>
        <div class="row"><span class="k">10日最高比率</span><b>{("%.2f%%（%s）" % (short_max, short_maxd)) if short_max is not None else MISS}</b></div>
        <div class="row"><span class="k">10日最低比率</span><b>{("%.2f%%（%s）" % (short_min, short_mind)) if short_min is not None else MISS}</b></div>
        <div class="row"><span class="k">未平仓空仓占流通股（{md(oi["date"])}）</span><b>{oi["pct"]:.2f}%</b></div>
      </div>
    </div>
    <div class="secTitle"><h2>逐日沽空明细</h2><span>全日数据 · 截至 16:25</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <table id="tShort"><thead><tr><th>日期</th><th>沽空金额(亿)</th><th>沽空比率</th><th>成交额(亿)</th><th>收盘涨跌</th></tr></thead><tbody></tbody></table>
      <div class="muted" style="padding:0 6px">来源：AAStocks 全日沽空（截至当日 16:25，人工字段），标注"未获取到"的日期不做估算。</div>
    </div>
    <div class="foot">来源：AAStocks / DB Power · 不构成投资建议</div>
  </div>

  <div class="page" id="p-signal">
    <div class="secTitle" style="margin-top:2px"><h2>技术指标</h2><span>{md(d1)} 收盘</span></div>
    <div class="card">
      <div class="rows">
        <div class="row"><span class="k">MA5 / MA10</span><b>{f2(D["MA"][5][-1])} / {f2(D["MA"][10][-1])}</b></div>
        <div class="row"><span class="k">MA20 / MA50 / MA60</span><b>{f2(D["MA"][20][-1])} / {f2(D["MA"][50][-1])} / {f2(D["MA"][60][-1])}</b></div>
        <div class="row"><span class="k">RSI14 / ATR14</span><b>{D["rsi"]:.1f} / {D["atr_pct"]:.1f}%</b></div>
        <div class="row"><span class="k">MACD DIF / DEA / 柱</span><b>{D["dif"]:.2f} / {D["dea"]:.2f} / {D["hist"]:.2f}</b></div>
        <div class="row"><span class="k">20日年化波动率</span><b>{D["vol20"]:.0f}%</b></div>
        <div class="row"><span class="k">上市以来区间（{len(D["K"][-250:])} 个交易日）</span><b>{D["lo52"]:.2f} – {D["hi52"]:,.2f}</b></div>
        <div class="row"><span class="k">距上市以来高 / 较 IPO 165</span><b><span class="down">{D["dd52"]:.1f}%</span> / <span class="up">{D["vs_ipo"]:+.1f}%</span></b></div>
        <div class="row"><span class="k">布林上轨 / 下轨（20日）</span><b>{D["boll_up"]:.1f} / {D["boll_dn"]:.1f}</b></div>
      </div>
    </div>
    <div class="secTitle"><h2>关键位</h2><span>收盘 {D["c"]:.2f}</span></div>
    <div class="card">
      <div style="font-size:11px;color:#B91C1C;font-weight:700;margin-bottom:6px">上方压力</div>
      <div class="chips">{res_chips}</div>
      <div style="font-size:11px;color:#047857;font-weight:700;margin:12px 0 6px">下方支撑</div>
      <div class="chips">{sup_chips}</div>
      <div class="muted">压力/支撑由当日高低、开盘、MA5/10/20/60、近5日与近20日高低、上市以来高低自动推导（相差 &lt;0.2% 合并标注）。</div>
    </div>
    <div class="secTitle"><h2>多空信号</h2><span>由数据规则生成</span></div>
    <div class="sig bull"><h4 style="color:#B91C1C">▲ 偏多信号</h4><ul>{bull_li}</ul></div>
    <div class="sig bear"><h4 style="color:#047857">▼ 偏空 / 风险信号</h4><ul>{bear_li}</ul></div>
    <div class="sig" style="background:#F4F7FC;border:1px solid #D9E4F2"><h4 style="color:#1D4ED8">◆ 下一交易日关注</h4><ul>{watch_li}</ul></div>
    <div class="secTitle"><h2>近100日单日涨跌分布</h2><span>历史频率 · 非预测 上涨{ D["up_days"] }日</span></div>
    <div class="card">
      <div class="prob">{dist_html}</div>
      <div class="muted">统计区间 {md(W100[0]["date"])}–{md(W100[-1]["date"])} 共 {D["n100"]} 个交易日，按单日涨跌幅分档计数（经验频率，不代表对下一交易日的预测）。</div>
    </div>
    <div class="secTitle"><h2>事件时间线</h2><span>新闻人工维护 + 行情自动摘要</span></div>
    <div class="card tl">{ev_html}</div>
    <div class="foot">以上为公开信息整理与历史统计，不构成投资建议</div>
  </div>
'''

details = f'''
<div class="detail" id="d-kline">
  <div class="dhead"><button class="back" onclick="closeD()">‹</button><b>近100个交易日 · 日K</b><span class="dsub">{md(W100[0]["date"])} – {md(W100[-1]["date"])}</span></div>
  <div class="dbody">
    <div class="kpi2">
      <div class="kpi"><div class="lab">区间涨跌（基期 {b100d} 收 {D["b100"]["c"]:.1f}）</div><div class="num {"up" if D["rel100_tot"]["s"] >= 0 else "down"}">{pct(D["rel100_tot"]["s"])}</div><div class="note">距区间最高 {D["hi100"]["h"]:.1f} 回撤 {dd_from_hi:.1f}%</div></div>
      <div class="kpi"><div class="lab">区间最高 / 最低</div><div class="num">{D["hi100"]["h"]:.1f} / {D["lo100"]["l"]:.1f}</div><div class="note">高 {md(D["hi100"]["date"])} · 低 {md(D["lo100"]["date"])} · 自低点反弹 {rebound:+.0f}%</div></div>
      <div class="kpi"><div class="lab">日均成交额 / 换手</div><div class="num">{avg_amt100:.2f} 亿</div><div class="note">100 日日均换手 {avg_turn100:.2f}%</div></div>
      <div class="kpi"><div class="lab">最大单日涨 / 跌</div><div class="num"><span class="up">+{D["mxu100"]["chg"]:.1f}%</span> / <span class="down">{D["mxd100"]["chg"]:.1f}%</span></div><div class="note">{md(D["mxu100"]["date"])} 涨 · {md(D["mxd100"]["date"])} 跌</div></div>
    </div>
    <div class="card"><img src="data:image/png;base64,{m7}">
      <div class="muted">100 根日K（前复权）+ MA5 / MA20 / MA60，下方为成交额。红点为区间最高 {D["hi100"]["h"]:.1f}（{md(D["hi100"]["date"])}），绿点为最低 {D["lo100"]["l"]:.1f}（{md(D["lo100"]["date"])}）。</div>
    </div>
    <div class="card"><div class="rows">
      <div class="row"><span class="k">最新 MA5 / MA10</span><b>{f2(D["MA"][5][-1])} / {f2(D["MA"][10][-1])}</b></div>
      <div class="row"><span class="k">最新 MA20 / MA60</span><b>{f2(D["MA"][20][-1])} / {f2(D["MA"][60][-1])}</b></div>
      <div class="row"><span class="k">区间振幅（最高/最低）</span><b>{range_amp:.2f} 倍</b></div>
    </div></div>
    <div class="secTitle"><h2>逐日明细</h2><span>100 个交易日 · 表内上下滑动</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <div class="tw"><table id="tK100"><thead><tr><th>日期</th><th>收盘</th><th>涨跌</th><th>最高</th><th>最低</th><th>成交额(亿)</th><th>换手</th></tr></thead><tbody></tbody></table></div>
      <div class="muted" style="padding:0 6px">来源：腾讯财经日线（前复权）。区间基期为 {D["b100"]["date"]} 收盘 {D["b100"]["c"]:.1f}。</div>
    </div>
  </div>
</div>

<div class="detail" id="d-rel">
  <div class="dhead"><button class="back" onclick="closeD()">‹</button><b>近100个交易日 · 相对表现</b><span class="dsub">{md(W100[0]["date"])} – {md(W100[-1]["date"])}</span></div>
  <div class="dbody">
    <div class="kpi2">
      <div class="kpi"><div class="lab">MINIMAX 区间涨跌</div><div class="num {"up" if D["rel100_tot"]["s"] >= 0 else "down"}">{pct(D["rel100_tot"]["s"])}</div><div class="note">基期 {b100d} 收盘</div></div>
      <div class="kpi"><div class="lab">相对恒生科技</div><div class="num {"up" if rel100_rel >= 0 else "down"}">{rel100_rel:+.2f}pct</div><div class="note">100 日跑{"赢" if rel100_rel >= 0 else "输"}恒科</div></div>
      <div class="kpi"><div class="lab">恒生指数</div><div class="num {"up" if (D["rel100_tot"]["h"] or 0) >= 0 else "down"}">{pct(D["rel100_tot"]["h"])}</div><div class="note">同期恒指</div></div>
      <div class="kpi"><div class="lab">恒生科技</div><div class="num {"up" if (D["rel100_tot"]["k"] or 0) >= 0 else "down"}">{pct(D["rel100_tot"]["k"])}</div><div class="note">同期恒科</div></div>
    </div>
    <div class="card"><img src="data:image/png;base64,{m8}">
      <div class="muted">区间累计涨跌幅，基期为 {b100d} 收盘。区间内最弱时 MINIMAX 累计 {rel_min["s"]:.1f}%（{md(rel_min_d)}），最新 {D["rel100_tot"]["s"]:+.1f}%。</div>
    </div>
    <div class="secTitle"><h2>逐日累计表现</h2><span>100 个交易日 · 表内上下滑动</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <div class="tw"><table id="tR100"><thead><tr><th>日期</th><th>MINIMAX</th><th>恒指</th><th>恒科</th><th>相对恒科</th></tr></thead><tbody></tbody></table></div>
      <div class="muted" style="padding:0 6px">均为区间累计涨跌幅（%），相对恒科 = MINIMAX − 恒科（pct）。</div>
    </div>
  </div>
</div>

<div class="detail" id="d-hsgt">
  <div class="dhead"><button class="back" onclick="closeD()">‹</button><b>港股通持股 · 可回溯区间</b><span class="dsub">{md(HS[0]["date"])} – {md(HS[-1]["date"])}</span></div>
  <div class="dbody">
    <div class="notice">近 100 个交易日中，<b>{HS[0]["date"]} 之前 {miss_days} 个交易日</b>的港股通持股数据<b>未获取到</b>：东方财富该接口最早仅返回 {HS[0]["date"]}（公司 2026/8/6 才调入港股通，接口历史不全）。以下为可获取的 {len(HS)} 个交易日。</div>
    <div class="kpi2">
      <div class="kpi"><div class="lab">持股（{md(HS[0]["date"])} → {md(HS[-1]["date"])}）</div><div class="num up">{hs_ret:+.1f}%</div><div class="note">{HS[0]["num"]:,.2f} 万 → {HS[-1]["num"]:,.2f} 万股</div></div>
      <div class="kpi"><div class="lab">占已发行股本</div><div class="num">{HS[-1]["ratio"]:.2f}%</div><div class="note">{HS[0]["ratio"]:.2f}% → {HS[-1]["ratio"]:.2f}%（{HS[-1]["ratio"] - HS[0]["ratio"]:+.2f}pct）</div></div>
    </div>
    <div class="card"><img src="data:image/png;base64,{m9}">
      <div class="muted">港股通持股占已发行股本（%）。{md(mxs["date"])} 单日增持最多 +{mxs["dv"]:,.2f} 万股；{md(mns["date"])} 单日减持最多 {mns["dv"]:,.2f} 万股。</div>
    </div>
    <div class="secTitle"><h2>逐日持股明细</h2><span>{len(HS)} 个交易日 · 表内上下滑动</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <div class="tw"><table id="tH100"><thead><tr><th>日期</th><th>持股(万股)</th><th>占比</th><th>变动(万股)</th><th>收盘</th></tr></thead><tbody></tbody></table></div>
      <div class="muted" style="padding:0 6px">来源：东方财富数据中心（沪+深港通合计，T-2 披露）。</div>
    </div>
  </div>
</div>

<div class="detail" id="d-south">
  <div class="dhead"><button class="back" onclick="closeD()">‹</button><b>南向资金净买入 · 近100个交易日</b><span class="dsub">{md(d0)} – {md(d1)}</span></div>
  <div class="dbody">
    <div class="notice">近 100 个交易日的逐日「港股通成交净买入」<b>数据未获取到</b>：该口径来自证券时报·数据宝 / 格隆汇逐日披露，没有稳定的历史接口；东方财富只提供 T-2 持股，而持股变动不等于成交净买入，不能用它反推。目前已采集 <b>10 个交易日</b>（{md(d0)} – {md(d1)}），其中缺失 {len(D["south_missing"])} 日。</div>
    <div class="kpi2">
      <div class="kpi"><div class="lab">已采集区间累计净买入</div><div class="num up">{f2(D["cum_avail"])} 亿</div><div class="note">{len(south_vals)} 个有数据交易日</div></div>
      <div class="kpi"><div class="lab">单日均值</div><div class="num">{("%.2f 亿" % (sum(south_vals) / len(south_vals))) if south_vals else MISS}</div><div class="note">最大 {("%.2f 亿" % max(south_vals)) if south_vals else "—"} · 最小 {("%.2f 亿" % min(south_vals)) if south_vals else "—"}</div></div>
    </div>
    <div class="secTitle"><h2>已采集的逐日净买入</h2><span>10 个交易日</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <div class="tw"><table id="tS100"><thead><tr><th>日期</th><th>净买入(亿)</th><th>累计(亿)</th><th>连续天数</th><th>当日涨跌</th></tr></thead><tbody></tbody></table></div>
      <div class="muted" style="padding:0 6px">来源：证券时报·数据宝 / 格隆汇。持股比例的 100 日视角见「持股」页下钻。</div>
    </div>
  </div>
</div>

<div class="detail" id="d-short">
  <div class="dhead"><button class="back" onclick="closeD()">‹</button><b>沽空 · 近100个交易日</b><span class="dsub">{md(d0)} – {md(d1)}</span></div>
  <div class="dbody">
    <div class="notice">近 100 个交易日的逐日沽空金额与沽空比率<b>数据未获取到</b>：目前只有 AAStocks / DB Power 的逐日全日数据（10 个交易日，{md(d0)} – {md(d1)}），无稳定的历史批量接口。</div>
    <div class="kpi2">
      <div class="kpi"><div class="lab">已采集区间沽空均值</div><div class="num">{f2(D["avg_short"])} 亿</div><div class="note">比率均值 {f2(D["avg_sr"])}%</div></div>
      <div class="kpi"><div class="lab">未平仓空仓（{md(oi["date"])}）</div><div class="num">{oi["pct"]:.2f}%</div><div class="note">{oi["shares_wan"]:,.2f} 万股 · 平均成本 {oi["avg_cost"]:.2f}</div></div>
    </div>
    <div class="secTitle"><h2>已采集的逐日沽空</h2><span>10 个交易日</span></div>
    <div class="card" style="padding:8px 6px 10px">
      <div class="tw"><table id="tSH100"><thead><tr><th>日期</th><th>沽空(亿)</th><th>比率</th><th>成交额(亿)</th><th>涨跌</th></tr></thead><tbody></tbody></table></div>
      <div class="muted" style="padding:0 6px">来源：AAStocks 全日沽空（截至 16:25）。</div>
    </div>
  </div>
</div>
'''

nav = f'''
  <div class="nav">
    <button class="on" data-t="home"><span class="ic">⌂</span>首页</button>
    <button data-t="quote"><span class="ic">▤</span>行情</button>
    <button data-t="flow"><span class="ic">⇄</span>资金</button>
    <button data-t="hold"><span class="ic">◈</span>持股</button>
    <button data-t="short"><span class="ic">◉</span>沽空</button>
    <button data-t="signal"><span class="ic">✦</span>信号</button>
  </div>
</div>
'''

JS = r'''
const D10 = __D10__, HDATA = __HDATA__, K100 = __K100__, R100 = __R100__, H100 = __H100__;
const NA = '<span class="na">未获取到</span>';
const f = (v, d = 2) => Number(v).toFixed(d);
const cls = v => (v === null || v === undefined) ? '' : (v >= 0 ? 'up' : 'down');
const sg = (v, d = 2, suf = '%') => (v === null || v === undefined) ? NA : '<span class="' + cls(v) + '">' + (v >= 0 ? '+' : '') + f(v, d) + suf + '</span>';
const num = (v, d = 2) => (v === null || v === undefined) ? NA : f(v, d);
let h = '';
D10.forEach((r, i) => { h += '<tr class="' + (i === 9 ? 'hot' : '') + '"><td>' + r.d + '</td><td><b>' + f(r.c) + '</b></td><td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td><td>' + f(r.h, 1) + '</td><td>' + f(r.l, 1) + '</td><td>' + f(r.amt) + '</td><td>' + f(r.turn) + '%</td></tr>'; });
document.querySelector('#tQuote tbody').innerHTML = h;
h = '';
D10.forEach((r, i) => { const rel = (r.hst === null) ? null : r.chg - r.hst; h += '<tr class="' + (i === 9 ? 'hot' : '') + '"><td>' + r.d + '</td><td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td>' + (r.hsi === null ? '<td>' + NA + '</td>' : '<td class="' + cls(r.hsi) + '">' + (r.hsi >= 0 ? '+' : '') + f(r.hsi) + '%</td>') + (r.hst === null ? '<td>' + NA + '</td>' : '<td class="' + cls(r.hst) + '">' + (r.hst >= 0 ? '+' : '') + f(r.hst) + '%</td>') + (rel === null ? '<td>' + NA + '</td>' : '<td class="' + cls(rel) + '">' + (rel >= 0 ? '+' : '') + f(rel) + 'pct</td>') + '</tr>'; });
document.querySelector('#tIdx tbody').innerHTML = h;
const southRow = (r, i) => '<tr class="' + (i === 9 ? 'hot' : '') + '"><td>' + r.d + '</td>' + (r.south === null ? '<td>' + NA + '</td>' : '<td class="up">+' + f(r.south) + '</td>') + (r.cum === null ? '<td>' + NA + '</td>' : '<td>' + f(r.cum) + '</td>') + (r.streak === null ? '<td>' + NA + '</td>' : '<td>' + r.streak + '</td>') + '<td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td></tr>';
h = ''; D10.forEach((r, i) => { h += southRow(r, i); });
document.querySelector('#tSouth tbody').innerHTML = h;
document.querySelector('#tS100 tbody').innerHTML = h;
const shortRow = (r, i) => '<tr class="' + (i === 9 ? 'hot' : '') + '"><td>' + r.d + '</td>' + (r.short === null ? '<td>' + NA + '</td>' : '<td>' + f(r.short) + '</td>') + (r.sr === null ? '<td>' + NA + '</td>' : (r.sr >= 10 ? '<td style="color:#B45309;font-weight:700">' + f(r.sr) + '%</td>' : '<td>' + f(r.sr) + '%</td>')) + '<td>' + f(r.amt) + '</td><td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td></tr>';
h = ''; D10.forEach((r, i) => { h += shortRow(r, i); });
document.querySelector('#tShort tbody').innerHTML = h;
document.querySelector('#tSH100 tbody').innerHTML = h;
h = '';
HDATA.forEach((r, i) => { h += '<tr class="' + (i === HDATA.length - 1 ? 'hot' : '') + '"><td>' + r.d + '</td><td><b>' + f(r.n) + '</b></td><td class="up">' + f(r.r) + '%</td><td class="' + cls(r.dv) + '">' + (r.dv >= 0 ? '+' : '') + f(r.dv) + '</td><td>' + f(r.cap) + '</td><td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td></tr>'; });
document.querySelector('#tHgt tbody').innerHTML = h;
h = '';
K100.forEach((r, i) => { h += '<tr class="' + (i === K100.length - 1 ? 'hot' : '') + '"><td>' + r.d + '</td><td><b>' + f(r.c) + '</b></td><td class="' + cls(r.chg) + '">' + (r.chg >= 0 ? '+' : '') + f(r.chg) + '%</td><td>' + f(r.h, 1) + '</td><td>' + f(r.l, 1) + '</td><td>' + f(r.amt) + '</td><td>' + f(r.turn) + '%</td></tr>'; });
document.querySelector('#tK100 tbody').innerHTML = h;
h = '';
R100.forEach((r, i) => { const rel = (r.k === null) ? null : r.a - r.k; h += '<tr class="' + (i === R100.length - 1 ? 'hot' : '') + '"><td>' + r.d + '</td><td class="' + cls(r.a) + '">' + (r.a >= 0 ? '+' : '') + f(r.a) + '%</td><td class="' + cls(r.h) + '">' + (r.h >= 0 ? '+' : '') + f(r.h) + '%</td><td class="' + cls(r.k) + '">' + (r.k >= 0 ? '+' : '') + f(r.k) + '%</td><td class="' + cls(rel) + '">' + (rel >= 0 ? '+' : '') + f(rel) + 'pct</td></tr>'; });
document.querySelector('#tR100 tbody').innerHTML = h;
h = '';
H100.forEach((r, i) => { h += '<tr class="' + (i === H100.length - 1 ? 'hot' : '') + '"><td>' + r.d + '</td><td><b>' + f(r.n) + '</b></td><td class="up">' + f(r.r) + '%</td><td class="' + cls(r.dv) + '">' + (r.dv >= 0 ? '+' : '') + f(r.dv) + '</td><td>' + f(r.c) + '</td></tr>'; });
document.querySelector('#tH100 tbody').innerHTML = h;
document.querySelectorAll('.nav button').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('.nav button').forEach(x => x.classList.remove('on'));
    b.classList.add('on');
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.getElementById('p-' + b.dataset.t).classList.add('active');
    window.scrollTo({ top: 0, behavior: 'instant' });
  });
});
function openD(id) { const el = document.getElementById('d-' + id); if (!el) return; el.classList.add('on'); el.scrollTop = 0; document.body.classList.add('lock'); }
function closeD() { document.querySelectorAll('.detail.on').forEach(x => x.classList.remove('on')); document.body.classList.remove('lock'); }
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeD(); });
'''

html = ('<!DOCTYPE html>' +
        '<html lang="zh-CN"><head><meta charset="utf-8">' +
        '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover">' +
        '<meta name="theme-color" content="#0F1E33">' +
        '<title>MINIMAX 盯盘</title>' +
        '<style>' + CSS + '</style></head><body>' +
        body + nav + details +
        '<script>' + JS + '</script></body></html>')
html = (html.replace('__D10__', D10).replace('__HDATA__', HDATA).replace('__K100__', K100J)
            .replace('__R100__', R100J).replace('__H100__', H100J))
open(os.path.join(B.BASE, 'minimax_miniapp.html'), 'w', encoding='utf-8').write(html)
print('miniapp written', len(html), D['date'])
