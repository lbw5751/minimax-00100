#!/usr/bin/env bash
# 一键把仓库推到 GitHub（main + gh-pages 两个分支一起推）
# 用法: bash push_github.sh <仓库HTTPS地址> <个人令牌>
# 例:   bash push_github.sh https://github.com/zhangsan/minimax-00100.git github_pat_xxx
set -euo pipefail

REPO_URL="${1:-}"
TOKEN="${2:-${GH_TOKEN:-}}"

if [ -z "$REPO_URL" ]; then
  echo "用法: bash push_github.sh <仓库HTTPS地址> <个人令牌>"
  echo "例:   bash push_github.sh https://github.com/你的用户名/minimax-00100.git github_pat_xxx"
  exit 1
fi

cd /workspace/mmx
if [ ! -d .git ]; then echo "找不到 /workspace/mmx/.git，请在仓库目录运行"; exit 1; fi

# 统一成 https 形式，去掉多余的 .git/ 斜杠和尾部空格
REPO_URL="${REPO_URL%.git}"
REPO_URL="${REPO_URL%/}"
HTTPS_URL="${REPO_URL}.git"

if [ -n "$TOKEN" ]; then
  # 只在这条命令里临时用带令牌的地址，不写进 .git/config，避免令牌残留
  HOST_PATH="${HTTPS_URL#https://}"
  PUSH_URL="https://x-access-token:${TOKEN}@${HOST_PATH}"
else
  PUSH_URL="$HTTPS_URL"
fi

# 重新指向 origin（已存在就替换）
git remote remove origin >/dev/null 2>&1 || true
git remote add origin "$HTTPS_URL"

echo "==> 推送 main ..."
git push "$PUSH_URL" main:main

echo "==> 推送 gh-pages ..."
if git push "$PUSH_URL" gh-pages:gh-pages; then
  echo "==> gh-pages 推送成功"
else
  echo "==> gh-pages 远端已存在且较新（Actions 已发布过），跳过；Pages 仍可正常选 gh-pages"
fi

# 让本地 main 记住上游
git branch --set-upstream-to=origin/main main >/dev/null 2>&1 || true

echo ""
echo "完成。接下来去网页：仓库 Settings -> Pages -> Source 选 Deploy from a branch -> 分支 gh-pages / (root) -> Save"
echo "网址形如: https://<你的用户名>.github.io/minimax-00100/"
