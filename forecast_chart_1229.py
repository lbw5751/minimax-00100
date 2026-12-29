# -*- coding: utf-8 -*-
import json, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/mmx/k45_1229.json'))
arr = d["data"]["hk00100"]["qfqday"]
rows = [dict(date=r[0], o=float(r[1]), c=float(r[2]), h=float(r[3]), l=float(r[4]),
             v=float(r[5]), d=dt.datetime.strptime(r[0], "%Y-%m-%d")) for r in arr]
full = rows[:-1]  # up to 12/28 close
closes = [r["c"] for r in full]
def ma(n):
    out = [None]*len(closes)
    for i in range(n-1, len(closes)):
        out[i] = sum(closes[i-n+1:i+1])/n
    return out
ma5 = ma(5); ma10 = ma(10)
print("MA5", round(ma5[-1], 2), "MA10", round(ma10[-1], 2))

# 15 sessions including today's intraday bar
s = rows[-11:]
UP = "#D64541"; DN = "#1E9E6E"; GRID = "#E6E8EC"; INK = "#1F2328"; MUT = "#6B7280"

fig = plt.figure(figsize=(14.2, 6.8), facecolor="white")
gs = fig.add_gridspec(1, 2, width_ratios=[2.3, 1.0], wspace=0.12, left=0.05, right=0.975, top=0.85, bottom=0.16)
ax = fig.add_subplot(gs[0, 0])
x = [r["d"] for r in s]
for i, r in enumerate(s):
    is_today = (i == len(s)-1)
    col = UP if r["c"] >= r["o"] else DN
    if is_today:
        col = "#F0A202"
    ax.vlines(r["d"], r["l"], r["h"], color=col, lw=1.25, zorder=2)
    ax.add_patch(Rectangle((mdates.date2num(r["d"])-0.31, min(r["o"], r["c"])), 0.62, max(abs(r["c"]-r["o"]), 0.8),
                           facecolor=col if not is_today else "white", edgecolor=col, lw=1.2 if is_today else 0.6, zorder=3))
xs = x[:-1]
idx0 = len(full) - len(xs)
ax.plot(xs, ma5[idx0:], color="#F0A202", lw=1.5, label="MA5 240.8", zorder=4)
ax.plot(xs, ma10[idx0:], color="#3B82F6", lw=1.5, label="MA10 225.4", zorder=4)

lv = [(268.0, "268  7月配股价 / 套牢区", "#B42318"),
      (256.4, "256.4  12/21 高", "#B42318"),
      (249.2, "249.2  12/24 低 / 缺口下沿", "#166534"),
      (241.8, "241.8  12/29 今高（触 MA5 回落）", "#B45309"),
      (230.0, "230.0  12/28 收盘", "#374151"),
      (225.4, "225.4  MA10", "#1D4ED8"),
      (218.2, "218.2  12/28 低", "#166534"),
      (211.2, "211.2  12/23 低", "#166534")]
xr = x[-1] + dt.timedelta(days=9.0)
for y, lab, c in lv:
    ax.plot([x[0]-dt.timedelta(days=0.6), xr], [y, y], color=c, lw=0.7, ls=":", alpha=0.55, zorder=1)
    ax.text(x[-1] + dt.timedelta(days=1.4), y, lab, fontsize=7.2, color=c, va="center", ha="left",
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85), zorder=6)

ax.set_ylim(188, 282)
ax.set_xlim(x[0]-dt.timedelta(days=1.2), xr+dt.timedelta(days=1.2))
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.set_title("00100.HK 近 11 个交易日（12/14–12/29 盘中）：12/28 假突破长阴 -11.13%，12/29 高开修复、241.8 触 MA5 回落", fontsize=11.6, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=8.4, frameon=False, bbox_to_anchor=(0.0, 1.0))

def ann(xy, xytext, text, color=INK, ha="center", fs=7.9):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=7)
ann((dt.datetime(2026, 12, 28), 269.6), (dt.datetime(2026, 12, 25), 275.2), "12/28 高 269.6 后跳水，收 230.0（-11.13%）", color=UP, fs=7.6)
ann((dt.datetime(2026, 12, 29), 241.8), (dt.datetime(2026, 12, 22), 262), "12/29 开 236 → 低 231.0 → 高 241.8\n现 237.8–240 区间震荡", color="#B45309", fs=7.4)

ax2 = fig.add_subplot(gs[0, 1])
scen = [("大涨 > +5%\n(收 > 241.5)", 22, UP, "#F4C7C3"),
        ("小涨 0 ~ +5%\n(230–241.5)", 40, "#E8A3A1", "#FBE3E1"),
        ("小跌 0 ~ -5%\n(218.5–230)", 24, "#8FCFB6", "#E3F3EC"),
        ("大跌 -5% ~ -10%\n(207–218.5)", 11, "#3DAE84", "#CDEBDD"),
        ("重挫 < -10%\n(< 207)", 3, "#1E9E6E", "#B9E2D0")]
y = list(range(len(scen)))[::-1]
ax2.barh(y, [s[1] for s in scen], height=0.62, color=[s[3] for s in scen], edgecolor=[s[2] for s in scen], lw=1.0, zorder=3)
for yi, (lab, p, _, _) in zip(y, scen):
    ax2.text(p+1.0, yi, f"{p}%", va="center", fontsize=10.2, color=INK, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels([s[0] for s in scen], fontsize=7.8)
ax2.set_xlim(0, 52)
ax2.set_title("12/29（周二·全天市）收盘情景概率", fontsize=11.0, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="x", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top", "right"]: ax2.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
ax2.set_xlabel("上涨概率 62%  |  下跌概率 38%   ·   基准区间 233–243", fontsize=8.8, color=INK, fontweight="bold", labelpad=10)

fig.text(0.05, 0.045, "数据：腾讯日线/行情（12/29 09:50 盘中，现价约 237.8–240，盘中 231.0–241.8）、证券时报数据宝（12/28 南向：00100 净卖出 2,420 万，16 连买终结）、AAStocks（12/28 全日沽空 6.33 亿 / 6.46%）。", fontsize=7.3, color="#8A8F98")
fig.text(0.05, 0.015, "隔夜美股 12/28：道指 -0.11%、纳指 -0.38%、标普 -0.16%，英伟达 +0.01%；FT 报道 OpenAI 未达 Q4 收入目标。概率为主观估计、盘中所作，不构成投资建议。", fontsize=7.3, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_forecast_1229.png", dpi=170, facecolor="white")
print("saved")
