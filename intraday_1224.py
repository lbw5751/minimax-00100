# -*- coding: utf-8 -*-
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
f = fm.FontProperties(fname=fp)
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/.tmp_min1224.json'))['result']['data']
t = [r['m'][:5] for r in d]
p = [float(r['p']) for r in d]
avg = [float(r['avg_p']) for r in d]
v = [float(r['v'])/1e4 for r in d]
idx = list(range(len(p)))

fig = plt.figure(figsize=(13, 7.2), dpi=150)
fig.patch.set_facecolor("white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.1, 1], hspace=0.08, left=0.06, right=0.965, top=0.88, bottom=0.09)
ax = fig.add_subplot(gs[0]); ax2 = fig.add_subplot(gs[1], sharex=ax)

fig.text(0.06, 0.955, "MINIMAX-W（00100.HK）2026-12-24 半日市：缩量突破 256.4，收 258.8（+7.39%）", fontproperties=f, fontsize=16.5, color="#111827")
fig.text(0.06, 0.922, "开 254.0（+5.4%，高开未回补）· 高 263.8（11:28）· 低 249.2（10:01）· 收 258.8 · 振幅 6.06% · 成交 44.61 亿 · 均价 256.88", fontproperties=f, fontsize=10.2, color="#6b7280")

ax.plot(idx, p, color="#1f4e9c", lw=1.7, label="分时价")
ax.plot(idx, avg, color="#c2701c", lw=1.2, label="分时均价")
ax.axhline(241.0, color="#9ca3af", lw=1, ls="--")
ax.axhline(256.4, color="#9ca3af", lw=1, ls=":")
ax.axhline(268.0, color="#b42318", lw=1, ls=":")
ax.axhline(249.2, color="#059669", lw=1, ls=":")

lo_i = p.index(min(p)); hi_i = p.index(max(p))
ax.scatter([lo_i], [p[lo_i]], color="#dc2626", zorder=5, s=34)
ax.annotate("10:01 低 249.2（+3.4%）\n缺口 241–249 未回补", xy=(lo_i, p[lo_i]), xytext=(lo_i+10, 239.5),
            fontproperties=f, fontsize=9, color="#991b1b",
            arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.2))
ax.scatter([hi_i], [p[hi_i]], color="#059669", zorder=5, s=34)
ax.annotate("11:28 高 263.8（+9.5%）", xy=(hi_i, p[hi_i]), xytext=(hi_i-52, 270.5),
            fontproperties=f, fontsize=9, color="#065f46",
            arrowprops=dict(arrowstyle="->", color="#059669", lw=1.2))

ax.set_ylim(234, 281)
ax.set_xlim(-1, len(p)+26)
ax.set_ylabel("港元", fontproperties=f, fontsize=9.5, color="#374151", labelpad=8)
ax.grid(color="#eef0f3", lw=0.9)
ax.set_axisbelow(True)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#d1d5db"); ax.spines["left"].set_color("#d1d5db")
ax.tick_params(axis="y", labelsize=8.5, colors="#6b7280")
leg = ax.legend(prop=f, fontsize=9, frameon=False, loc="upper left", ncol=2)
for x in leg.get_texts(): x.set_color("#374151")

for lvl, lab, col in [(268.0, "7月配股价 268", "#b42318"),
                      (256.4, "前高 256.4（转支撑）", "#6b7280"), (249.2, "今日低 249.2", "#6b7280"),
                      (241.0, "昨收 241.0 · 缺口下沿", "#6b7280")]:
    ax.text(len(p)+2, lvl + 0.8, lab, ha="left", va="bottom", fontproperties=f, fontsize=8.4, color=col)

cols = []
prev = 241.0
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
ticks = [i for i, x in enumerate(t) if x in ("09:30", "09:45", "10:00", "10:15", "10:30", "10:45", "11:00", "11:15", "11:30", "11:45", "12:00")]
ax2.set_xticks(ticks)
ax2.set_xticklabels([t[i] for i in ticks], fontproperties=f, fontsize=8.2)
ax.tick_params(labelbottom=False)

fig.text(0.06, 0.02, "来源：新浪分时、腾讯行情（2026-12-24 半日市收盘）；竞价前开盘 37.27 万股未计入分时。全市场南向半日净买入超 6 亿港元；半日沽空 4.07 亿 / 9.12%。", fontproperties=f, fontsize=8, color="#9ca3af")
fig.savefig("/workspace/mmx/minimax_intraday_1224.png", facecolor="white")
print("saved")
