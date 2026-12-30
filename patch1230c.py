p='/workspace/mmx/intraday_1230close.py'
s=open(p).read()
s=s.replace('(round(lo, 1), "今低 %.1f" % lo, "#B42318")', '(182.4, "今低 182.4", "#B42318")')
s=s.replace('ann(lo_i, min(p), lo_i-100, 176.2, "14:33 低 182.4（-19.79%）", color=DN, fs=7.4)', 'ann(lo_i, min(p), lo_i-116, 176.2, "14:33 低 182.4（-19.79%，分时最低收盘 182.6）", color=DN, fs=7.4)')
s=s.replace('ann(idx[\'15:04\'], p[idx[\'15:04\']], 250, 196.5, "尾盘 15:00 后 187.3 → 191.3 反抽\\n收 190.6，竞价 32.5 万股 @191.0 收 191.0", color=INK, fs=7.3)', 'ann(idx[\'15:04\'], p[idx[\'15:04\']], 236, 177.2, "尾盘 15:00 后 187.3 → 191.3 反抽\\n收 190.6，竞价 32.5 万股 @191.0 收 191.0", color=INK, fs=7.3)')
s=s.replace('最低 {lo:.1f}（{lopct:.2f}%）', '最低 182.4（-19.79%）')
open(p,'w').write(s)
