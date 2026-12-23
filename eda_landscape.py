# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font = fm.FontProperties(fname=fp)
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(13.2, 9.4), dpi=150)
fig.patch.set_facecolor("#f7f8fa")
gs = fig.add_gridspec(2, 1, height_ratios=[2.05, 1.0], hspace=0.22,
                      left=0.055, right=0.965, top=0.895, bottom=0.055)

fig.text(0.055, 0.955, "国产 EDA 四家（+国创中心）在 MiniMax 合作中的分工与自身定位", fontproperties=font,
         fontsize=19, color="#111827", weight="bold")
fig.text(0.055, 0.922, "2026-12-22 战略合作披露口径 · 位置按芯片设计链条定性梳理，非精确市场份额", fontproperties=font,
         fontsize=10.5, color="#6b7280")

# ---------------- Panel A: chain map ----------------
ax = fig.add_subplot(gs[0])
ax.set_facecolor("#f7f8fa")
cats = ["器件建模\n工艺/PDK", "电路仿真\nSPICE", "模拟全流程", "数字前端\nRTL/综合", "布局布线\nP&R", "时序/功耗\n签核", "先进封装/\n系统级 SI·PI"]
n = len(cats)
ax.set_xlim(-2.75, n - 0.38)
ax.set_ylim(-0.75, 4.05)

for i, c in enumerate(cats):
    ax.add_patch(FancyBboxPatch((i - 0.48, 3.42), 0.96, 0.52,
                 boxstyle="round,pad=0,rounding_size=0.06", fc="#e5e7eb", ec="none", zorder=1))
    ax.text(i, 3.68, c, ha="center", va="center", fontproperties=font, fontsize=8.8, color="#374151", linespacing=1.25)
    ax.plot([i, i], [-0.55, 3.38], color="#e5e7eb", lw=1, ls=(0, (2, 3)), zorder=0)
ax.plot([-0.80, -0.80], [-0.55, 3.98], color="#d1d5db", lw=1.2, zorder=1)

rows = [
    ("华大九天\n301269.SZ", 3, "模拟全流程 · FPD EDA", "#1f4e9c"),
    ("概伦电子\n688206.SH", 2, "器件建模 · 高精度仿真", "#c2701c"),
    ("鸿芯微纳\n未上市", 1, "数字后端实现", "#1f7a4d"),
    ("芯和半导体\n拟上市（辅导已完成）", 0, "先进封装 · 系统仿真", "#7b3fa0"),
]

def block(y, x0, x1, color, text, style="solid"):
    if style == "solid":
        fc, ec, ls, tc, alpha = color, color, "-", "#ffffff", 0.92
    else:
        fc, ec, ls, tc, alpha = "none", color, (0, (3, 2)), color, 1.0
    ax.add_patch(FancyBboxPatch((x0 - 0.44, y - 0.24), (x1 - x0) + 0.88, 0.48,
                 boxstyle="round,pad=0,rounding_size=0.09", fc=fc, ec=ec, ls=ls, lw=1.6, alpha=alpha, zorder=2))
    ax.text((x0 + x1) / 2, y, text, ha="center", va="center", fontproperties=font,
            fontsize=9.2, color=tc, zorder=3)

for name, y, sub, color in rows:
    ax.text(-2.62, y + 0.13, name, ha="left", va="center", fontproperties=font, fontsize=10.6, color="#111827", linespacing=1.3)
    ax.text(-2.62, y - 0.27, sub, ha="left", va="center", fontproperties=font, fontsize=8.3, color=color)

block(3, 1, 2, "#1f4e9c", "ALPS 仿真 · 模拟全流程（国内唯一）")
block(3, 3, 5, "#1f4e9c", "数字全流程（在补齐：1.49 亿入股芯行纪）")
block(2, 0, 1, "#c2701c", "器件建模 · NanoSpice 仿真")
block(2, 4, 4, "#c2701c", "", "dashed")
ax.text(1.72, 2.0, "虚线：经临科芯伦持股鸿芯微纳 46.55%", ha="left", va="center",
        fontproperties=font, fontsize=8.2, color="#8a6a3a")
