import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

fp = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fm.fontManager.addfont(fp)
prop = fm.FontProperties(fname=fp)
plt.rcParams['font.family'] = prop.get_name()
plt.rcParams['axes.unicode_minus'] = False

TOT = 35248.0183  # 万股, 352,480,183 (A 271,377,649 + B 81,102,534)

rows = [
    ('1/8/2027 名义解禁\n关键人士 A+B', 8610.0, 8610.0 / TOT * 100),
    ('未行使期权\n(股等值)', 539.0, 539.0 / TOT * 100),
    ('推算“有效可卖”\n(仅 A 类余量)', 517.0, 517.0 / TOT * 100),
    ('参考：已于 7/8/2026 解禁\n领航资深独立投资者(4 家)', 2576.5128, 2576.5128 / TOT * 100),
]

fig, ax = plt.subplots(figsize=(11.2, 5.4))
ypos = list(range(len(rows)))[::-1]
colors = ['#c0392b', '#8e9aa5', '#1e8449', '#aab7b8']

for y, (name, val, pct), c in zip(ypos, rows, colors):
    ax.barh(y, val, height=0.52, color=c, edgecolor='white', zorder=3)
    ax.text(val + 120, y, f'{val:,.0f} 万股  |  {pct:.1f}%', va='center', ha='left',
            fontsize=11, color='#1a1a1a', zorder=5)

# 第一行拆出 B / A 两段
ax.barh(ypos[0], 8110.2534, height=0.52, color='#c0392b', edgecolor='white', zorder=4)
ax.barh(ypos[0], 8610.0 - 8110.2534, left=8110.2534, height=0.52, color='#f0a35e',
        edgecolor='white', zorder=4)
ax.text(4000, ypos[0], 'B 类股 8,110 万（94.2%）', va='center', ha='center', fontsize=10.5,
        color='white', zorder=6)
ax.text(8610.0 + 120, ypos[0], '8,610 万股  |  24.4%', va='center', ha='left',
        fontsize=11, color='#1a1a1a', zorder=6)
ax.text(8110.2534 + 250, ypos[0] - 0.42, 'A 类 500 万（5.8%）', va='top', ha='left',
        fontsize=9, color='#b9770e', zorder=6)

ax.set_yticks(ypos)
ax.set_yticklabels([r[0] for r in rows], fontsize=10.5)
ax.set_xlim(0, 12200)
ax.set_xlabel('万股（以 2026-11-30 已发行 352,480,183 股为分母）', fontsize=10)
ax.set_title('MINIMAX-W（00100）2027 年 1 月 8 日禁售届满批次：名义 24.4%，可即时砸盘远小于此',
             fontsize=14, pad=14)
ax.grid(axis='x', color='#e6e6e6', linewidth=0.8, zorder=0)
ax.set_axisbelow(True)
for s in ['top', 'right', 'left']:
    ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)

fig.text(0.012, 0.015,
         '来源：东财研究中心 2026-12-28（引港交所文件）、hket 2026-12-30、Akros 引 2026 中期报告、2026-03-13 公告、港交所 18C.14。'
         '“有效可卖”为 8,610×6% 的推算，非披露数据。',
         fontsize=8.6, color='#555555')
plt.tight_layout(rect=(0, 0.035, 1, 1))
plt.savefig('/workspace/mmx/minimax_unlock_0108.png', dpi=170)
print('ok')
