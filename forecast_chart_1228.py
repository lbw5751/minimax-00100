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

d = json.load(open('/workspace/mmx/k45_1228.json'))
arr = d["data"]["hk00100"]["qfqday"]
rows = [dict(date=r[0], o=float(r[1]), c=float(r[2]), h=float(r[3]), l=float(r[4]),
             v=float(r[5]), d=dt.datetime.strptime(r[0], "%Y-%m-%d")) for r in arr]
closes = [r["c"] for r in rows]
def ma(n):
    out = [None]*len(closes)
    for i in range(n-1, len(closes)):
        out[i] = sum(closes[i-n+1:i+1])/n
    return out
ma5 = ma(5); ma10 = ma(10)
print("MA5", round(ma5[-1], 2), "MA10", round(ma10[-1], 2))
s = rows[-15:]
UP = "#D64541"; DN = "#1E9E6E"; GRID = "#E6E8EC"; INK = "#1F2328"; MUT = "#6B7280"

fig = plt.figure(figsize=(13.6, 6.4), facecolor="white")
gs = fig.add_gridspec(1, 2, width_ratios=[2.35, 1.0], wspace=0.12, left=0.05, right=0.975, top=0.86, bottom=0.145)
ax = fig.add_subplot(gs[0, 0])
x = [r["d"] for r in s]
for r in s:
    col = UP if r["c"] >= r["o"] else DN
    ax.vlines(r["d"], r["l"], r["h"], color=col, lw=1.25, zorder=2)
    ax.add_patch(Rectangle((mdates.date2num(r["d"])-0.31, min(r["o"], r["c"])), 0.62, max(abs(r["c"]-r["o"]), 0.8),
                           facecolor=col, edgecolor=col, lw=0.6, zorder=3))
idx0 = len(rows) - 15
ax.plot(x, ma5[idx0:], color="#F0A202", lw=1.5, label="MA5 238.6", zorder=4)
ax.plot(x, ma10[idx0:], color="#3B82F6", lw=1.5, label="MA10 225.2", zorder=4)

lv = [(280.0, "280", "#B42318"), (268.0, "7月配股价 268（套牢区）", "#B42318"),
      (256.4, "12/21 高 256.4（已破，转支撑）", "#166534"),
      (249.2, "12/24 低 / 缺口上沿 249.2", "#166534")]
xr = x[-1] + dt.timedelta(days=2.6)
for y, lab, c in lv:
    ax.plot([x[0]-dt.timedelta(days=0.6), xr], [y, y], color=c, lw=0.7, ls=":", alpha=0.6, zorder=1)
    ax.text(x[0], y + 0.9, lab, fontsize=7.4, color=c, va="bottom", ha="left")

fd = dt.datetime(2026, 12, 28)
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 246), 0.84, 27.5, facecolor="#FFF4E5", edgecolor="#F0A202", lw=1.0, alpha=0.95, zorder=2))
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 258.8), 0.84, 12.9, facecolor="#F59E0B", edgecolor="none", alpha=0.40, zorder=3))
ax.text(fd, 275.8, "12/28 预测\n基准 259–272", ha="center", va="bottom", fontsize=7.6, color="#92400E", fontweight="bold")

ax.set_ylim(95, 312)
ax.set_xlim(x[0]-dt.timedelta(days=0.9), xr+dt.timedelta(days=3.6))
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.set_title("00100.HK 近 15 个交易日（12/04–12/24）：缩量突破 256.4，站上全部均线，下一关 268", fontsize=11.8, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=8.4, frameon=False)

def ann(xy, xytext, text, color=INK, ha="center", fs=7.9):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=7)
ann((dt.datetime(2026, 12, 24), 249.2), (dt.datetime(2026, 12, 16), 128), "12/24 半日市 +7.39%\n缩量突破，缺口 241–249 未补", color=UP, fs=7.6)
ann((dt.datetime(2026, 12, 21), 256.4), (dt.datetime(2026, 12, 14), 292), "12/21 高 256.4", color=UP)

ax2 = fig.add_subplot(gs[0, 1])
scen = [("大涨 > +5%", 20, UP), ("小涨 0 ~ +5%", 34, "#E8A3A1"), ("小跌 0 ~ -5%", 28, "#8FCFB6"), ("大跌 -5% ~ -10%", 13, "#3DAE84"), ("重挫 < -10%", 5, "#1E9E6E")]
y = list(range(len(scen)))[::-1]
ax2.barh(y, [s[1] for s in scen], height=0.58, color=[s[2] for s in scen], zorder=3)
for yi, (lab, p, _) in zip(y, scen):
    ax2.text(p+1.0, yi, f"{p}%", va="center", fontsize=9.6, color=INK, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels([s[0] for s in scen], fontsize=8.8)
ax2.set_xlim(0, 40)
ax2.set_title("12/28（周一·复市）收盘情景概率", fontsize=11.3, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="x", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top", "right"]: ax2.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
ax2.text(0.98, 0.03, "上涨概率 54%  |  下跌概率 46%", transform=ax2.transAxes, ha="right", va="bottom",
         fontsize=9.4, color=INK, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))

fig.text(0.05, 0.035, "数据：腾讯日线/行情（截至 12/24 半日市）、财联社 12/24（南向净买入 6.64 亿、00100 净买入 2.35 亿）、华泰证券 12/28 研报；截至 2026-12-28 08:50。", fontsize=7.5, color="#8A8F98")
fig.text(0.05, 0.012, "假期：美股 12/24 半日市收涨（纳指 +0.63%、标普 +0.71%、英伟达 +0.72%），12/25 休市；00100 已连续 16 日获南向净买入累计 51.87 亿；今日 12/31 半日市、1/1 休市。概率为主观估计，不构成投资建议。", fontsize=7.5, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_forecast_1228.png", dpi=170, facecolor="white")
print("saved")
