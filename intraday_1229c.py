# -*- coding: utf-8 -*-
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

d = json.load(open('/workspace/.tmp_min1229h.json'))['result']['data']
rows = [(r['m'][:5], float(r['p']), float(r['v']), float(r['avg_p'])) for r in d]
t = [r[0] for r in rows]; p = [r[1] for r in rows]; v = [r[2] for r in rows]; avg = [r[3] for r in rows]
n = len(rows)
idx = {x: i for i, x in enumerate(t)}

UP = "#D64541"; DN = "#1E9E6E"; GRID = "#E6E8EC"; INK = "#1F2328"; MUT = "#6B7280"
fig = plt.figure(figsize=(13.8, 6.6), facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.3, 1.0], hspace=0.07, left=0.065, right=0.975, top=0.815, bottom=0.13)
ax = fig.add_subplot(gs[0]); axv = fig.add_subplot(gs[1], sharex=ax)
xi = list(range(n))
ax.plot(xi, p, color="#1F3A8A", lw=1.7, zorder=5, label="价格")
ax.plot(xi, avg, color="#F0A202", lw=1.4, ls="--", zorder=4, label="均价 234.28")
ax.fill_between(xi, p, 220, color="#1F3A8A", alpha=0.06, zorder=1)

levels = [(240.82, "MA5 240.8（今日仅 5 分钟站上）", "#B42318"),
          (230.0, "昨收 230.0", "#374151"),
          (226.24, "MA10 226.2", "#1D4ED8"),
          (223.2, "今低 223.2", "#166534")]
for y, lab, c in levels:
    ax.axhline(y, color=c, lw=0.95, ls=":", alpha=0.75, zorder=2)
    ax.text(n+3, y, lab, fontsize=7.6, color=c, va="center", ha="left")
ax.set_ylim(220, 246)
ax.set_xlim(-3, n+58)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)

ax.legend(loc="lower left", fontsize=8.2, frameon=False, ncol=2)

def ann(i, y, tx, ty, text, color=INK, ha="center", fs=7.9):
    ax.annotate(text, xy=(i, y), xytext=(tx, ty), fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=8)

hi_i = p.index(max(p)); ann(hi_i, max(p), hi_i+34, 244.4, "09:59 高 243.0（+5.65%）\n冲高后回落，仅 5 分钟站上 MA5", color=UP, fs=7.6)
ann(idx['09:38'], p[idx['09:38']], idx['09:38']+2, 226.8, "09:38 低 231.8", color=DN, fs=7.6, ha="left")
lo_i = p.index(min(p)); ann(lo_i, min(p), lo_i-42, 222.2, "14:55 低 223.6（日线 223.2，-2.96%）", color=DN, fs=7.6)
ann(n-1, p[-1], n-75, 224.3, "15:57–16:08 尾盘 + 收市竞价砸盘\n竞价 14.0 万股 @ 227.4 元收盘", color=INK, fs=7.5)

# volume: 5-min buckets
bucket = 5
xs = []; vs = []; cols = []
for s in range(0, n, bucket):
    seg = v[s:s+bucket]
    xs.append(s + len(seg)/2.0); vs.append(sum(seg))
    prev = p[s-1] if s > 0 else 236.0
    cols.append(UP if p[min(s+bucket, n)-1] >= prev else DN)
axv.bar(xs, vs, width=4.4, color=cols, alpha=0.82, zorder=3)
axv.set_ylabel("百万股 / 5 分钟", fontsize=7.2, color=MUT, labelpad=6)
axv.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, pos: f"{x/1e6:.0f}M"))
axv.grid(axis="y", color=GRID, lw=0.7); axv.set_axisbelow(True)
for sp in ["top", "right"]: axv.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: axv.spines[sp].set_color("#C9CDD4")
axv.tick_params(colors=MUT, labelsize=8.2)

tk = ['09:30','10:00','10:30','11:00','11:30','13:00','13:30','14:00','14:30','15:00','15:30','16:00']
positions = [idx[x] for x in tk if x in idx]
axv.set_xticks(positions); axv.set_xticklabels([t[i] for i in positions], fontsize=8.2)
axv.set_xlim(-3, n+58)

box = ("开盘 236.0（+2.61%）   最高 243.0   最低 223.2   收盘 227.4（-1.13%）   振幅 8.61%\n"
       "均价 234.28（收盘低于均价 2.9%）   成交 2,498.5 万股 / 58.52 亿（较 12/28 缩量 37%）\n"
       "上午 1,751.5 万股（含开盘竞价 34.9 万） | 下午 732.9 万股 | 收市竞价 14.0 万股 @ 227.4")
fig.text(0.065, 0.975, "00100.HK 12/29 全天分时：09:59 冲高 243.0 失败 → 午后阴跌至 223.2 → 收 227.4（-1.13%）", fontsize=12.2, color=INK, va="top", ha="left", fontweight="bold")
fig.text(0.065, 0.94, box, fontsize=8.0, color=INK, va="top", ha="left",
         bbox=dict(boxstyle="round,pad=0.45", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))
fig.text(0.065, 0.03, "数据：腾讯日线/行情（12/29 收盘）、新浪港股分时（331 条，含 16:08 收市竞价）。恒指 +0.50%（22,496）、恒生科技 +0.48%（3,512.6）、智谱 +4.58%（397.4，日内最高 417.6）。", fontsize=7.2, color="#8A8F98")
fig.savefig("/workspace/mmx/minimax_intraday_1229.png", dpi=170, facecolor="white")
print("saved", n, sum(v), round(sum(float(r['a']) for r in d)/1e8,2))