# 概伦 row: 制造类 note placed left bottom
ax.text(-0.44, 1.53, "另有制造类 EDA（DFY / 器件测试系统）与 IP 授权（锐成芯微，2026-07 并表）", ha="left", va="center",
        fontproperties=font, fontsize=8.2, color="#8a6a3a")

block(1, 3, 5, "#1f7a4d", "逻辑综合 → 布局布线 → 时序/功耗签核（数字后端全链）")
block(0, 6, 6, "#7b3fa0", "Xpeedic 平台")
ax.text(5.42, 0.46, "封装库/原理图库建库 → 先进封装布局布线 → SI/PI/PDN/散热 → 多物理场仿真", ha="right", va="center",
        fontproperties=font, fontsize=8.3, color="#6b3a8a")
ax.text(6.0, -0.36, "延伸至 PCB / 整机", ha="center", va="center", fontproperties=font, fontsize=8.2, color="#9ca3af")

for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks([]); ax.set_yticks([])

# ---------------- Panel B: scale ----------------
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor("#f7f8fa")
names = ["华大九天", "概伦电子", "鸿芯微纳", "芯和半导体"]
v25 = [13.25, 4.84, 0, 0]
v26 = [9.60, 4.18, 0, 0]
import numpy as np
x = np.arange(4)
b1 = ax2.bar(x - 0.19, v25, width=0.36, color="#9db7dc", label="2025 全年营收")
b2 = ax2.bar(x + 0.19, v26, width=0.36, color="#1f4e9c", label="2026 前三季营收")
for rect, v in list(zip(b1, v25)) + list(zip(b2, v26)):
    if v > 0:
        ax2.text(rect.get_x() + rect.get_width() / 2, v + 0.28, f"{v:.2f}", ha="center", va="bottom",
                 fontproperties=font, fontsize=9.4, color="#1f2937")
ax2.set_xticks(x)
ax2.set_xticklabels(names, fontproperties=font, fontsize=10.2, color="#111827")
ax2.set_xlim(-0.55, 3.55)
ax2.set_ylim(0, 19.2)
ax2.set_ylabel("营业收入（亿元）", fontproperties=font, fontsize=9.8, color="#374151")
ax2.tick_params(axis="y", labelsize=8.5, colors="#6b7280")
ax2.grid(axis="y", color="#e5e7eb", lw=0.9)
ax2.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax2.spines[s].set_visible(False)
ax2.spines["bottom"].set_color("#d1d5db")
leg = ax2.legend(prop=font, fontsize=9, frameon=False, loc="upper right", ncol=2)
for t in leg.get_texts():
    t.set_color("#374151")

ax2.text(2, 2.6, "估值约 34 亿元（按股权交易对价推算）\n营收 / 利润 / 客户未公开获取", ha="center", va="bottom", fontproperties=font,
         fontsize=8.8, color="#4b5563", linespacing=1.5)
ax2.text(3, 2.6, "IPO 辅导 2025-12 完成（中信证券）\n营收 / 申报进度未公开获取", ha="center", va="bottom", fontproperties=font,
         fontsize=8.8, color="#4b5563", linespacing=1.5)
ax2.text(0, 16.4, "总市值 541 亿（12/22）", ha="center", va="bottom", fontproperties=font, fontsize=8.8, color="#1f4e9c")
ax2.text(1, 8.0, "总市值 151 亿（12/22）", ha="center", va="bottom", fontproperties=font, fontsize=8.8, color="#1f4e9c")

fig.text(0.055, 0.012, "来源：各公司 2025 年报 / 2026 三季报、腾讯行情（2026-12-22 收盘）、概伦电子公告与临科芯伦交易对价推算、公开报道。", fontproperties=font, fontsize=8.0, color="#9ca3af")
fig.savefig("/workspace/mmx/eda_landscape_1222.png", facecolor=fig.get_facecolor())
print("ok")
