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

d = json.load(open('/workspace/mmx/k45.json'))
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
ax.plot(x, ma5[idx0:], color="#F0A202", lw=1.5, label="MA5 229.8", zorder=4)
ax.plot(x, ma10[idx0:], color="#3B82F6", lw=1.5, label="MA10 217.9", zorder=4)

lv = [(256.4, "12/21 高 256.4", "#B42318"),
      (247.2, "12/23 高 247.2", "#B42318"),
      (229.8, "MA5 229.8", "#166534"),
      (217.9, "MA10 217.9", "#166534")]
xr = x[-1] + dt.timedelta(days=2.6)
for y, lab, c in lv:
    ax.plot([x[0]-dt.timedelta(days=0.6), xr], [y, y], color=c, lw=0.7, ls=":", alpha=0.6, zorder=1)
    ax.text(xr+dt.timedelta(days=2.4), y, lab, fontsize=7.4, color=c, va="center", ha="left")

fd = dt.datetime(2026, 12, 24)
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 224), 0.84, 32.4, facecolor="#FFF4E5", edgecolor="#F0A202", lw=1.0, alpha=0.95, zorder=2))
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 236), 0.84, 11.2, facecolor="#F59E0B", edgecolor="none", alpha=0.40, zorder=3))
ax.text(fd, 259.5, "12/24 预测（半日市）\n基准 236–247", ha="center", va="bottom", fontsize=7.9, color="#92400E", fontweight="bold")

ax.set_ylim(95, 306)
ax.set_xlim(x[0]-dt.timedelta(days=0.9), xr+dt.timedelta(days=5.2))
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.set_title("00100.HK 近 15 个交易日（12/03–12/23）：V 型修复，收复 100 日线 226.8，RSI14 73.9", fontsize=12.0, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=8.4, frameon=False)

def ann(xy, xytext, text, color=INK, ha="center", fs=7.9):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=7)
ann((dt.datetime(2026, 12, 11), 229.2), (dt.datetime(2026, 12, 8), 262), "12/11 +22.1%\n收 227.6")
ann((dt.datetime(2026, 12, 21), 256.4), (dt.datetime(2026, 12, 17), 283), "12/21 高 256.4\n+13.16%", color=UP)
ann((dt.datetime(2026, 12, 23), 211.2), (dt.datetime(2026, 12, 16)+dt.timedelta(days=0), 128), "12/23 低 211.2\n触及 MA10 后收 241（+6.35%）", color=DN, fs=7.6)

ax2 = fig.add_subplot(gs[0, 1])
scen = [("大涨 > +5%", 22, UP), ("小涨 0 ~ +5%", 33, "#E8A3A1"), ("小跌 0 ~ -5%", 28, "#8FCFB6"), ("大跌 -5% ~ -10%", 13, "#3DAE84"), ("重挫 < -10%", 4, "#1E9E6E")]
y = list(range(len(scen)))[::-1]
ax2.barh(y, [s[1] for s in scen], height=0.58, color=[s[2] for s in scen], zorder=3)
for yi, (lab, p, _) in zip(y, scen):
    ax2.text(p+1.0, yi, f"{p}%", va="center", fontsize=9.6, color=INK, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels([s[0] for s in scen], fontsize=8.8)
ax2.set_xlim(0, 40)
ax2.set_title("12/24（周四·半日市）收盘情景概率", fontsize=11.3, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="x", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top", "right"]: ax2.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
ax2.text(0.98, 0.03, "上涨概率 55%  |  下跌概率 45%", transform=ax2.transAxes, ha="right", va="bottom",
         fontsize=9.4, color=INK, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))

fig.text(0.05, 0.035, "数据：腾讯日线/行情、新华网与金十（12/23 美股）、证券时报·数据宝、AAStocks（沽空）、etnet；截至 2026-12-24 08:40。", fontsize=7.5, color="#8A8F98")
fig.text(0.05, 0.012, "隔夜：纳指 +1.14%、标普 +0.82%、道指 +0.65%，英伟达 +4.36%、Anthropic +11%；12/23 南向净买入 3.85 亿、全日沽空 7.78 亿/8.65%；12/24 仅上午交易，12/25 休市，12/28 复市。概率为主观估计，不构成投资建议。", fontsize=7.5, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_forecast_1224.png", dpi=170, facecolor="white")
print("saved")
