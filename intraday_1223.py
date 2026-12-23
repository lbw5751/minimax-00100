# -*- coding: utf-8 -*-
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
f = fm.FontProperties(fname=fp)
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/.tmp_min1223.json'))['result']['data']
t = [r['m'][:5] for r in d]
p = [float(r['p']) for r in d]
avg = [float(r['avg_p']) for r in d]
v = [float(r['v'])/1e4 for r in d]
idx = list(range(len(p)))

fig = plt.figure(figsize=(13, 7.2), dpi=150)
fig.patch.set_facecolor("white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1], hspace=0.08, left=0.06, right=0.965, top=0.88, bottom=0.09)
ax = fig.add_subplot(gs[0]); ax2 = fig.add_subplot(gs[1], sharex=ax)

fig.text(0.06, 0.955, "MINIMAX-W（00100.HK）2026-12-23 分时：早盘杀到 MA10 后 V 型反转，收涨 6.35%", fontproperties=f, fontsize=16.5, color="#111827")
fig.text(0.06, 0.922, "开 231.4 · 高 247.2（15:33）· 低 211.2（10:02）· 收 241.0 · 振幅 15.89% · 成交 89.87 亿 · 均价 228.64", fontproperties=f, fontsize=10.5, color="#6b7280")

ax.plot(idx, p, color="#1f4e9c", lw=1.7, label="分时价")
ax.plot(idx, avg, color="#c2701c", lw=1.2, label="分时均价")
ax.axhline(226.6, color="#9ca3af", lw=1, ls="--")
for lvl, lab, col in [(229.84, "MA5 229.8", "#6d28d9"), (217.94, "MA10 217.9", "#6d28d9")]:
    ax.axhline(lvl, color=col, lw=1, ls=":", alpha=0.8)

lo_i = p.index(min(p)); hi_i = p.index(max(p))
ax.scatter([lo_i], [p[lo_i]], color="#dc2626", zorder=5, s=34)
ax.annotate("10:02 低 211.2（-6.8%）\n触及前一日 MA10 211.5", xy=(lo_i, p[lo_i]), xytext=(lo_i+16, 200.5),
            fontproperties=f, fontsize=9, color="#991b1b",
            arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2))
ax.scatter([hi_i], [p[hi_i]], color="#059669", zorder=5, s=34)
ax.annotate("15:33 高 247.2（+9.1%）", xy=(hi_i, p[hi_i]), xytext=(hi_i-48, 254.5),
            fontproperties=f, fontsize=9, color="#065f46",
            arrowprops=dict(arrowstyle="->", color="#059669", lw=1.2))
ax.scatter([len(p)-2], [p[-2]], color="#1f4e9c", zorder=5, s=30)
ax.text(len(p)-72, 206.5, "收盘 241.0（+6.35%）；16:08 收市竞价 37.17 万股 @241", fontproperties=f,
        fontsize=9, color="#1e3a8a")

ax.set_ylim(198, 262)
ax.set_xlim(-1, len(p)+26)
ax.set_ylabel("港元", fontproperties=f, fontsize=9.5, color="#374151")
ax.grid(color="#eef0f3", lw=0.9)
ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#d1d5db"); ax.spines["left"].set_color("#d1d5db")
ax.tick_params(axis="y", labelsize=8.5, colors="#6b7280")
leg = ax.legend(prop=f, fontsize=9, frameon=False, loc="upper left", ncol=2)
for x in leg.get_texts(): x.set_color("#374151")

# right-side level labels
for lvl, lab, col in [(226.6, "昨收 226.6", "#6b7280"), (229.84, "MA5 229.8", "#6d28d9"), (217.94, "MA10 217.9", "#6d28d9")]:
    ax.text(len(p)+2, lvl, lab, ha="left", va="center", fontproperties=f, fontsize=8.6, color=col)

cols = []
for i in range(len(p)):
    prev = p[i-1] if i > 0 else 226.6
    cols.append("#2f6fb0" if p[i] >= prev else "#c0504d")
ax2.bar(idx, v, color=cols, width=0.9)
ax2.set_ylabel("成交量（万股）", fontproperties=f, fontsize=9, color="#374151")
ax2.grid(axis="y", color="#eef0f3", lw=0.9)
ax2.set_axisbelow(True)
for sp in ("top", "right"):
    ax2.spines[sp].set_visible(False)
ax2.spines["bottom"].set_color("#d1d5db"); ax2.spines["left"].set_color("#d1d5db")
ax2.tick_params(labelsize=8.2, colors="#6b7280")
ticks = [i for i, x in enumerate(t) if x in ("09:30", "10:00", "10:30", "11:00", "11:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "16:00")]
ax2.set_xticks(ticks)
ax2.set_xticklabels([t[i] for i in ticks], fontproperties=f, fontsize=8.2)
ax.tick_params(labelbottom=False)

fig.text(0.06, 0.02, "来源：新浪分时、腾讯行情（2026-12-23 收盘）；均线为前复权日线计算。南向全天净卖出 22.24 亿港元，半日沽空 5.62 亿 / 11.16%（截至 12:25）。", fontproperties=f, fontsize=8, color="#9ca3af")
fig.savefig("/workspace/mmx/minimax_intraday_1223.png", facecolor="white")
print("saved")
