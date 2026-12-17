
import json, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm
import numpy as np

# font
for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

def load(fn, key):
    d=json.load(open(fn)); node=d["data"][key]; arr=node.get("qfqday") or node.get("day")
    return [{"date":r[0],"open":float(r[1]),"close":float(r[2]),"high":float(r[3]),"low":float(r[4]),"vol":float(r[5]),"amount":float(r[8]) if len(r)>8 and r[8] else None} for r in arr]

s=load("k00100.json","hk00100"); h=load("khstech.json","hkHSTECH"); hsi=load("khsi.json","hkHSI")
s=[r for r in s if r["date"]>="2026-09-01"]
for r in s: r["d"]=dt.datetime.strptime(r["date"],"%Y-%m-%d")
closes=[r["close"] for r in s]

# RSI14
def rsi(vals,n=14):
    gains=[];losses=[]
    for i in range(1,len(vals)):
        c=vals[i]-vals[i-1]; gains.append(max(c,0)); losses.append(max(-c,0))
    ag=sum(gains[:n])/n; al=sum(losses[:n])/n
    for i in range(n,len(gains)):
        ag=(ag*(n-1)+gains[i])/n; al=(al*(n-1)+losses[i])/n
    return 100 if al==0 else 100-100/(1+ag/al)
print("RSI14 close:", round(rsi(closes),1))

UP="#D64541"; DN="#1E9E6E"; GRID="#E6E8EC"; INK="#1F2328"; MUT="#6B7280"
fig=plt.figure(figsize=(13.2,8.6), facecolor="white")
gs=fig.add_gridspec(3,2, width_ratios=[3.25,1.0], height_ratios=[2.75,0.85,1.25],
                    left=0.055,right=0.985,top=0.905,bottom=0.075,hspace=0.16,wspace=0.10)

# ---------- price ----------
ax=fig.add_subplot(gs[0,0])
x=[r["d"] for r in s]
for i,r in enumerate(s):
    up = r["close"]>=r["open"]
    col = UP if up else DN
    ax.vlines(r["d"], r["low"], r["high"], color=col, linewidth=0.9, zorder=2)
    body_low=min(r["open"],r["close"]); body_h=abs(r["close"]-r["open"])
    ax.add_patch(Rectangle((mdates.date2num(r["d"])-0.33, body_low), 0.66, max(body_h,0.4),
                           facecolor=col if up else col, edgecolor=col, linewidth=0.5, zorder=3))
def ma(vals,n):
    out=[None]*len(vals)
    for i in range(n-1,len(vals)):
        out[i]=sum(vals[i-n+1:i+1])/n
    return out
for n,c in [(10,"#F0A202"),(20,"#3B82F6"),(50,"#8B5CF6")]:
    m=ma(closes,n)
    ax.plot(x, m, color=c, linewidth=1.15, label=f"MA{n} {m[-1]:.1f}", zorder=4)
