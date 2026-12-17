# -*- coding: utf-8 -*-
"""MINIMAX 盯盘看板（数据驱动版）：全部数字来自 brief_data.load()，跨日可自动重建。"""
import io, base64, datetime as dt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
from matplotlib import font_manager as fm
import numpy as np
import brief_data as B

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
    fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False
INK = "#1F2328"; MUT = "#6B7280"; GRID = "#E8EAEE"; UP = "#D64541"; DN = "#1E9E6E"
BLUE = "#3B82F6"; GOLD = "#F0A202"; PUR = "#8B5CF6"

D = B.load()
md = B.md
ST = D["static"]
W = D["W10"]; dates = D["dates10"]; d0, d1 = dates[0], dates[-1]
miss = "未获取到"
NA = f'<span style="color:#9CA3AF">{miss}</span>'

def f2(v, dec=2):
    return "—" if v is None else f"{v:,.{dec}f}"

def pct(v, dec=2, sign=True):
    if v is None: return miss
    return (f"{v:+.{dec}f}%" if sign else f"{v:.{dec}f}%")

def pl(v, dec=1):
    return f"{v:+.{dec}f}%" if v is not None else "—"

# ---------- charts ----------
def to_b64(fig):
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=150, facecolor="white", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig); return base64.b64encode(buf.getvalue()).decode()

def _ax(ax):
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
    ax.tick_params(colors=MUT, labelsize=8)

# ch1: 10日K + 成交额
i0 = len(D["K"]) - 10
xs = [r["d"] for r in W]
fig = plt.figure(figsize=(9.3, 4.7))
gs = fig.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.08, left=0.075, right=0.975, top=0.90, bottom=0.10)
ax = fig.add_subplot(gs[0])
lastc = D["K"][-2]["c"]
up_day = max(W, key=lambda r: r["chg"]); dn_day = min(W, key=lambda r: r["chg"])
for r in W:
    up = r["c"] >= r["o"]; col = UP if up else DN
    ax.vlines(r["d"], r["l"], r["h"], color=col, lw=1.2, zorder=2)
    ax.add_patch(Rectangle((mdates.date2num(r["d"]) - 0.32, min(r["o"], r["c"])), 0.64,
                           max(abs(r["c"] - r["o"]), 0.4), facecolor=col, edgecolor=col, lw=0.5, zorder=3))
    ax.text(r["d"], r["h"] + (max(x["h"] for x in W) - min(x["l"] for x in W)) * 0.022,
            f"{r['chg']:+.1f}%", ha="center", fontsize=7.3, color=(UP if up else DN), fontweight="bold")
ma5 = D["MA"][5][-10:]; ma10 = D["MA"][10][-10:]
ax.plot(xs, ma5, color=GOLD, lw=1.3, label=f"MA5 {ma5[-1]:.1f}", zorder=4)
ax.plot(xs, ma10, color=BLUE, lw=1.3, label=f"MA10 {ma10[-1]:.1f}", zorder=4)
lo_w = min(r["l"] for r in W); hi_w = max(r["h"] for r in W); pad = (hi_w - lo_w) * 0.08
ax.set_ylim(lo_w - pad, hi_w + pad * 1.6)
ax.set_xlim(xs[0] - dt.timedelta(days=0.7), xs[-1] + dt.timedelta(days=0.7))
_ax(ax); ax.tick_params(labelbottom=False)
ax.set_ylabel("港元", fontsize=8.5, color=MUT)
ax.set_title(f"近10日股价走势（日K + 均线 + 成交额，截至 {md(d1)}）", fontsize=11, color=INK, loc="left", pad=8, fontweight="bold")
ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=2)
ax.scatter([max(W, key=lambda r: r["h"])["d"]], [hi_w], s=16, color=UP, zorder=6)
ax.scatter([min(W, key=lambda r: r["l"])["d"]], [lo_w], s=16, color=DN, zorder=6)
axv = fig.add_subplot(gs[1], sharex=ax)
axv.bar(xs, [r["amt"] for r in W], width=0.62, color=[UP if r["c"] >= r["o"] else DN for r in W], alpha=0.72)
axv.set_ylabel("成交额(亿)", fontsize=8, color=MUT)
axv.grid(axis="y", color=GRID, lw=0.6); axv.set_axisbelow(True)
for sp in ["top", "right"]: axv.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: axv.spines[sp].set_color("#C9CDD4")
axv.tick_params(colors=MUT, labelsize=7.8)
axv.xaxis.set_major_locator(mdates.DayLocator(interval=1)); axv.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d"))
axv.set_ylim(0, max(r["amt"] for r in W) * 1.18)
for r in W:
    axv.text(r["d"], r["amt"] + max(x["amt"] for x in W) * 0.03, f"{r['amt']:.1f}", ha="center", fontsize=6.5, color=INK)
ch1 = to_b64(fig)

# ch4: 相对表现（10日）
fig, ax = plt.subplots(figsize=(5.4, 2.5))
rl = D["rel10"]
xsn = np.arange(10)
def arr(key):
    return [x[key] if x[key] is not None else np.nan for x in rl]
