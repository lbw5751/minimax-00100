# 小白版：把盯盘页放到 GitHub Pages，在微信里打开

> 目标：得到一个固定网址，形如 `https://<你的用户名>.github.io/minimax-00100/`，每个交易日 17:30 自动更新，微信里点开就能看。
> 全程约 10 分钟，只需要一个 GitHub 账号和能打开 github.com 的网络。

---

## 开始前，先记住 3 件事

1. **仓库要选 Public（公开）**。GitHub 免费版的 Pages 只支持公开仓库；私有仓库要付费套餐。我们的页面里只有公开行情数据，没有你的个人信息。
2. **不要用网页密码登录 Git**。GitHub 从 2021 年起就禁止用账号密码 push，必须用「个人令牌（token）」，下面会教怎么生成。
3. **不需要再敲 `git branch -M main`**。本地分支已经叫 main，且 `gh-pages` 分支我也已经提前建好了（否则 Pages 下拉框里选不到它）。

---

## 第 1 步：新建一个空仓库（网页点 5 下）

1. 浏览器打开 <https://github.com/new>（或登录后点右上角 `+` → **New repository**）
2. **Repository name** 填：`minimax-00100`
3. **Description** 可以不填
4. 选 **Public**
5. 下面的 **Add README**、**Add .gitignore**、**Choose a license** 全都不勾（要一个空仓库）
6. 点绿色按钮 **Create repository**

建好后会看到一个 "Quick setup" 页面，页面上那几行 `git remote add origin ...` 的命令**先别照着敲**，先看第 2 步。

---

## 第 2 步：复制仓库地址

在仓库首页，点绿色 **Code** 按钮 → 选 **HTTPS** → 点复制，得到形如：

```
https://github.com/你的用户名/minimax-00100.git
```

---

## 第 3 步：把代码推上去（二选一）

### 方式 A：推荐。你只负责复制，我在这边帮你推

代码在沙箱的 `/workspace/mmx` 里，不在你电脑上，所以最省事的是我直接推：

1. 生成一个只能推这一个仓库、7 天过期的令牌：
   - 点 GitHub 右上角**头像** → **Settings**
   - 左侧最下面 **Developer settings**
   - 左侧 **Personal access tokens** → **Fine-grained tokens** → 右上 **Generate new token**
   - **Token name**：`mmx-push`
   - **Expiration**：`7 days`
   - **Resource owner**：选你自己的账号
   - **Repository access**：选 **Only select repositories** → 下拉选 `minimax-00100`
   - **Permissions** → **Repository permissions** → **Contents** → Access 选 **Read and write**
   - 点 **Generate token** → 复制那串 `github_pat_` 开头的字符串（只显示这一次，先粘到记事本）
2. 把这两样发给我：**仓库地址** + **令牌**
3. 我执行 `bash push_github.sh <仓库地址> <令牌>`，会把 `main` 和 `gh-pages` 两个分支一起推上去，然后回你一句「推完了」
4. **推完立刻删令牌**：GitHub → 头像 → Settings → Developer settings → Fine-grained tokens → 点 `mmx-push` → **Delete**

> 安全说明：这个令牌只对 `minimax-00100` 这一个仓库有效，7 天后自动失效，用完就删。不要把它贴到别的地方。

### 方式 B：你在自己电脑上推（不想给令牌就走这条）

1. 下载附件 `minimax-00100-github.zip`，解压得到 `mmx` 文件夹（里面能看到隐藏的 `.git` 文件夹就对了）
2. 打开终端：
   - Windows：进到 `mmx` 文件夹，在地址栏输入 `cmd` 回车（或在文件夹空白处右键 → 在终端中打开）
   - Mac：终端里 `cd` 到解压出来的 `mmx` 目录
3. 逐行执行（整行复制即可）：

```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"
git remote add origin https://github.com/你的用户名/minimax-00100.git
git push -u origin main
git push origin gh-pages
```

4. 弹窗要账号密码时：**用户名**填 GitHub 用户名，**密码**填方式 A 里生成的那种 `github_pat_...` 令牌（不是网页登录密码）
5. 看到 `main -> main` 和 `gh-pages -> gh-pages` 就成功了