ax.axhline(165, color="#9CA3AF", linestyle="--", linewidth=0.9, zorder=1)
ax.text(x[0], 168.5, "IPO发行价 165", color="#6B7280", fontsize=8.5, va="bottom")
ax.set_ylabel("港元", fontsize=9, color=MUT)
ax.set_title("MINIMAX-W (00100.HK) 日K与成交量｜2026-09-01 至 2026-12-15 收盘", fontsize=13.5, color=INK, loc="left", pad=12, fontweight="bold")
ax.grid(axis="y", color=GRID, linewidth=0.7); ax.set_axisbelow(True)
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.5)
ax.set_xlim(x[0]-dt.timedelta(days=2), x[-1]+dt.timedelta(days=2))
ax.set_ylim(60, 345)
ax.legend(loc="upper right", fontsize=8.5, frameon=False, ncol=3, bbox_to_anchor=(1.0, 1.02))
# annotations
def ann(datestr, xy, xytext, text, color=INK, ha="center", fs=8.6):
    d=dt.datetime.strptime(datestr,"%Y-%m-%d")
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.95), zorder=7)
ann("2026-11-25", (dt.datetime(2026,11,25), 86.8), (dt.datetime(2026,10,20), 92), "11/25 低 86.8\n(距3月高点 1330 回撤 93.5%)", ha="center", color=DN)
ann("2026-12-03", (dt.datetime(2026,12,3), 137.3), (dt.datetime(2026,11,5), 120), "12/3 M4发布 +19.1%", fs=8.6)
ann("2026-12-11", (dt.datetime(2026,12,11), 229.2), (dt.datetime(2026,12,1), 265), "12/11 MIM内测 +22.1%\n成交 114亿", fs=8.6)
ann("2026-12-14", (dt.datetime(2026,12,14), 240.0), (dt.datetime(2026,12,14), 300), "12/14 高 240.0", fs=8.6, ha="right")
ax.annotate("12/15 -11.95% 收 193.0", xy=(dt.datetime(2026,12,15),193), xytext=(dt.datetime(2026,12,15)-dt.timedelta(days=16), 42),
            fontsize=9.2, color="white", fontweight="bold", ha="center",
            bbox=dict(boxstyle="round,pad=0.35", fc=DN, ec="none"), zorder=8,
            arrowprops=dict(arrowstyle="-", color=DN, lw=0.9))
# collapse the annotation above into within-axis coordinates? move it inside axis:
ax.texts[-1].remove()
ax.annotate("12/15 -11.95%\n收 193.0", xy=(dt.datetime(2026,12,15),192.2), xytext=(dt.datetime(2026,11,20), 200),
            fontsize=8.8, color="white", fontweight="bold", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.32", fc=DN, ec="none"), zorder=8,
            arrowprops=dict(arrowstyle="-", color=DN, lw=0.9))

# ---------- volume ----------
axv=fig.add_subplot(gs[1,0], sharex=ax)
vols=[r["vol"]/1e6 for r in s]
axv.bar(x, vols, width=0.66, color=[UP if r["close"]>=r["open"] else DN for r in s], alpha=0.75)
avg20=ma(vols,20)
axv.plot(x, avg20, color="#6B7280", linewidth=1.0, label="20日均量")
axv.set_ylabel("百万股", fontsize=8.5, color=MUT)
axv.grid(axis="y", color=GRID, linewidth=0.7); axv.set_axisbelow(True)
for sp in ["top","right"]: axv.spines[sp].set_visible(False)
for sp in ["left","bottom"]: axv.spines[sp].set_color("#C9CDD4")
axv.tick_params(colors=MUT, labelsize=8.5)
axv.set_ylim(0, 92)
axv.legend(loc="upper left", fontsize=8, frameon=False)
axv.annotate("84.3M (换手31%)", xy=(dt.datetime(2026,12,4),84.3), xytext=(dt.datetime(2026,10,15),70), fontsize=8, color=INK,
             arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.7), ha="center")
axv.annotate("37.7M", xy=(dt.datetime(2026,12,15),37.7), xytext=(dt.datetime(2026,12,15)-dt.timedelta(days=14),58),
             fontsize=8.2, color=INK, arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.7), ha="center")
axv.tick_params(labelbottom=False)
ax.tick_params(labelbottom=False)

# ---------- relative performance ----------
axr=fig.add_subplot(gs[2,0])
def rel(a):
    base=[r for r in a if r["date"]=="2026-11-25"][0]["close"]
    return [(r["date"], (r["close"]/base-1)*100) for r in a if r["date"]>="2026-11-25"]
for a,label,col,lw in [(s,"MINIMAX-W","#D64541",1.8),(h,"恒生科技","#3B82F6",1.2),(hsi,"恒生指数","#9CA3AF",1.2)]:
    rr=rel(a); xx=[dt.datetime.strptime(d,"%Y-%m-%d") for d,_ in rr]; yy=[v for _,v in rr]
    axr.plot(xx,yy,color=col,linewidth=lw,label=f"{label} {yy[-1]:+.0f}%")
    axr.scatter([xx[-1]],[yy[-1]],s=14,color=col,zorder=5)
