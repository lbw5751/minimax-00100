# -*- coding: utf-8 -*-
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/.tmp_min1229f.json'))['result']['data']
rows = [(r['m'][:5], float(r['p']), float(r['v']), float(r['avg_p'])) for r in d]
t = [r[0] for r in rows]; p = [r[1] for r in rows]; v = [r[2] for r in rows]; avg = [r[3] for r in rows]
n = len(rows)
tot_v = sum(v); tot_a = sum(float(r['a']) for r in d)/1e8
hi = max(p); lo = min(p)

UP = "#D64541"; DN = "#1E9E6E"; GRID = "#E6E8EC"; INK = "#1F2328"; MUT = "#6B7280"
fig = plt.figure(figsize=(13.6, 6.2), facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.4, 1.0], hspace=0.08, left=0.065, right=0.975, top=0.86, bottom=0.14)
ax = fig.add_subplot(gs[0]); axv = fig.add_subplot(gs[1], sharex=ax)
xi = list(range(n))
ax.plot(xi, p, color="#1F3A8A", lw=1.9, zorder=5, label="价格")
ax.plot(xi, avg, color="#F0A202", lw=1.4, ls="--", zorder=4, label="均价 236.4")
ax.fill_between(xi, p, min(p)-2, color="#1F3A8A", alpha=0.06, zorder=1)

# key levels
levels = [(241.8, "今高 241.8（触 MA5 240.8 回落）", "#B42318"),
          (240.8, "MA5 240.8", "#F0A202"),
          (230.0, "昨收 230.0", "#374151"),
          (231.0, "今低 231.0", "#166534")]
for y, lab, c in levels:
    ax.axhline(y, color=c, lw=0.9, ls=":", alpha=0.75, zorder=2)
    ax.text(n+0.25, y, lab, fontsize=7.6, color=c, va="center", ha="left")
ax.axhline(0, color="none")
ax.set_ylim(226, 245)
ax.set_xlim(-0.8, n+7.2)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.set_title("00100.HK 12/29 早盘分时（09:30–09:48）：开 236.0 → 低 231.0 → 高 241.8 → 均价上方 238 震荡", fontsize=11.8, color=INK, loc="left", pad=12, fontweight="bold")
ax.legend(loc="lower right", fontsize=8.0, frameon=False, ncol=2)

# annotations
def ann(i, y, tx, ty, text, color=INK, ha="center", fs=8.0):
    ax.annotate(text, xy=(i, y), xytext=(tx, ty), fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=8)

lo_i = p.index(min(p)); hi_i = p.index(max(p))
ann(lo_i, min(p), 7.0, 228.6, "09:38 低 231.8（+0.78%，未破昨收）", color=DN, fs=7.8)
ann(hi_i, max(p), 12.5, 243.4, "09:43 高 238.6（分时口径）", color=UP, fs=7.8)

# volume
cols = [UP if p[i] >= (p[i-1] if i > 0 else 236.0) else DN for i in range(n)]
axv.bar(xi, v, width=0.62, color=cols, alpha=0.8, zorder=3)
axv.set_ylabel("股", fontsize=7.4, color=MUT, labelpad=6)
axv.grid(axis="y", color=GRID, lw=0.7); axv.set_axisbelow(True)
for sp in ["top", "right"]: axv.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: axv.spines[sp].set_color("#C9CDD4")
axv.tick_params(colors=MUT, labelsize=8.2)
step = 3
axv.set_xticks(xi[::step]); axv.set_xticklabels(t[::step])
for lbl in axv.get_xticklabels(): lbl.set_rotation(0)
axv.set_xlim(-0.8, n+7.2)

# stats box
box = (f"开盘 236.0（+2.61%）   最低 231.0   最高 241.8\n"
       f"最新 {p[-1]:.1f}（{(p[-1]/230-1)*100:+.2f}%）   均价 {avg[-1]:.2f}\n"
       f"首 {n} 分钟成交 {tot_v/1e4:.0f} 万股 / {tot_a:.2f} 亿（昨日同期 575 万股 / 14.60 亿，约 -5%）")
ax.text(0.012, 0.982, box, transform=ax.transAxes, fontsize=8.0, color=INK, va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.4", fc="#F7F8FA", ec="#E5E7EB", lw=0.7), zorder=10)
fig.text(0.065, 0.04, "数据：腾讯行情/日线（12/29 盘中）、新浪港股分时（09:30–09:48，收盘分钟价）；高点 241.8 为腾讯快照口径，分时分钟收盘最高 238.6。恒指 +0.81%、恒生科技 +1.25%、智谱 +3.2%（09:49）。", fontsize=7.2, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_intraday_1229.png", dpi=170, facecolor="white")
print("saved", n, tot_v, round(tot_a,2), hi, lo)
