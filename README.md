# MINIMAX-W（00100.HK）盯盘看板 / 小程序

> **线上地址（可在微信打开）**：<https://lbw5751.github.io/minimax-00100/> —— 直接打开就是最新，不用改后缀：根页 `dist/index.html` 是跳转页，每次打开都带当前时间戳跳到 `live.html?v=<now>`，绕过微信缓存。
> 更新方式：每个交易日 17:30（北京时间）GitHub Actions 自动抓数→重建→发布；推送到 `main` 也会触发一次重建。

数据驱动的盯盘产物：**一份共享数据层 + 两个渲染脚本**，每个交易日收盘后一条命令即可全部刷新。

## 目录

| 文件 | 作用 |
|---|---|
| `daily_fetch.py` | 抓数（腾讯日线/指数、东财港股通持股）+ 交易日校验 + 重建 + 刷新发布包 |
| `brief_data.py` | 数据层：均线/RSI/ATR/MACD/波动率/布林、相对表现、连买天数、关键位、多空信号（规则）、涨跌分布；静态事实 STATIC |
| `build_dashboard.py` | 生成桌面看板 `minimax_dashboard_<YYYYMMDD>.html`（1480px） |
| `build_miniapp.py` | 生成手机小程序 `minimax_miniapp.html`（430px，单文件自包含，含 5 个下钻详情页） |
| `dist/index.html` | 发布包（= 小程序），拖到 Cloudflare Pages / GitHub Pages / COS 即可在微信打开 |
| `manual_daily.json` | 人工字段：南向逐日净买入 south、沽空金额 short、沽空比率 sr（没有自动接口，逐日补录） |
| `events.json` | 新闻事件（date + text），供时间线展示；未填的日期自动生成"行情摘要" |
| `shot.py` / `shot_miniapp.py` | Playwright 截图校验（非必需） |
| `DEPLOY_GUIDE.md` | 微信打开 + 发布 + 每日更新操作手册 |

## 每天怎么用

```bash
pip install -r requirements.txt
python3 daily_fetch.py --rebuild
```

- 脚本先抓当天数据，`daily.json` 里 `is_fresh=true` 表示行情已更新到今天。
- 缺失的人工字段在页面上显示**未获取到**（不估算），并在命令输出里 ⚠ 提示。
- 重建后自动把 `minimax_miniapp.html` 复制为 `dist/index.html`。

## 自动更新

- **本仓库的 GitHub Actions**（`.github/workflows/daily.yml`）：每个工作日 09:30 UTC（17:30 HKT）自动跑 `daily_fetch.py --rebuild`，提交回仓库并把 `dist/` 发布到 `gh-pages` 分支。开启方式：仓库 Settings → Pages → Source 选 `gh-pages`。
- 也可以交给 MCode 定时任务（每个交易日 17:30）：由 Agent 抓数、补录南向/沽空、补新闻后再重建并推送。

## 在微信里打开

1. 把 `dist/` 目录发布到静态托管：Cloudflare Pages（拖拽）最快；国内稳定用备案域名 + 腾讯云 COS/CDN。
2. 链接发微信 / 生成二维码即可打开；根链接固定不变（页面自带跳转 + 时间戳参数，微信缓存不会挡住更新）。
3. 想要"小程序"身份（可搜索、我的小程序、订阅消息）：需企业/个体户主体，走 web-view 内嵌 dist；详见 `DEPLOY_GUIDE.md`。

## 口径说明

- 港股通持股为 T-2 披露（东方财富），最新披露日会晚两天；接口只保留最近约 58 个交易日的滚动窗口（最早日期随日期推移）。
- 南向净买入来自证券时报·数据宝 / 格隆汇逐日披露；全日沽空来自 AAStocks（16:25 后）；两者均为人工字段。
- 多空信号、关键位、涨跌分布均由脚本按数据规则生成；目标价、股东结构、未平仓空仓等为人工维护的静态事实（见 `brief_data.STATIC`）。

以上为公开信息整理，不构成投资建议。
