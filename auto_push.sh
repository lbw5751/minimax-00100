#!/usr/bin/env bash
# 自动推送：把 /workspace/mmx 的改动推到 GitHub main（push 后 GitHub Actions 会自动重建并发布 Pages）
# 令牌来源（按顺序）：环境变量 GH_PUSH_TOKEN -> /workspace/mmx/.push_token（已在 .gitignore 中，不会进仓库）
set -uo pipefail
cd /workspace/mmx

REPO="https://github.com/lbw5751/minimax-00100.git"
TOKEN="${GH_PUSH_TOKEN:-}"
if [ -z "$TOKEN" ] && [ -f .push_token ]; then TOKEN="$(tr -d ' \n\r' < .push_token)"; fi
if [ -z "$TOKEN" ]; then echo "✗ 未找到推送令牌（GH_PUSH_TOKEN 或 .push_token）"; exit 3; fi
AUTH="https://x-access-token:${TOKEN}@github.com/lbw5751/minimax-00100.git"
DAY="$(TZ=Asia/Shanghai date +%F)"
G() { git -c http.sslVerify=false "$@"; }

# 1) 取远端最新 main（沙箱到 GitHub 偶发 TLS 中断，重试）
ok=0
for i in 1 2 3 4 5; do
  if out=$(G fetch "$AUTH" main 2>&1); then ok=1; break; fi
  echo "fetch 失败(第 $i 次)：$(echo "$out" | sed -E 's/github_pat_[A-Za-z0-9_]+/***/g' | tail -1)"
  sleep 3
done
[ "$ok" = 1 ] || { echo "✗ fetch 失败，放弃推送"; exit 1; }

# 2) 本地有改动就先提交
G add -A
if ! G diff --cached --quiet; then
  G -c user.name="MCode" -c user.email="mcode@local" commit -q -m "daily update $DAY"
  echo "已提交本地改动：daily update $DAY"
fi

# 3) 把工作区内容“搬”到远端最新之上（以本地重建结果为准，不产生冲突）
G reset --soft FETCH_HEAD >/dev/null
if ! G diff --cached --quiet; then
  G -c user.name="MCode" -c user.email="mcode@local" commit -q -m "daily update $DAY"
  echo "已基于远端最新提交：daily update $DAY"
else
  echo "与远端一致，无需新提交"
fi

# 4) 推送（重试）
for i in 1 2 3 4 5 6; do
  if out=$(G push "$AUTH" main:main 2>&1); then
    echo "✓ 已推送 main（GitHub Actions 将自动重建并发布 Pages，约 1–2 分钟）"
    exit 0
  fi
  echo "push 第 $i 次失败：$(echo "$out" | sed -E 's/github_pat_[A-Za-z0-9_]+/***/g' | tail -1)"
  sleep 3
done
echo "✗ 推送失败（试了 6 次）"
exit 1
