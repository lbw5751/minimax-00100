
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
ma5=ma(5); ma10=ma(10)
s=rows[-13:]
UP="#D64541"; DN="#1E9E6E"; GRID="#E6E8EC"; INK="#1F2328"; MUT="#6B7280"

fig=plt.figure(figsize=(13.6,6.2), facecolor="white")
gs=fig.add_gridspec(1,2,width_ratios=[2.35,1.0],wspace=0.13,left=0.055,right=0.975,top=0.87,bottom=0.13)
ax=fig.add_subplot(gs[0,0])
x=[r["d"] for r in s]
for r in s:
    up=r["c"]>=r["o"]; col=UP if up else DN
    ax.vlines(r["d"], r["l"], r["h"], color=col, lw=1.25, zorder=2)
    ax.add_patch(Rectangle((mdates.date2num(r["d"])-0.31, min(r["o"],r["c"])), 0.62, max(abs(r["c"]-r["o"]),0.6),
                           facecolor=col, edgecolor=col, lw=0.6, zorder=3))
idx0=len(rows)-13
ax.plot(x, ma5[idx0:], color="#F0A202", lw=1.5, label="MA5 211.8", zorder=4)
ax.plot(x, ma10[idx0:], color="#3B82F6", lw=1.5, label="MA10 192.2", zorder=4)

# key levels
lv=[(240.0,"12/14 高 240","#B42318"),(227.2,"12/15 高 227.2","#B42318"),(221.2,"昨高 221.2","#B42318"),
    (211.8,"MA5 211.8","#166534"),(205.6,None,"#166534"),(204.0,"昨低 205.6 / 昨收 204.0","#166534")]
xr=x[-1]+dt.timedelta(days=2.35)
for y,lab,c in lv:
    ax.plot([x[0]-dt.timedelta(days=0.6), xr], [y,y], color=c, lw=0.7, ls=":", alpha=0.55, zorder=1)
    if lab:
        ax.text(xr+dt.timedelta(days=0.08), (204.8 if y==204.0 else y), lab, fontsize=7.6, color=c, va="center", ha="left")

# forecast box for 12/18
fd=dt.datetime(2026,12,18)
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 204), 0.84, 36, facecolor="#FFF4E5", edgecolor="#F0A202", lw=1.0, alpha=0.95, zorder=2))
ax.add_patch(Rectangle((mdates.date2num(fd)-0.42, 215), 0.84, 12, facecolor="#F59E0B", edgecolor="none", alpha=0.35, zorder=3))
ax.text(fd, 243, "12/18 预测\n基准 215–227", ha="center", va="bottom", fontsize=8.2, color="#92400E", fontweight="bold")
ax.text(fd, 201.5, "极端 193.7–240", ha="center", va="top", fontsize=7.4, color="#92400E")

ax.set_ylim(100, 268)
ax.set_xlim(x[0]-dt.timedelta(days=0.9), xr+dt.timedelta(days=1.9))
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
ax.set_ylabel("港元", fontsize=9, color=MUT)
ax.set_title("近 13 个交易日（12/01–12/17）：M4 行情 +93%，12/15 深调后两日反弹至 215.2", fontsize=12.5, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=8.4, frameon=False)
def ann(date, xy, xytext, text, color=INK, ha="center", fs=8.2):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=7)
ann("2026-12-03", (dt.datetime(2026,12,3),137), (dt.datetime(2026,12,1)+dt.timedelta(days=0.95),170), "12/3 M4发布\n+19.1%", ha="left")
ann("2026-12-11", (dt.datetime(2026,12,11),229.2), (dt.datetime(2026,12,8),247), "12/11 +22.1%\n收 227.6")
ann("2026-12-15", (dt.datetime(2026,12,15),192.2), (dt.datetime(2026,12,14)+dt.timedelta(days=0.2),155), "12/15 -11.95%\n低 192.2", color=DN, fs=8.0)
ann("2026-12-17", (dt.datetime(2026,12,17),221.2), (dt.datetime(2026,12,16)+dt.timedelta(days=0.15),256), "12/17 高 221.2\n收 215.2 +5.49%", color=UP, fs=8.0)

ax2=fig.add_subplot(gs[0,1])
scen=[("大涨 > +5%",30,UP),("小涨 0 ~ +5%",35,"#E8A3A1"),("小跌 0 ~ -5%",21,"#8FCFB6"),("大跌 -5% ~ -10%",9,"#3DAE84"),("重挫 < -10%",5,"#1E9E6E")]
y=list(range(len(scen)))[::-1]
ax2.barh(y,[s[1] for s in scen], height=0.58, color=[s[2] for s in scen], zorder=3)
for yi,(lab,p,_) in zip(y,scen):
    ax2.text(p+1.0, yi, f"{p}%", va="center", fontsize=9.6, color=INK, fontweight="bold")
ax2.set_yticks(y); ax2.set_yticklabels([s[0] for s in scen], fontsize=8.8)
ax2.set_xlim(0,40)
ax2.set_title("12/18（周五）收盘情景概率", fontsize=11.5, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="x", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top","right"]: ax2.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
ax2.text(0.98, 0.03, "上涨概率 65%  |  下跌概率 35%", transform=ax2.transAxes, ha="right", va="bottom",
         fontsize=9.6, color=INK, fontweight="bold", bbox=dict(boxstyle="round,pad=0.35", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))
fig.text(0.055,0.028,"数据：腾讯财经日线（前复权）、AAStocks、中国基金报、香港经济日报、智通财经等公开信息；截至 2026-12-18 08:15。", fontsize=7.6, color="#8A8F98")
fig.text(0.055,0.008,"美股 12/17 收盘：纳指 +4.14%、费半 +8.65%、英伟达 +11.75%；美光盘后 -5%；恒指夜期 22041（高水 168 点）。概率为主观估计，不构成投资建议。", fontsize=7.6, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_forecast_1218.png", dpi=170, facecolor="white")
print("saved")