axr.axhline(0,color="#C9CDD4",linewidth=0.8)
axr.set_title("自 11/25 收盘以来相对表现（%）", fontsize=10, color=INK, loc="left", pad=5)
axr.grid(axis="y", color=GRID, linewidth=0.7); axr.set_axisbelow(True)
for sp in ["top","right"]: axr.spines[sp].set_visible(False)
for sp in ["left","bottom"]: axr.spines[sp].set_color("#C9CDD4")
axr.tick_params(colors=MUT, labelsize=8.5)
axr.legend(loc="upper left", fontsize=8, frameon=False)
axr.xaxis.set_major_locator(mdates.DayLocator(interval=5))
axr.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))

# ---------- right top: period returns ----------
axb=fig.add_subplot(gs[0:2,1])
labels=["1日","5日","10日","20日","60日"]
def perf(a,n):
    return (a[-1]["close"]/a[-1-n]["close"]-1)*100
pv=[perf(s,n) for n in [1,5,10,20,60]]
hv=[perf(h,n) for n in [1,5,10,20,60]]
y=np.arange(len(labels))[::-1]
axb.barh(y+0.19, pv, height=0.36, color=["#D64541" if v>=0 else "#1E9E6E" for v in pv], label="MINIMAX-W")
axb.barh(y-0.19, hv, height=0.36, color="#9CA3AF", label="恒生科技")
for yy,v in zip(y+0.19,pv):
    axb.text(v+(2.5 if v>=0 else -2.5), yy, f"{v:+.1f}%", va="center", ha="left" if v>=0 else "right", fontsize=8, color=INK)
for yy,v in zip(y-0.19,hv):
    axb.text(v+(2.5 if v>=0 else -2.5), yy, f"{v:+.1f}%", va="center", ha="left" if v>=0 else "right", fontsize=7.6, color=MUT)
axb.axvline(0,color="#6B7280",linewidth=0.8)
axb.set_yticks(y); axb.set_yticklabels(labels, fontsize=9)
axb.set_xlim(-40,105)
axb.set_title("阶段涨跌幅：个股 vs 恒生科技", fontsize=10, color=INK, loc="left", pad=8)
for sp in ["top","right"]: axb.spines[sp].set_visible(False)
for sp in ["left","bottom"]: axb.spines[sp].set_color("#C9CDD4")
axb.tick_params(colors=MUT, labelsize=8)
axb.grid(axis="x", color=GRID, linewidth=0.7); axb.set_axisbelow(True)
axb.legend(loc="lower right", fontsize=7.6, frameon=False)

# ---------- right bottom: key stats ----------
axk=fig.add_subplot(gs[2,1]); axk.axis("off")
txt=("收盘 193.00 港元  -11.95%\n"
     "成交额 79.0 亿  换手 13.87%\n"
     "总市值 680.3 亿港元\n"
     "52周区间 86.8 – 1,330.0\n"
     "距3月高点 -85.5%  |  较IPO +17.0%\n"
     "较11/25低点 +122.4%\n"
     "MA10 174.6  MA20 140.4  MA50 162.9\n"
     "RSI14 59.2  20日年化波动率 165%\n"
     "12/15 沽空 6.90 亿 (比率 8.73%)\n"
     "南向 12/15 净买入 3.13 亿")
axk.text(0.02,0.97,txt, transform=axk.transAxes, va="top", ha="left", fontsize=8.3,
         color=INK, linespacing=1.65,
         bbox=dict(boxstyle="round,pad=0.55", fc="#F7F8FA", ec="#E5E7EB", lw=0.8))
fig.text(0.055,0.018,"数据来源：腾讯财经日线接口（前复权）、AAStocks 沽空数据、证券时报/财联社、公开新闻；截至 2026-12-15 收盘。仅为公开信息整理，不构成投资建议。", fontsize=7.6, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_00100_recent.png", dpi=170, facecolor="white")
print("saved")
