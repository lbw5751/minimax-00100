# -*- coding: utf-8 -*-
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
f = fm.FontProperties(fname=fp)
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/.tmp_min1228.json'))['result']['data']
t = [r['m'][:5] for r in d]
p = [float(r['p']) for r in d]
avg = [float(r['avg_p']) for r in d]
v = [float(r['v'])/1e4 for r in d]
idx = list(range(len(p)))

fig = plt.figure(figsize=(13, 7.4), dpi=150)
fig.patch.set_facecolor("white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1], hspace=0.08, left=0.06, right=0.965, top=0.885, bottom=0.09)
ax = fig.add_subplot(gs[0]); ax2 = fig.add_subplot(gs[1], sharex=ax)

fig.text(0.06, 0.957, "MINIMAX-W（00100.HK）2026-12-28：冲高 269.6 仅 1 分钟，收 230.0（-11.13%）", fontproperties=f, fontsize=16.5, color="#111827")
fig.text(0.06, 0.925, "开 259.8 · 高 269.6（10:28）· 低 218.2（15:29）· 收 230.0 · 振幅 19.86% · 成交 97.90 亿 · 均价 246.10 · 换手 14.66%", fontproperties=f, fontsize=10.0, color="#6b7280")

ax.plot(idx, p, color="#1f4e9c", lw=1.7, label="分时价")
ax.plot(idx, avg, color="#c2701c", lw=1.2, label="分时均价")
for lvl, lab, c, ls in [(268.0, "7月配股价 268", "#b42318", ":"), (256.4, "前高 256.4（失守）", "#6b7280", ":"),
                        (249.2, "缺口上沿 249.2（失守）", "#6b7280", ":"), (241.0, "缺口下沿 241.0（失守）", "#6b7280", ":")]:
    ax.axhline(lvl, color=c, lw=1, ls=ls, alpha=0.85)

hi_i = p.index(max(p)); lo_i = p.index(min(p))
ax.scatter([hi_i], [p[hi_i]], color="#059669", zorder=5, s=34)
ax.annotate("10:28 高 269.4（日高 269.6）\n仅 1 分钟站上 268，随后掉头", xy=(hi_i, p[hi_i]), xytext=(hi_i-18, 275.5),
            fontproperties=f, fontsize=8.8, color="#065f46",
            arrowprops=dict(arrowstyle="->", color="#059669", lw=1.2))
ax.scatter([lo_i], [p[lo_i]], color="#dc2626", zorder=5, s=34)
ax.annotate("15:29 低 218.2（-15.7%）\n15:15–15:45 放量 704 万股", xy=(lo_i, p[lo_i]), xytext=(lo_i-125, 209),
            fontproperties=f, fontsize=8.8, color="#991b1b",
            arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2))

ax.set_ylim(200, 286)
ax.set_xlim(-1, len(p)+26)
ax.set_ylabel("港元", fontproperties=f, fontsize=9.5, color="#374151", labelpad=8)
ax.grid(color="#eef0f3", lw=0.9)
ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#d1d5db"); ax.spines["left"].set_color("#d1d5db")
ax.tick_params(axis="y", labelsize=8.5, colors="#6b7280")
leg = ax.legend(prop=f, fontsize=9, frameon=False, loc="lower left", ncol=2)
for x in leg.get_texts(): x.set_color("#374151")

for lvl, lab, c in [(268.0, "7月配股价 268", "#b42318"), (256.4, "前高 256.4", "#6b7280"),
                    (249.2, "缺口上沿 249.2", "#6b7280"), (241.0, "缺口下沿 241.0", "#6b7280"),
                    (230.0, "收 230.0（-11.13%）", "#1f4e9c"), (225.2, "MA10 225.2", "#6d28d9")]:
    ax.text(len(p)+2, lvl + 0.9, lab, ha="left", va="bottom", fontproperties=f, fontsize=8.4, color=c)

cols = []
prev = 258.8
for i in range(len(p)):
    cols.append("#2f6fb0" if p[i] >= prev else "#c0504d")
    prev = p[i]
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

fig.text(0.06, 0.02, "来源：新浪分时、腾讯行情（2026-12-28 收盘）；半日沽空 4.20 亿 / 8.73%（截至 12:25，全日未获取到）；恒指 -1.38%、恒生科技 -3.48%、智谱 -19.32%。", fontproperties=f, fontsize=8, color="#9ca3af")
fig.savefig("/workspace/mmx/minimax_intraday_1228.png", facecolor="white")
print("saved")