> 报 `remote origin already exists`：先 `git remote remove origin` 再重新执行 add 那一行。
> 电脑上没装 Git：装一个 [Git for Windows](https://git-scm.com/download/win)（一路下一步即可），Mac 首次运行 `git` 会提示装命令行工具，点安装。

---

## 第 4 步：打开 Pages（网页 4 下）

1. 打开仓库页面 → 点顶部 **Settings**（是仓库的 Settings，不是右上角账号的 Settings）
2. 左侧栏找到 **Pages**（在 "Code, planning, and automation" 分组里）
3. **Build and deployment** → **Source** 下拉：选 **Deploy from a branch**
4. **Branch** 下拉：选 **`gh-pages`**，右侧目录保持 **`/ (root)`** → 点 **Save**

保存后页面会提示部署中。**等 1–10 分钟**再刷新，顶部出现：

```
Your site is live at https://你的用户名.github.io/minimax-00100/
```

点 **Visit site** 验证能打开，就成功一半了。

> 下拉框里**看不到 gh-pages** = 第 3 步没把 gh-pages 推上去，回去再执行一次 `git push origin gh-pages`。
> 点开显示 404 = 一般是还没部署完，等几分钟刷新；超过 1 小时还是 404 再检查分支是否选对。

---

## 第 5 步：在微信里打开

1. 直接打开根网址，**不用加任何后缀**：

```
https://你的用户名.github.io/minimax-00100/
```

2. 微信里：**我 → 文件传输助手**，把链接发给自己（或直接发给要看的人）；想让人扫码就搜"草料二维码"之类的把链接转成二维码
3. 点开链接即可：6 个 Tab（首页 / 行情 / 资金 / 持股 / 沽空 / 信号）都能点，往下能进 100 日 K 线等 5 个详情页
4. 想收藏：点开后右上角 `…` → 在默认浏览器打开 / 收藏；安卓右上角 `⋮`

**为什么不用再改 `?v=日期`**：`dist/index.html` 是一个极小的跳转页，每次打开都会带上**当前时间戳**跳到真正的页面 `live.html?v=<毫秒时间戳>`。网址每次都不同，微信缓存自然拦不住——所以收藏/发送的根链接永远是最新数据。

---

## 第 6 步：确认自动更新在跑

1. 打开仓库 → 顶部 **Actions** 标签
2. 左侧应能看到 **daily-brief**（我们提交的定时任务），它会在**每个交易日 17:30（北京时间）**自动跑一遍
3. 想立刻验证：点 **daily-brief** → 右上 **Run workflow** → **Run workflow**，等 1–2 分钟
4. 点进最新一次运行，看两个关键步骤是否绿色通过：
   - 「抓数 + 重建看板与小程序 + 刷新 dist/index.html」
   - 「发布 dist 到 GitHub Pages」
5. 跑完后刷新你的 Pages 网址，应该就是最新交易日的数据；仓库里 **gh-pages** 分支也会多一条发布记录

> 首次使用可能需要点一下绿色 **I understand my workflows, go ahead and enable them** 之类的确认。
> GitHub 的定时任务有几分钟到十几分钟的延迟，属正常。

---

## 常见报错对照表

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 打开网址 404 / "There isn't a GitHub Pages site here" | 还在部署 / 分支没选对 / 仓库是私有 | 等 1–10 分钟刷新；确认 Settings → Pages 里 Branch 是 `gh-pages` + `/ (root)`；确认仓库是 Public |
| Pages 的 Branch 下拉里没有 gh-pages | 分支还没推到远端 | 再执行 `git push origin gh-pages`（或走方式 A 让我推） |
| push 报 `Authentication failed` / `Support for password authentication was removed` | 用了网页密码 | 用 `github_pat_` 令牌当密码；或改用 `git remote set-url origin https://github.com/用户名/仓库.git` 后重试并输入令牌 |
| push 报 `remote origin already exists` | 已经加过 origin | `git remote remove origin` 后重新 `git remote add origin <url>` |
| Actions 里 git push 报 403 / 权限不足 | 仓库的 Workflow 权限是只读 | 仓库 Settings → **Actions** → **General** → **Workflow permissions** → 选 **Read and write permissions** → Save → 重新 Run workflow |
| 微信里看到的还是旧数据 | 微信缓存了旧页面 | 关掉页面重新从根链接打开（根页每次都会带新时间戳跳到最新）；仍不行则等 10 分钟后 GitHub Pages 缓存过期 |
| 国内偶尔打得慢 / 打不开 | github.io 走海外线路 | 刷新几下或在浏览器打开；确实打不开可用备用托管（见下） |
| Actions 的每日定时没跑 | 仓库 60 天无提交 GitHub 会自动暂停定时任务（我们每天有提交，正常不会触发） | Actions → daily-brief 页面点 **Enable workflow**；或手动 Run workflow |

---

## 可选备用：Cloudflare Pages（如果 github.io 在你网络里打不开）

免费注册 Cloudflare → 左侧 **Workers & Pages** → **Create** → **Pages** → 选 **Upload assets**，把本地 `mmx/dist` 文件夹拖进去上传 → 得到一个 `https://<项目名>.pages.dev` 的固定网址，同样在微信里能打开，且国内访问通常更快。需要的话我按同样的方式写一份步骤。

---

## 最后走一遍检查清单

- [ ] 仓库 `minimax-00100` 已建好（Public、空仓库）
- [ ] `main` 和 `gh-pages` 两个分支都已在远端
- [ ] 仓库 Settings → Pages → Source = Deploy from a branch，Branch = gh-pages / (root)，已点 Save
- [ ] `https://<用户名>.github.io/minimax-00100/` 能打开
- [ ] 直接打开根网址在微信里成功看到最新数据
- [ ] Actions 里 daily-brief 运行成功（绿色）
- [ ] 令牌 `mmx-push` 已删除

---

> 以上为公开信息整理，不构成投资建议。
