
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

INK="#1F2328"; MUT="#6B7280"; GRID="#E6E8EC"; UP="#D64541"; HOLD="#9CA3AF"; BLUE="#3B82F6"
price=189.8
targets=[
 ("法巴(BNP)",130,"持有",HOLD),
 ("摩根大通",200,"持有",HOLD),
 ("花旗",240,"买入/高风险",UP),
 ("摩根士丹利",300,"增持",UP),
 ("巴克莱",300,"买入",UP),
 ("美银",400,"买入",UP),
 ("瑞银",500,"买入",UP),
 ("杰富瑞",533,"买入",UP),
 ("高盛",760,"买入",UP),
 ("中金",786,"跑赢行业",UP),
]
fig=plt.figure(figsize=(13.2,5.9), facecolor="white")
gs=fig.add_gridspec(1,2,width_ratios=[1.55,1.0],wspace=0.28,left=0.075,right=0.975,top=0.86,bottom=0.14)
ax=fig.add_subplot(gs[0,0])
names=[t[0] for t in targets]; vals=[t[1] for t in targets]; cols=[t[3] for t in targets]
y=np.arange(len(targets))
ax.barh(y, vals, height=0.58, color=cols, alpha=0.85, zorder=3)
for yi,v,c in zip(y,vals,cols):
    up=(v/price-1)*100
    ax.text(v+12, yi, f"{v}港元  ({up:+.0f}%)", va="center", ha="left", fontsize=8.8, color=INK)
ax.axvline(price, color="#111827", lw=1.4, zorder=5)
ax.text(price-8, len(targets)-0.35, f"现价 {price}", color="#111827", fontsize=9, ha="right", va="bottom")
ax.axvline(450.05, color=BLUE, lw=1.1, ls="--", zorder=4)
ax.text(450.05+8, -0.85, "一致预期均值 450", color=BLUE, fontsize=8.6, ha="left", va="bottom")
ax.set_yticks(y); ax.set_yticklabels(names, fontsize=9.2)
ax.set_xlim(0,1010); ax.set_ylim(-1.0, len(targets)-0.2)
ax.set_xlabel("目标价（港元）", fontsize=9, color=MUT)
ax.set_title("卖方目标价：130 → 786 港元，相差 6 倍", fontsize=12.5, color=INK, loc="left", pad=12, fontweight="bold")
ax.grid(axis="x", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.5)

ax2=fig.add_subplot(gs[0,1])
peers=[("MiniMax\n(8月ARR 8亿$)",10.7,UP),("智谱\n(ARR 16亿$)",17.0,"#B8BEC8"),("Anthropic\n(ARR 470亿$)",34.0,"#B8BEC8"),("OpenAI\n(ARR 250亿$)",50.0,"#B8BEC8")]
x=np.arange(len(peers)); v=[p[1] for p in peers]; c=[p[2] for p in peers]
ax2.bar(x, v, width=0.56, color=c, zorder=3)
for xi,vi in zip(x,v):
    ax2.text(xi, vi+1.2, f"{vi:.1f}x", ha="center", va="bottom", fontsize=9.5, color=INK, fontweight="bold" if xi==0 else "normal")
ax2.scatter([0],[8.6], color="#111827", zorder=5, s=28)
ax2.annotate("若按管理层口径\nARR 10亿美元 → 8.6x", xy=(0,8.6), xytext=(0.15,25), fontsize=8, color=INK,
             arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8), ha="left",
             bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6))
ax2.set_xticks(x); ax2.set_xticklabels([p[0] for p in peers], fontsize=8.2)
ax2.set_ylim(0,60)
ax2.set_ylabel("市值 / ARR（倍）", fontsize=9, color=MUT)
ax2.set_title("P/ARR 横向对比：全球大模型里最低", fontsize=12.5, color=INK, loc="left", pad=12, fontweight="bold")
ax2.grid(axis="y", color=GRID, lw=0.7); ax2.set_axisbelow(True)
for sp in ["top","right"]: ax2.spines[sp].set_visible(False)
for sp in ["left","bottom"]: ax2.spines[sp].set_color("#C9CDD4")
ax2.tick_params(colors=MUT, labelsize=8.5)
fig.text(0.075,0.03,"注：目标价为公开报道口径（花旗12/7、大摩12/4、瑞银12/8、高盛12/5、中金、美银、杰富瑞等）；现价取 2026-12-16 10:17 快照 189.8 港元；一致预期均值来自 Investing.com（27位分析师）。P/ARR 为市值/ARR 粗略测算：MiniMax 市值约 86 亿美元，智谱约 272 亿美元。仅为公开信息整理，不构成投资建议。", fontsize=7.3, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_valuation.png", dpi=170, facecolor="white")
print("ok")
