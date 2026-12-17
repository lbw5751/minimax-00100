
import json, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm
import urllib.request

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

url="https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param=hk00100,day,,,60,qfq"
d=json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=20).read())
arr=d["data"]["hk00100"]["qfqday"]
rows=[dict(date=r[0],o=float(r[1]),c=float(r[2]),h=float(r[3]),l=float(r[4]),v=float(r[5]),d=dt.datetime.strptime(r[0],"%Y-%m-%d")) for r in arr]
closes=[r["c"] for r in rows]
def ma(n):
    out=[None]*len(closes)
    for i in range(n-1,len(closes)): out[i]=sum(closes[i-n+1:i+1])/n
    return out
ma5=ma(5); ma10=ma(10); ma20=ma(20)
s=rows[-10:]
UP="#D64541"; DN="#1E9E6E"; GRID="#E6E8EC"; INK="#1F2328"; MUT="#6B7280"

fig=plt.figure(figsize=(13.4,6.0), facecolor="white")
gs=fig.add_gridspec(1,2,width_ratios=[2.35,1.0],wspace=0.16,left=0.055,right=0.975,top=0.87,bottom=0.12)
ax=fig.add_subplot(gs[0,0])
x=[r["d"] for r in s]
for r in s:
    up=r["c"]>=r["o"]; col=UP if up else DN
    ax.vlines(r["d"], r["l"], r["h"], color=col, lw=1.3, zorder=2)
    ax.add_patch(Rectangle((mdates.date2num(r["d"])-0.32, min(r["o"],r["c"])), 0.64, max(abs(r["c"]-r["o"]),0.5),
                           facecolor=col, edgecolor=col, lw=0.6, zorder=3))
idx0=len(rows)-10
ax.plot(x, ma5[idx0:], color="#F0A202", lw=1.4, label="MA5 206.0", zorder=4)
ax.plot(x, ma10[idx0:], color="#3B82F6", lw=1.4, label="MA10 183.9", zorder=4)
ax.axhline(206.04, color="#F0A202", lw=0.7, ls=":")
ax.axhline(183.90, color="#3B82F6", lw=0.7, ls=":")
ax.set_ylim(95, 268)
ax.set_xlim(x[0]-dt.timedelta(days=0.8), x[-1]+dt.timedelta(days=1.6))
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
ax.set_ylabel("港元", fontsize=9, color=MUT)
ax.set_title("近 10 个交易日（12/03–12/16）：+83%，冲高 240 后巨震，今日长下影收回 204", fontsize=12.5, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=8.5, frameon=False)
def ann(date, xy, xytext, text, color=INK, ha="center", fs=8.4, box=True):
    dd=dt.datetime.strptime(date,"%Y-%m-%d")
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=7)
ann("2026-12-03", (dt.datetime(2026,12,3),138), (dt.datetime(2026,12,3),160), "12/3 M4发布\n+19.1%")
ann("2026-12-04", (dt.datetime(2026,12,4),196), (dt.datetime(2026,12,4),225), "12/4 成交142亿\n换手31%")
ann("2026-12-11", (dt.datetime(2026,12,11),230), (dt.datetime(2026,12,9),247), "12/11 MIM内测 +22.1%", fs=8.2)
ann("2026-12-14", (dt.datetime(2026,12,14),240), (dt.datetime(2026,12,14),258), "12/14 高 240", ha="right", fs=8.2)
ann("2026-12-15", (dt.datetime(2026,12,15),192.2), (dt.datetime(2026,12,15)-dt.timedelta(days=0.6),145), "12/15 -11.95%\n收 193.0", color=DN, fs=8.2)
ann("2026-12-16", (dt.datetime(2026,12,16),185.9), (dt.datetime(2026,12,16)-dt.timedelta(days=2.2),120), "12/16 低 185.9 → 收 204.0\n+5.70%，下影 8.9%", color=UP, fs=8.2)

ax2=fig.add_subplot(gs[0,1])
scen=[("大涨   > +5%",23,UP),("小涨   0 ~ +5%",22,"#E8A3A1"),("小跌   0 ~ -5%",24,"#8FCFB6"),("大跌  -5% ~ -10%",16,"#3DAE84"),("重挫  < -10%",15,"#1E9E6E")]
y=list(range(len(scen)))[::-1]
ax2.barh(y,[s[1] for s in scen], height=0.58, color=[s[2] for s in scen], zorder=3)
for yi,(lab,p,_) in zip(y,scen):
    ax2.text(p+1.2, yi, f"{p}%", va="center", fontsize=9.6, color=INK, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels([s[0] for s in scen], fontsize=8.8)
ax2.set_xlim(0,34)
ax2.set_title("12/17（周四）收盘情景概率", fontsize=11.5, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="x", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top","right"]: ax2.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
ax2.text(0.98, 0.03, "上涨概率 45%  |  下跌概率 55%", transform=ax2.transAxes, ha="right", va="bottom",
         fontsize=9.6, color=INK, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))
fig.text(0.055,0.022,"数据来源：腾讯财经日线（前复权）、AAStocks/公开新闻；概率为基于历史条件分布（同类反转日样本 n=36）与当前事件、量价、资金面校准的主观概率，非投资建议。", fontsize=7.6, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_forecast_1217.png", dpi=170, facecolor="white")
print("saved")