ax.plot(xsn, arr("s"), color=UP, lw=1.8, label="MINIMAX " + pl(rl[-1]["s"]))
ax.plot(xsn, arr("k"), color=BLUE, lw=1.2, label="恒生科技 " + pl(rl[-1]["k"]))
ax.plot(xsn, arr("h"), color="#9CA3AF", lw=1.2, label="恒生指数 " + pl(rl[-1]["h"]))
ax.axhline(0, color="#C9CDD4", lw=0.7)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=7, color=MUT)
_ax(ax); ax.tick_params(labelsize=7.5)
ax.legend(loc="upper left", fontsize=7.2, frameon=False)
ax.set_title(f"相对表现：近10日累计涨跌幅（{md(dates[0])} 前一日收盘=0）", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
ch4 = to_b64(fig)

# ch2: 南向资金
fig, ax = plt.subplots(figsize=(5.4, 3.0))
sb = [r["south"] if r["south"] is not None else 0 for r in W]
has = [r["south"] is not None for r in W]
ax.bar(xsn, sb, width=0.58, color=[UP if v >= 0 else DN for v in sb], alpha=0.85, zorder=3)
for xi, r in zip(xsn, W):
    if r["south"] is None:
        ax.text(xi, 0.25, "未获取到", ha="center", fontsize=6.6, color="#9CA3AF", rotation=90, va="bottom")
    else:
        ax.text(xi, max(r["south"], 0) + 0.2, f"{r['south']:.2f}", ha="center", fontsize=7, color=INK)
vmax = max([abs(v) for v in sb] + [1])
ax.set_ylim(min(0, min(sb)) * 1.15 - 0.3, vmax * 1.5)
ax.set_ylabel("当日净买入(亿港元)", fontsize=8, color=MUT)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=7, color=MUT)
_ax(ax); ax.tick_params(labelsize=7.5)
ax2 = ax.twinx()
cums = [r["cum"] if r["cum"] is not None else np.nan for r in W]
ax2.plot(xsn, cums, color="#111827", lw=1.4, marker="o", ms=2.6, zorder=5)
ax2.set_ylim(0, (max([c for c in cums if not np.isnan(c)] or [1])) * 1.25)
ax2.set_ylabel("累计净买入(亿港元)", fontsize=8, color="#374151"); ax2.tick_params(colors="#374151", labelsize=7.5)
ax2.spines["top"].set_visible(False)
if D["streak_last"]:
    ax.set_title(f"南向资金：连续{D['streak_last']}日净买入，累计{D['streak_sum']:.2f}亿（截至{md(D['streak_date'])}）",
                 fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
else:
    ax.set_title("南向资金：逐日港股通成交净买入（亿港元）", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
ch2 = to_b64(fig)

# ch3: 沽空
fig, ax = plt.subplots(figsize=(5.4, 3.0))
sa = [r["short"] if r["short"] is not None else 0 for r in W]
ax.bar(xsn, sa, width=0.58, color=PUR, alpha=0.80, zorder=3, label="沽空金额(亿)")
for xi, r in zip(xsn, W):
    if r["short"] is None:
        ax.text(xi, 0.2, "未获取到", ha="center", fontsize=6.6, color="#9CA3AF", rotation=90, va="bottom")
    else:
        ax.text(xi, r["short"] + 0.2, f"{r['short']:.1f}", ha="center", fontsize=6.8, color="#4C3D8F")
amax = max(sa + [1])
ax.set_ylim(0, amax * 1.35)
ax.set_ylabel("沽空金额(亿港元)", fontsize=8, color=MUT)
ax.set_xticks(xsn); ax.set_xticklabels([md(d) for d in dates], fontsize=7, color=MUT)
_ax(ax); ax.tick_params(labelsize=7.5)
ax2 = ax.twinx()
srs = [r["sr"] if r["sr"] is not None else np.nan for r in W]
ax2.plot(xsn, srs, color=GOLD, lw=1.6, marker="o", ms=3, zorder=5)
srmax = max([x for x in srs if not np.isnan(x)] or [1])
ax2.set_ylim(0, max(srmax * 1.35, 5)); ax2.set_ylabel("沽空比率(%)", fontsize=8, color="#9A6700")
ax2.tick_params(colors="#9A6700", labelsize=7.5); ax2.spines["top"].set_visible(False)
if D["latest_sr"] is not None:
    ax.set_title(f"沽空数据：金额 {D['latest_short']:.2f} 亿，比率 {D['latest_sr']:.2f}%", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
    ax2.annotate(f"{D['latest_sr']:.2f}%", xy=(9, srs[-1]), xytext=(6.4, srs[-1] + srmax * 0.12), fontsize=8, color="#C2410C",
                 fontweight="bold", arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.7))
else:
    last_sr = max([x for x in srs if not np.isnan(x)] or [0])
    ax.set_title(f"沽空数据：{md(d1)} 全日数据未获取到（最近一期 {last_sr:.2f}%）", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
ch3 = to_b64(fig)

# ch5: 港股通持股
fig, ax = plt.subplots(figsize=(5.4, 3.0)); fig.subplots_adjust(left=0.095, right=0.905, top=0.89, bottom=0.17)
H10 = D["HS"][-10:]
xsh = np.arange(len(H10))
dv = [x["dv"] for x in H10]
ax.bar(xsh, dv, width=0.56, color=[UP if v >= 0 else DN for v in dv], alpha=0.72, zorder=3)
ax.set_ylim(min(dv + [0]) * 2.2 - 30, max(dv + [1]) * 1.45)
ax.set_ylabel("持股变动(万股)", fontsize=8, color=MUT); ax.axhline(0, color="#C9CDD4", lw=0.7)
ax.set_xticks(xsh); ax.set_xticklabels([md(x["date"]) for x in H10], fontsize=6.8, color=MUT)
_ax(ax); ax.tick_params(labelsize=7.2)
ax2 = ax.twinx(); rr = [x["ratio"] for x in H10]
ax2.plot(xsh, rr, color="#111827", lw=1.6, marker="o", ms=3, zorder=5)
ax2.set_ylim(min(rr) - 1.5, max(rr) + 1.6)
ax2.set_ylabel("占已发行股(%)", fontsize=8, color="#374151"); ax2.tick_params(colors="#374151", labelsize=7.2)
ax2.spines["top"].set_visible(False)
ax2.annotate(f"{rr[-1]:.2f}%", xy=(len(H10) - 1, rr[-1]), xytext=(len(H10) - 3.4, rr[-1] + 0.55), fontsize=8, color="#111827",
             fontweight="bold", arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.7))
ax.set_title(f"港股通持股：比例 {rr[-1]:.2f}%（{md(H10[-1]['date'])}，T-2 披露）", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
ch5 = to_b64(fig)

# ch6: 股权结构（静态）
struct = [(h["name"], h["pct"], c) for h, c in zip(ST["holders"], ["#0F1E33", "#F0A202", "#8B5CF6", "#3B82F6"])]
struct = [("港股通（T-2）", D["hlast"]["ratio"] if D["hlast"] else None, "#D64541")] + struct if D["hlast"] else struct
struct = [s for s in struct if s[1] is not None]
struct.append(("其他公众（余额）", round(100 - sum(v for _, v, _ in struct), 2), "#CBD5E1"))
fig, ax = plt.subplots(figsize=(5.4, 3.0)); fig.subplots_adjust(left=0.30, right=0.955, top=0.89, bottom=0.13)
ys = np.arange(len(struct))
ax.barh(ys, [v for _, v, _ in struct], height=0.60, color=[c for _, _, c in struct], alpha=0.92, zorder=3)
for y, (_, v, _) in zip(ys, struct):
    ax.text(v + 0.7, y, f"{v:.2f}%", va="center", fontsize=7.8, color=INK, fontweight="bold")
ax.set_yticks(ys); ax.set_yticklabels([n for n, _, _ in struct], fontsize=7.6, color=INK)
ax.invert_yaxis(); ax.set_xlim(0, max(v for _, v, _ in struct) * 1.22)
ax.set_xlabel("占总股本(%)", fontsize=8, color=MUT)
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
for sp in ["left", "bottom"]: ax.spines[sp].set_color("#C9CDD4")
ax.tick_params(colors=MUT, labelsize=7.2)
ax.set_title("股权结构：主要股东与港股通持股（占总股本）", fontsize=10.2, color=INK, loc="left", pad=8, fontweight="bold")
ch6 = to_b64(fig)

# ---------- table rows ----------
def cell_south(r):
    if r["south"] is None: return f'<td class="mono" style="color:#9CA3AF">{miss}</td>'
    return f'<td class="mono {"up" if r["south"] >= 0 else "down"}">{r["south"]:+.2f}</td>'
def cell_num(v, fmt="{:.2f}", cls="", color=None):
    if v is None: return f'<td class="mono" style="color:#9CA3AF">{miss}</td>'
    return f'<td class="mono {cls}" {f"style=color:{color}" if color else ""}>{fmt.format(v)}</td>'

trs = []
for i, r in enumerate(W):
    cls = "up" if r["chg"] >= 0 else "down"
    trs.append(f"""<tr class="{'today' if i == 9 else ''}">
      <td class="mono">{md(r['date'])}</td>
      <td class="mono strong">{r['c']:.2f}</td>
      <td class="mono {cls}">{r['chg']:+.2f}%</td>
      <td class="mono">{r['h']:.1f}</td>
      <td class="mono">{r['l']:.1f}</td>
      <td class="mono">{r['amt']:.2f}</td>
      <td class="mono">{r['turn']:.2f}%</td>
      {cell_south(r)}
      {cell_num(r['cum'], '{:.2f}')}
      {cell_num(r['short'], '{:.2f}')}
      {cell_num(r['sr'], '{:.2f}%', 'warn' if (r['sr'] or 0) >= 10 else '')}
      {cell_num(r['streak'], '{:.0f}', 'center')}
    </tr>""")
table_rows = "\n".join(trs)

idx_rows = ""
for i, r in enumerate(D["idx_rows"]):
    def p(v):
        return f'<td class="mono" style="color:#9CA3AF">{miss}</td>' if v is None else f'<td class="mono {"up" if v >= 0 else "down"}">{v:+.2f}%</td>'
    relc = (r["s"] - r["k"]) if (r["k"] is not None) else None
    idx_rows += f"""<tr class="{'today' if i == 9 else ''}"><td class="mono">{md(r['d'])}</td>{p(r['s'])}{p(r['h'])}{p(r['k'])}
      {'<td class="mono" style="color:#9CA3AF">未获取到</td>' if relc is None else f'<td class="mono {"up" if relc >= 0 else "down"}">{relc:+.2f}pct</td>'}</tr>"""

hgt_rows = ""
for i, x in enumerate(H10):
    hgt_rows += f"""<tr class="{'today' if i == len(H10) - 1 else ''}"><td class="mono">{md(x['date'])}</td>
      <td class="mono strong">{x['num']:,.2f}</td><td class="mono">{x['ratio']:.2f}%</td>
      <td class="mono {'up' if x['dv'] >= 0 else 'down'}">{x['dv']:+,.2f}</td>
      <td class="mono">{x['cap']:,.2f}</td><td class="mono">{x['close']:.2f}</td>
      <td class="mono {'up' if x['chg'] >= 0 else 'down'}">{x['chg']:+.2f}%</td></tr>"""

# ---------- derived text ----------
south_kpi = (f'<div class="val up">+{D["latest_south"]:.2f} 亿</div><div class="note">'
             f'{"连续 %d 日净买入，累计 %.2f 亿港元" % (D["streak_last"], D["streak_sum"]) if D["streak_last"] else "当日港股通成交净买入"}'
             f'</div>') if D["latest_south"] is not None else (
    f'<div class="val" style="color:#9CA3AF">{miss}</div><div class="note">{md(d1)} 南向净买入未采集到（人工字段）；最近有数据日 '
    f'{md(D["streak_date"]) + "：" if D["streak_date"] else ""}{"连续 %d 日、累计 %.2f 亿" % (D["streak_last"], D["streak_sum"]) if D["streak_last"] else ""}</div>')
short_kpi = (f'<div class="val" style="color:#B45309">{D["latest_short"]:.2f} 亿</div><div class="note">沽空比率 {D["latest_sr"]:.2f}%（10日均值 {D["avg_sr"]:.2f}%）</div>') if D["latest_short"] is not None else (
    f'<div class="val" style="color:#9CA3AF">{miss}</div><div class="note">{md(d1)} 全日沽空未采集到（人工字段）；最近一期 10日均值 {D["avg_short"]:.2f} 亿 / 比率 {D["avg_sr"]:.2f}%</div>')

bull_li = "".join(f"<li>{x}</li>" for x in D["bull"][:5])
bear_li = "".join(f"<li>{x}</li>" for x in D["bear"][:5])
watch_li = "".join(f"<li>{x}</li>" for x in D["watch"][:5])
ev_html = "".join(f'<div class="ev"><b>{md(e["d"])}</b><span>{e["text"]}</span></div>' for e in D["timeline"])

mp_today = D["amt"]
short_vs = (f"{D['latest_short'] / D['avg_short']:.2f}×" if (D["latest_short"] is not None and D["avg_short"]) else miss)
south_vals = [r["south"] for r in W if r["south"] is not None]
south_mm = (f"{max(south_vals):.2f} / {min(south_vals):.2f} 亿" if south_vals else miss)
south_miss_note = ("（含 %d 日缺失）" % len(D["south_missing"])) if D["south_missing"] else ""
res_txt = " → ".join("%.1f（%s）" % (x["v"], "/".join(x["names"])) for x in D["res"]) or "已创新高，无近期压力位"
sup_txt = " → ".join("%.1f（%s）" % (x["v"], "/".join(x["names"])) for x in D["sup"]) or "无近期支撑位"
holders_rows = "".join('<div class="item"><span>' + h["name"] + " · " + h["tag"] + '</span><b>' + ("%.2f" % h["pct"]) + '%</b></div>' for h in ST["holders"])
hs = D["hlast"]
vol_wan = D["v"] / 1e4; v10 = D["v"] / D["vr"] / 1e4 if D["vr"] else None
low_pct = (D["l"] / lastc - 1) * 100
ma_gap5 = (D["c"] / D["MA"][5][-1] - 1) * 100 if D["MA"][5][-1] else None
ma_gap10 = (D["c"] / D["MA"][10][-1] - 1) * 100 if D["MA"][10][-1] else None

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin:0; padding:0; }}
  body {{ background:#EEF1F5; font-family:"Noto Sans CJK SC","Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif; color:#1F2328; width:1480px; }}
  .wrap {{ width:1480px; padding:0 0 26px; }}
  .hero {{ background:linear-gradient(120deg,#0F1E33 0%,#182C47 60%,#1E3A5F 100%); color:#fff; padding:26px 34px 24px; display:flex; justify-content:space-between; align-items:flex-end; }}
  .hero h1 {{ font-size:26px; letter-spacing:.5px; font-weight:700; }}
  .hero .sub {{ font-size:12.5px; color:#A9BAD0; margin-top:8px; letter-spacing:.2px; }}
  .hero .tag {{ display:inline-block; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.2); border-radius:999px; padding:3px 11px; font-size:11.5px; color:#DCE6F2; margin-right:7px; }}
  .heroR {{ text-align:right; }}
  .heroR .px {{ font-size:44px; font-weight:800; letter-spacing:1px; line-height:1; }}
  .heroR .chg {{ font-size:18px; font-weight:700; margin-top:8px; }}
  .heroR .meta {{ font-size:12px; color:#A9BAD0; margin-top:7px; }}
  .up {{ color:#C93A36; }} .down {{ color:#0E8F64; }}
  .heroR .up {{ color:#FF8E8A; }} .heroR .down {{ color:#4FD1A5; }}
  .kpi {{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; padding:20px 26px 6px; }}
  .card {{ background:#fff; border:1px solid #E3E7ED; border-radius:12px; padding:14px 18px 13px; box-shadow:0 1px 2px rgba(16,24,40,.04); }}
  .kpi .label {{ font-size:12px; color:#6B7280; letter-spacing:.3px; }}
  .kpi .val {{ font-size:25px; font-weight:800; margin-top:6px; line-height:1.15; }}
  .kpi .note {{ font-size:11.5px; color:#6B7280; margin-top:6px; line-height:1.45; }}
  .section {{ padding:12px 26px 0; }}
  .grid2 {{ display:grid; grid-template-columns:1.62fr 1fr; gap:16px; align-items:stretch; }}
  .panel {{ background:#fff; border:1px solid #E3E7ED; border-radius:12px; padding:14px 16px 12px; box-shadow:0 1px 2px rgba(16,24,40,.04); }}
  .panel h3 {{ font-size:14.5px; font-weight:700; margin-bottom:10px; display:flex; justify-content:space-between; align-items:baseline; }}
  .panel h3 span {{ font-size:11.5px; color:#6B7280; font-weight:500; }}
  img {{ width:100%; display:block; border-radius:6px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.3px; }}
  th {{ background:#F4F6F9; color:#4B5563; font-weight:600; font-size:11.5px; padding:7px 6px; text-align:right; border-bottom:1px solid #E3E7ED; white-space:nowrap; }}
  th:first-child, td:first-child {{ text-align:left; padding-left:10px; }}
  td {{ padding:7px 6px; text-align:right; border-bottom:1px solid #EEF0F4; white-space:nowrap; }}
  tr.today td {{ background:#FFF7F6; font-weight:700; }}
  tr.today td:first-child {{ border-left:3px solid #D64541; }}
  .mono {{ font-variant-numeric:tabular-nums; }}
  .strong {{ font-weight:700; }}
  .center {{ text-align:center; }}
  .warn {{ color:#B45309; font-weight:700; background:#FEF3C7; border-radius:4px; }}
  td.up, td.down {{ font-weight:700; }}
  .kv {{ display:grid; grid-template-columns:1fr 1fr; gap:8px 18px; }}
  .kv .item {{ display:flex; justify-content:space-between; border-bottom:1px dashed #E5E7EB; padding:6px 2px; font-size:12.4px; }}
  .kv .item b {{ font-variant-numeric:tabular-nums; }}
  .levelbox {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:12px; }}
  .level {{ border-radius:8px; padding:9px 12px; font-size:12.3px; line-height:1.6; }}
  .level.res {{ background:#FDF2F2; border:1px solid #F6D5D4; }}
  .level.sup {{ background:#EFF9F4; border:1px solid #CDE9DC; }}
  .level b {{ font-size:12px; display:block; margin-bottom:2px; }}
  .signals {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; }}
  .sig {{ border-radius:12px; padding:14px 16px; font-size:12.4px; line-height:1.72; }}
  .sig h4 {{ font-size:13px; margin-bottom:7px; }}
  .sig.bull {{ background:#FFF5F5; border:1px solid #F6D9D8; }}
  .sig.bear {{ background:#F0FAF6; border:1px solid #CDE9DC; }}
  .sig.watch {{ background:#F4F7FC; border:1px solid #D9E4F2; }}
  .sig ul {{ padding-left:16px; }}
  .sig li {{ margin-bottom:3px; }}
  .events {{ font-size:12.2px; line-height:1.65; }}
  .events .ev {{ display:grid; grid-template-columns:44px 1fr; gap:6px; padding:4px 0; border-bottom:1px dashed #E5E7EB; }}
  .events .ev b {{ color:#334155; }}
  .footer {{ font-size:10.8px; color:#7B8494; padding:16px 30px 0; line-height:1.65; }}
</style></head>
<body><div class="wrap">
  <div class="hero">
    <div>
      <h1>MINIMAX-W（00100.HK）盯盘看板</h1>
      <div class="sub" style="margin-top:10px">
        <span class="tag">数据截至 {D['date']} 收盘</span><span class="tag">近10个交易日：{md(d0)}–{md(d1)}</span><span class="tag">港股通持股：{md(hs['date']) if hs else '—'}（T-2）</span>
      </div>
      <div class="sub">来源：腾讯财经日线 · AAStocks / 格隆汇沽空 · 证券时报/数据宝南向资金 · 东方财富港股通持股 · AAStocks 公司资料 · 公开新闻 ｜ 自动生成：{dt.datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
    </div>
    <div class="heroR">
      <div class="px">{D['c']:.2f}</div>
      <div class="chg {'up' if D['chg'] >= 0 else 'down'}">{D['chg'] * D['K'][-2]['c'] / 100:+.2f} · {D['chg']:+.2f}%</div>
      <div class="meta">开 {D['o']:.2f} ｜ 高 {D['h']:.2f} ｜ 低 {D['l']:.2f} ｜ 振幅 {D['amp']:.2f}% ｜ 总市值 {D['mcap']:.2f} 亿港元</div>
    </div>
  </div>

  <div class="kpi">
    <div class="card"><div class="label">今日涨跌 / 日内区间</div><div class="val {'up' if D['chg'] >= 0 else 'down'}">{D['chg']:+.2f}%</div><div class="note">收 {D['c']:.2f}；最低 {D['l']:.2f}（{low_pct:+.2f}%）→ 收盘位于振幅 {D['pos']:.1f}%</div></div>
    <div class="card"><div class="label">成交额 / 成交量</div><div class="val">{D['amt']:.2f} 亿</div><div class="note">{vol_wan:,.0f} 万股；量比 {D['vr']:.2f}×（近10日均量 {v10:,.0f} 万股）</div></div>
    <div class="card"><div class="label">换手率 / 市值</div><div class="val">{D['turn']:.2f}%</div><div class="note">总市值 {D['mcap']:.2f} 亿 ｜ 流通市值 {D['fcap']:.2f} 亿（A 类股本 2.71 亿股）</div></div>
    <div class="card"><div class="label">近10日 / 区间位置</div><div class="val {'up' if (D['chg10'] or 0) >= 0 else 'down'}">{D['chg10']:+.1f}%</div><div class="note">{md(d0)} 前收 {D['K'][-11]['c']:.1f} → {D['c']:.1f}；距上市以来高 {D['dd52']:.1f}%；较 IPO {D['vs_ipo']:+.1f}%</div></div>
    <div class="card"><div class="label">南向资金（{'今日' if D['latest_south'] is not None else md(d1) + ' 缺失'}）</div>{south_kpi}</div>
    <div class="card"><div class="label">沽空（{'今日全日' if D['latest_short'] is not None else md(d1) + ' 缺失'}）</div>{short_kpi}</div>
    <div class="card"><div class="label">技术面</div><div class="val">RSI {D['rsi']:.1f}</div><div class="note">收 {D['c']:.2f} 相对 MA5 {ma_gap5:+.1f}%、MA10 {ma_gap10:+.1f}% ｜ ATR14 {D['atr_pct']:.1f}% ｜ 20日波动率 {D['vol20']:.0f}%</div></div>
    <div class="card"><div class="label">未平仓空仓（{md(ST['oi']['date'])}，人工）</div><div class="val">{ST['oi']['pct']:.2f}%</div><div class="note">{ST['oi']['shares_wan']:,.2f} 万股，平均成本 {ST['oi']['avg_cost']:.2f} 港元，按 {D['c']:.0f} 计空头浮{'亏' if D['c'] >= ST['oi']['avg_cost'] else '盈'}约 {abs(D['c'] / ST['oi']['avg_cost'] - 1) * 100:.0f}%</div></div>
    <div class="card"><div class="label">港股通持股比例（{md(hs['date']) if hs else '—'}，T-2）</div><div class="val up">{hs['ratio']:.2f}%</div><div class="note">{hs['num']:,.2f} 万股 ｜ 市值 {hs['cap']:.2f} 亿港元 ｜ 较5个交易日前 {D['hs_ratio_chg5']:+.2f}pct</div></div>
    <div class="card"><div class="label">创始人 闫俊杰持股</div><div class="val">{ST['holders'][0]['pct']:.2f}%</div><div class="note">{ST['holders'][0]['tag']} ｜ 同股不同权 -W</div></div>
    <div class="card"><div class="label">阿里巴巴持股</div><div class="val">{ST['holders'][1]['pct']:.2f}%</div><div class="note">{ST['holders'][1]['tag']}</div></div>
    <div class="card"><div class="label">总股本 / 类别</div><div class="val">3.5248 亿股</div><div class="note">A 类 2.7138 亿 + B 类 8,110.25 万（B 类全部由闫俊杰与员烨祎持有）</div></div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>股价与成交额 <span>近10个交易日</span></h3><img src="data:image/png;base64,{ch1}"></div>
      <div class="panel"><h3>相对表现 <span>vs 恒指 / 恒生科技</span></h3><img src="data:image/png;base64,{ch4}">
        <div class="kv" style="grid-template-columns:1fr 1fr; margin-top:8px">
          <div class="item"><span>今日 vs 恒生科技</span><b class="{'up' if (D['rel_today'] or 0) >= 0 else 'down'}">{D['rel_today']:+.2f}pct</b></div>
          <div class="item"><span>10日累计 vs 恒生科技</span><b class="{'up' if (D['rel10_tot'] or 0) >= 0 else 'down'}">{D['rel10_tot']:+.2f}pct</b></div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>近10日行情、南向资金与沽空明细 <span>{md(d1)} 为高亮行</span></h3>
        <table>
          <thead><tr><th>日期</th><th>收盘</th><th>涨跌幅</th><th>最高</th><th>最低</th><th>成交额(亿)</th><th>换手率</th><th>南向净买入(亿)</th><th>累计净买(亿)</th><th>沽空金额(亿)</th><th>沽空比率</th><th>连续净买(日)</th></tr></thead>
          <tbody>{table_rows}</tbody>
        </table>
        <div style="font-size:11px;color:#6B7280;margin-top:8px;line-height:1.6">注：南向为港股通成交净买入（证券时报·数据宝 / 格隆汇口径，人工补录）；沽空为全日数据（AAStocks，截至当日 16:25，人工补录）；缺失日期标"未获取到"，不估算；换手率按 A 类股本 2.71 亿股计。</div>
      </div>
      <div class="panel"><h3>沽空趋势 <span>金额柱 / 比率线</span></h3><img src="data:image/png;base64,{ch3}">
        <div class="kv" style="margin-top:6px">
          <div class="item"><span>10日沽空均值</span><b>{f2(D['avg_short'])} 亿</b></div>
          <div class="item"><span>10日沽空比率均值</span><b>{f2(D['avg_sr'])}%</b></div>
          <div class="item"><span>最新 vs 均值</span><b style="color:#B45309">{short_vs}</b></div>
          <div class="item"><span>未平仓空仓占流通股</span><b>{ST['oi']['pct']:.2f}%（{md(ST['oi']['date'])}）</b></div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>南向资金 <span>近10日逐日净买入与累计</span></h3><img src="data:image/png;base64,{ch2}">
        <div class="kv" style="margin-top:6px">
          <div class="item"><span>10日累计净买入</span><b class="up">{f2(D['cum_avail'])} 亿{south_miss_note}</b></div>
          <div class="item"><span>单日最大 / 最小</span><b>{south_mm}</b></div>
        </div>
      </div>
      <div class="panel"><h3>技术指标与关键位 <span>{md(d1)} 收盘</span></h3>
        <div class="kv">
          <div class="item"><span>MA5 / MA10</span><b>{f2(D['MA'][5][-1])} / {f2(D['MA'][10][-1])}</b></div>
          <div class="item"><span>MA20 / MA50 / MA60</span><b>{f2(D['MA'][20][-1])} / {f2(D['MA'][50][-1])} / {f2(D['MA'][60][-1])}</b></div>
          <div class="item"><span>RSI14 / ATR14</span><b>{D['rsi']:.1f} / {D['atr_pct']:.1f}%</b></div>
          <div class="item"><span>MACD DIF / DEA</span><b>{D['dif']:.2f} / {D['dea']:.2f}</b></div>
          <div class="item"><span>20日年化波动率</span><b>{D['vol20']:.0f}%</b></div>
          <div class="item"><span>上市以来区间（{len(D['K'][-250:])} 个交易日）</span><b>{D['lo52']:.2f} – {D['hi52']:,.2f}</b></div>
          <div class="item"><span>距上市以来高 / 较 IPO</span><b><span class="down">{D['dd52']:.1f}%</span> / <span class="{'up' if D['vs_ipo'] >= 0 else 'down'}">{D['vs_ipo']:+.1f}%</span></b></div>
          <div class="item"><span>布林上轨 / 下轨（20日）</span><b>{D['boll_up']:.1f} / {D['boll_dn']:.1f}</b></div>
        </div>
        <div class="levelbox">
          <div class="level res"><b>上方压力（由高到近）</b>{res_txt}</div>
          <div class="level sup"><b>下方支撑（由近到远）</b>{sup_txt}</div>
        </div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>港股通持股趋势 <span>{md(H10[0]['date'])}–{md(H10[-1]['date'])} · 东方财富，T-2 披露</span></h3><img src="data:image/png;base64,{ch5}">
        <div class="kv" style="margin-top:6px">
          <div class="item"><span>最新持股（{md(hs['date'])}）</span><b>{hs['num']:,.2f} 万股</b></div>
          <div class="item"><span>占已发行股本</span><b class="up">{hs['ratio']:.2f}%</b></div>
          <div class="item"><span>持股市值（按 {hs['close']:.2f} 收盘）</span><b>{hs['cap']:.2f} 亿港元</b></div>
          <div class="item"><span>占 A 类股份</span><b>{D['hs_a_ratio']:.2f}%</b></div>
          <div class="item"><span>较 5 个交易日前</span><b class="up">{D['hs_ratio_chg5']:+.2f}pct</b></div>
          <div class="item"><span>最近一期单日变动</span><b>{hs['dv']:+,.2f} 万股</b></div>
        </div>
      </div>
      <div class="panel"><h3>股权结构 <span>占总股本 · 主要股东更新 12/10</span></h3><img src="data:image/png;base64,{ch6}">
        <div style="font-size:11px;color:#6B7280;margin-top:8px;line-height:1.6">总股本 3.5248 亿股：A 类 2.7138 亿股 + B 类 8,110.25 万股（同股不同权 -W）。B 类股份全部由闫俊杰（7,410.25 万股）与联合创始人/总裁员烨祎（700 万股）持有。“其他公众”为 100% 减去各项后的余额。</div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>港股通逐日持股明细 <span>东方财富 · 沪股通 + 深股通合计</span></h3>
        <table>
          <thead><tr><th>日期</th><th>持股(万股)</th><th>占总股本</th><th>较前日(万股)</th><th>持股市值(亿港元)</th><th>收盘价</th><th>当日涨跌</th></tr></thead>
          <tbody>{hgt_rows}</tbody>
        </table>
        <div style="font-size:11px;color:#6B7280;margin-top:8px;line-height:1.6">注：港股通持股为港交所沪深港通持股披露，T-2 滞后，最新披露日 {md(hs['date'])}；占比按已发行股本 3.5248 亿股计；持股市值按披露日收市价计。</div>
      </div>
      <div class="panel"><h3>主要股东 <span>AAStocks 公司资料，更新 2026/12/10</span></h3>
        <div class="kv" style="grid-template-columns:1fr">
          {holders_rows}
          <div class="item"><span>港股通（沪+深，{md(hs['date'])}，T-2）</span><b>{hs['ratio']:.2f}%</b></div>
          <div class="item"><span>员烨祎 · 联合创始人/总裁（B 类 700 万股）</span><b>{ST['yun_pct']:.2f}%</b></div>
          <div class="item"><span>其他公众股东（余额）</span><b>{ST['other_pct']:.2f}%</b></div>
        </div>
        <div style="font-size:11px;color:#6B7280;margin-top:8px;line-height:1.6">注：主要股东为人工维护的静态事实（AAStocks 繁体姓名转简体，与招股文件交叉核对）；港股通为 T-2 披露的动态数据。两者统计日期不同，不构成同一笔股份的重复计算。</div>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="signals">
      <div class="sig bull"><h4 style="color:#B91C1C">▲ 偏多信号（由数据规则生成）</h4><ul>{bull_li}</ul></div>
      <div class="sig bear"><h4 style="color:#047857">▼ 偏空 / 风险信号（由数据规则生成）</h4><ul>{bear_li}</ul></div>
      <div class="sig watch"><h4 style="color:#1D4ED8">◆ 下一交易日关注</h4><ul>{watch_li}</ul></div>
    </div>
  </div>

  <div class="section">
    <div class="grid2">
      <div class="panel"><h3>近10日事件与行情摘要 <span>新闻人工维护（events.json）+ 行情自动摘要</span></h3>
        <div class="events">{ev_html}</div>
      </div>
      <div class="panel"><h3>个股 vs 指数 <span>逐日涨跌幅</span></h3>
        <table>
          <thead><tr><th>日期</th><th>MINIMAX-W</th><th>恒生指数</th><th>恒生科技</th><th>相对恒科</th></tr></thead>
          <tbody>{idx_rows}</tbody>
        </table>
        <div style="font-size:11px;color:#6B7280;margin-top:6px">近10日累计：MINIMAX-W {D['chg10']:+.1f}% ｜ 恒指 {D['rel10'][-1]['h']:+.1f}% ｜ 恒生科技 {D['rel10'][-1]['k']:+.1f}%</div>
      </div>
    </div>
  </div>

  <div class="footer">
    数据说明：行情为腾讯财经日线（前复权，{D['date']} 收盘快照）；成交额/换手率取自日线接口；南向资金为证券时报·数据宝/格隆汇逐日披露的港股通成交净买入（人工字段 manual_daily.json）；沽空金额与比率为 AAStocks 全日数据（截至 16:25，人工字段）；港股通持股为东方财富数据中心（沪深港通持股，T-2）；未平仓空仓、主要股东、股本为人工维护的静态事实；技术指标、均线、关键位、多空信号、涨跌分布均由脚本按数据规则自动计算。缺失字段显示"未获取到"，不估算。图表中红涨绿跌。本看板仅为公开信息整理，不构成投资建议。
  </div>
</div></body></html>"""
out = f"/workspace/mmx/minimax_dashboard_{D['date'].replace('-', '')}.html"
open(out, "w", encoding="utf-8").write(html)
print("dashboard written", out, len(html))
