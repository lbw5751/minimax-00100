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

d = json.load(open('/workspace/.tmp_min1230p.json'))['result']['data']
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
ax.plot(xi, p, color="#1F3A8A", lw=1.6, zorder=5, label="价格")
ax.plot(xi, avg, color="#F0A202", lw=1.4, ls="--", zorder=4, label="均价 %.2f" % vwap)
ax.fill_between(xi, p, 175, color="#1F3A8A", alpha=0.05, zorder=1)

levels = [(227.4, "昨收 227.4", "#374151"),
          (218.2, "12/28 低 218.2", "#B45309"),
          (207.0, "10:43 低 207.0", "#6B7280"),
          (200.1, "MA20 200.1（11:27 破）", "#1D4ED8"),
          (192.2, "12/15 低 192.2（11:49 破）", "#B45309"),
          (185.9, "12/16 低 185.9（14:09 破）", "#166534"),
          (round(lo, 1), "今低 %.1f" % lo, "#B42318")]
for y, lab, c in levels:
    ax.axhline(y, color=c, lw=0.95, ls=":", alpha=0.75, zorder=2)
    ax.text(n+2, y, lab, fontsize=7.4, color=c, va="center", ha="left")
ax.set_ylim(175, 233)
ax.set_xlim(-3, n+84)
ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=8.6)
ax.set_ylabel("港元", fontsize=9, color=MUT, labelpad=8)
ax.legend(loc="upper right", fontsize=8.2, frameon=False, ncol=2, bbox_to_anchor=(0.995, 0.985))

def ann(i, y, tx, ty, text, color=INK, ha="left", fs=7.6):
    ax.annotate(text, xy=(i, y), xytext=(tx, ty), fontsize=fs, color=color, ha=ha,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.8, shrinkA=0, shrinkB=2),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#E5E7EB", lw=0.6, alpha=0.96), zorder=8)

hi_i = p.index(max(p)); ann(hi_i, max(p), hi_i+10, 229.6, "09:33 高 228.2（日线 228.6，+0.5%）", color=UP, fs=7.5)
ann(idx.get('10:46', 44), p[44], 46, 221.0, "10:41–10:43\n再破早低 207.0", color=INK, fs=7.3)
ann(idx['11:49'], p[idx['11:49']], 120, 211.5, "11:27 破 MA20 → 11:49 破 192.2\n半日 193.6（-14.9%），上午 2,530 万股 / 52.6 亿", color=DN, fs=7.5)
ann(idx['13:30'], p[idx['13:30']], 176, 204.0, "13:30 反抽 196.2 失败\n之后一路走低", color=INK, fs=7.3)
lo_i = p.index(min(p)); ann(lo_i, min(p), lo_i-96, 176.4, "14:33 低 182.6（日线 182.4，-19.8%）", color=DN, fs=7.5)
ann(n-1, p[-1], 198, 178.9, "14:49 现 %.1f（%.2f%%）" % (p[-1], pct), color=INK, fs=7.4)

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

tk = ['09:30','10:00','10:30','11:00','11:30','13:00','13:30','14:00','14:30']
positions = [idx[x] for x in tk if x in idx]
axv.set_xticks(positions); axv.set_xticklabels([t[i] for i in positions], fontsize=8.6)
axv.set_xlim(-3, n+84)

box = (f"开盘 223.8（-1.58%）   最高 228.6（+0.5%）   最低 {lo:.1f}（{lopct:.2f}%）   现价 {p[-1]:.1f}（{t[-1]}，{pct:.2f}%）   振幅 {amp:.2f}%   换手 {tov:.2f}%\n"
       f"均价 {vwap:.2f}（现价低于均价 {(1-p[-1]/vwap)*100:.1f}%）   成交 {totv/1e4:.0f} 万股 / {tota/1e8:.2f} 亿（昨日全天 2,499 万股 / 58.5 亿，量 1.6 倍、额 1.4 倍）\n"
       "半日 2,530 万股/52.6 亿（收 193.6）｜下午至 14:49 1,494 万股/28.4 亿｜智谱 -12.8%（345） 恒指 +0.97%（22,713） 恒生科技 +0.52% 腾讯 +1.7%｜半日沽空 4.51 亿/8.54%")
fig.text(0.065, 0.975, "00100.HK 12/30 全天（09:30–%s）：智谱（1/7 解禁 83%%）崩跌拖累，午后加速下杀 182.4，放量 4,024 万股 / 80.9 亿（昨日 1.6 倍）" % t[-1],
         fontsize=11.2, color=INK, va="top", ha="left", fontweight="bold")
fig.text(0.065, 0.935, box, fontsize=7.8, color=INK, va="top", ha="left",
         bbox=dict(boxstyle="round,pad=0.42", fc="#F7F8FA", ec="#E5E7EB", lw=0.7))
fig.text(0.065, 0.022, f"数据：新浪港股逐分钟分时（{n} 条，09:30–{t[-1]}）、腾讯日线盘中 bar（高 228.6 / 低 182.4）、AAStocks 半日沽空（截至 12:25）。盘中数据，收盘前仍会变化；不构成投资建议。",
         fontsize=7.0, color=MUT, va="bottom", ha="left")
plt.savefig("/workspace/mmx/minimax_intraday_1230_full.png", dpi=150, facecolor="white")
print("saved", n, round(vwap,2), round(p[-1],1), round(lo,1), round(totv/1e4), round(tota/1e8,2))
