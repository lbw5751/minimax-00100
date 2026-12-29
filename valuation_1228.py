# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
f = fm.FontProperties(fname=fp)
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(13.4, 6.2), facecolor="white")
gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.22, left=0.105, right=0.965, top=0.80, bottom=0.155)

fig.text(0.055, 0.945, "如果 DeepSeek 值 2,500 亿美元，MINIMAX 能修复到哪？", fontproperties=f, fontsize=17, color="#111827")
fig.text(0.055, 0.892, "关键差异：DeepSeek 的估值不是收入倍数定价——其 ARR 约 5 亿美元，估值却是 MINIMAX 的 9 倍（按传闻目标 24 倍）", fontproperties=f, fontsize=10.0, color="#6b7280")

# ---------- Left: market cap vs ARR ----------
ax = fig.add_subplot(gs[0])
names = ["DeepSeek\n传闻目标", "DeepSeek\n最新投后", "智谱 02513\n12/28 收盘", "MINIMAX 00100\n12/28 收盘"]
caps = [2500, 921, 237.5, 104.0]
arr = ["ARR 约 5 亿美元 · 约 500x", "ARR 约 5 亿美元 · 约 184x", "ARR 28–29 亿美元（专家口径）· 约 8x", "ARR > 8 亿美元 · 约 13x"]
colors = ["#b42318", "#d97757", "#7b3fa0", "#1f4e9c"]
y = [3, 2, 1, 0]
ax.barh(y, caps, height=0.58, color=colors, zorder=3)
for yi, c, a in zip(y, caps, arr):
    ax.text(c + 40, yi + 0.04, f"{c:,.0f} 亿美元", va="center", fontproperties=f, fontsize=9.4, color="#111827", weight="bold")
    ax.text(c + 40, yi - 0.16, a, va="center", fontproperties=f, fontsize=7.8, color="#6b7280")
ax.set_yticks(y); ax.set_yticklabels(names, fontproperties=f, fontsize=8.8, color="#111827")
ax.set_xlim(0, 3450)
ax.set_xlabel("市值 / 估值（亿美元）", fontproperties=f, fontsize=9.4, color="#374151")
ax.set_title("市值体量对比", fontproperties=f, fontsize=12, color="#111827", loc="left", pad=12)
ax.grid(axis="x", color="#eef0f3", lw=0.9); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
for sp in ("left", "bottom"): ax.spines[sp].set_color("#d1d5db")
ax.tick_params(labelsize=8.5, colors="#6b7280")

# ---------- Right: MINIMAX scenario ----------
ax2 = fig.add_subplot(gs[1])
ps = [12, 15, 20.8, 25, 30, 40]
px = [round(p*5*7.8/3.5248, 1) for p in ps]
labels = ["12x", "15x", "当前\n20.8x", "25x", "30x", "40x"]
cols = ["#3DAE84", "#8FCFB6", "#F0A202", "#E8A3A1", "#D64541", "#B42318"]
x = range(len(ps))
ax2.bar(x, px, color=cols, width=0.62, zorder=3)
for i, v in enumerate(px):
    ax2.text(i, v + 7, f"{v:.0f}", ha="center", fontproperties=f, fontsize=9.2, color="#111827", weight="bold")
ax2.axhline(230, color="#1f4e9c", lw=1.2, ls="--")
ax2.text(-0.42, 240, "现价 230", ha="left", fontproperties=f, fontsize=8.6, color="#1f4e9c")
ax2.set_xticks(list(x)); ax2.set_xticklabels(labels, fontproperties=f, fontsize=8.6)
ax2.set_ylim(0, 520)
ax2.set_ylabel("对应股价（港元）", fontproperties=f, fontsize=9.4, color="#374151")
ax2.set_title("MINIMAX 情景：按 2026E 收入 5 亿美元 × PS", fontproperties=f, fontsize=11.4, color="#111827", loc="left", pad=12)
ax2.grid(axis="y", color="#eef0f3", lw=0.9); ax2.set_axisbelow(True)
for sp in ("top", "right"): ax2.spines[sp].set_visible(False)
for sp in ("left", "bottom"): ax2.spines[sp].set_color("#d1d5db")
ax2.tick_params(labelsize=8.5, colors="#6b7280")

fig.text(0.055, 0.055, "注：DeepSeek 估值为媒体报道口径（6,155 亿元为 10/11 月第二轮投后；1.67 万亿元为传闻目标，公司未回应、未股改、未辅导备案）；ARR 为 2026 年 6–8 月公开报道/券商口径（研客、国泰海通），非审计数据。", fontproperties=f, fontsize=7.6, color="#8a8f98")
fig.text(0.055, 0.022, "MINIMAX 2026E 收入 5 亿美元、2027E 14.6 亿美元来自国泰海通 9 月研报；当前 811 亿港元市值对应约 20.8x 2026E PS。汇率：1 美元 = 7.8 港元。以上为情景测算，不构成投资建议。", fontproperties=f, fontsize=7.6, color="#8a8f98")
fig.savefig("/workspace/mmx/minimax_valuation_1228.png", dpi=170, facecolor="white")
print("saved")
