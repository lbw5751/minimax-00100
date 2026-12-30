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

d = json.load(open('/workspace/.tmp_min1230c.json'))['result']['data']
rows = [(r['m'][:5], float(r['p']), float(r['v']), float(r['avg_p'])) for r in d]
t = [r[0] for r in rows]; p = [r[1] for r in rows]; v = [r[2] for r in rows]; avg = [r[3] for r in rows]
n = len(rows)
idx = {x: i for i, x in enumerate(t)}
totv = sum(v); tota = sum(float(x['a']) for x in d); vwap = tota / totv
PREV = 227.4
lo = min(p); hi = max(p)
pct = (p[-1]/PREV - 1) * 100
lopct = (lo/PREV - 1) * 100
amp = (hi - lo) / PREV * 100
tov = totv / 352480183 * 100

UP = "#D64541"; DN = "#1E9E6E"; GRID = "#E6E8EC"; INK = "#1F2328"; MUT = "#6B7280"
fig = plt.figure(figsize=(13.8, 6.9), facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[3.3, 1.0], hspace=0.07, left=0.065, right=0.975, top=0.80, bottom=0.12)
ax = fig.add_subplot(gs[0]); axv = fig.add_subplot(gs[1], sharex=ax)
xi = list(range(n))
ax.plot(xi, p, color="#1F3A8A", lw=1.5, zorder=5, label="价格")
ax.plot(xi, avg, color="#F0A202", lw=1.4, ls="--", zorder=4, label="均价 %.2f" % vwap)
ax.fill_between(xi, p, 175, color="#1F3A8A", alpha=0.05, zorder=1)

levels = [(227.4, "昨收 227.4", "#374151"),
          (218.2, "12/28 低 218.2", "#B45309"),
          (200.1, "MA20 200.1（11:27 破）", "#1D4ED8"),
          (192.2, "12/15 低 192.2（11:49 破）", "#B45309"),
          (185.9, "12/16 低 185.9（14:09 破）", "#166534"),
          (182.4, "今低 182.4", "#B42318")]
for y, lab, c in levels:
    ax.axhline(y, color=c, lw=0.95, ls=":", alpha=0.75, zorder=2)
    ax.text(n+2, y, lab, fontsize=7.4, color=c, va="center", ha="left")
ax.set_ylim(175, 233)
ax.set_xlim(-3, n+88)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.legend(loc="upper right", fontsize=8.2, frameon=False, ncol=2, bbox_to_anchor=(0.995, 0.985))

def ann(i, y, tx, ty, text, color=INK, ha="left", fs=7.5):
    ax.annotate(text, xy=(i, y), xytext=(tx, ty), fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=8)

hi_i = p.index(max(p)); ann(hi_i, max(p), hi_i+10, 229.8, "09:33 高 228.6（+0.5%）", color=UP, fs=7.4)
ann(idx['11:49'], p[idx['11:49']], 118, 211.0, "11:27 破 MA20 → 11:49 破 192.2\n半日 193.6（-14.9%），上午 2,530 万股 / 52.6 亿", color=DN, fs=7.4)
ann(idx['13:30'], p[idx['13:30']], 176, 203.5, "13:30 反抽 196.2 失败", color=INK, fs=7.3)
lo_i = p.index(min(p)); ann(lo_i, min(p), lo_i-116, 176.2, "14:33 低 182.4（-19.79%，分时最低收盘 182.6）", color=DN, fs=7.4)
ann(idx['15:04'], p[idx['15:04']], 236, 177.2, "尾盘 15:00 后 187.3 → 191.3 反抽\n收 190.6，竞价 32.5 万股 @191.0 收 191.0", color=INK, fs=7.3)

bucket = 5
xs = []; vs = []; cols = []
for s in range(0, n, bucket):
    seg = v[s:s+bucket]
    xs.append(s + len(seg)/2.0); vs.append(sum(seg))
    prev = p[s-1] if s > 0 else 223.8
    cols.append(UP if p[min(s+bucket, n)-1] >= prev else DN)
axv.bar(xs, vs, width=4.4, color=cols, alpha=0.82, zorder=3)
axv.set_ylabel("万股 / 5 分钟", fontsize=7.2, color=MUT, labelpad=6)
axv.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, pos: f"{x/1e4:.0f}"))
axv.grid(axis="y", color=GRID, lw=0.7); axv.set_axisbelow(True)
for sp in ["top", "right"]: axv.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: axv.spines[sp].set_color("#C9CDD4")
axv.tick_params(colors=MUT, labelsize=8.2)

tk = ['09:30','10:00','10:30','11:00','11:30','13:00','13:30','14:00','14:30','15:00','15:30','16:00']
positions = [idx[x] for x in tk if x in idx]
axv.set_xticks(positions); axv.set_xticklabels([t[i] for i in positions], fontsize=8.4)
axv.set_xlim(-3, n+88)

box = (f"开盘 223.8（-1.58%）   最高 228.6（+0.53%）   最低 182.4（-19.79%）   收盘 {p[-1]:.1f}（{pct:.2f}%）   振幅 {amp:.2f}%   换手 {tov:.2f}%\n"
       f"均价 {vwap:.2f}（收盘低于均价 {(1-p[-1]/vwap)*100:.1f}%，325/331 分钟低于均价）   成交 {totv/1e4:.0f} 万股 / {tota/1e8:.2f} 亿（昨日 1.8 倍 / 1.5 倍）\n"
       "上午 2,530 万股/52.6 亿（收 193.6）｜下午 1,918 万股/36.4 亿（收 190.6）｜竞价 32.5 万股/0.62 亿 @191.0｜智谱 -11.86%（349.4） 恒指 +1.01%（22,724） 恒生科技 +0.37%")
fig.text(0.065, 0.975, "00100.HK 12/30 收盘：解禁周恐慌换手，收 191.0（-16.01%），最低 182.4；4,489 万股 / 89.8 亿（换手 12.7%），尾盘反抽收在日内高位区",
         fontsize=11.0, color=INK, va="top", ha="left", fontweight="bold")
fig.text(0.065, 0.935, box, fontsize=7.8, color=INK, va="top", ha="left",
         bbox=dict(boxstyle="round,pad=0.42", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))
fig.text(0.065, 0.022, f"数据：新浪港股逐分钟分时（{n} 条，09:30–16:08 含收市竞价）、腾讯日线（开 223.8 高 228.6 低 182.4 收 191.0）。不构成投资建议。",
         fontsize=7.0, color=MUT, va="bottom", ha="left")
plt.savefig("/workspace/mmx/minimax_intraday_1230_close.png", dpi=150, facecolor="white")
print("saved", n, round(vwap,2), round(p[-1],1), round(lo,1), round(totv/1e4), round(tota/1e8,2))
