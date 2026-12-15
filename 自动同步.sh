#!/bin/sh
# 用法：./自动同步.sh "提交说明"
cd "$(dirname "$0")" || exit 1
MSG="${1:-同步：$(date '+%Y-%m-%d %H:%M')}"
git add -A
if git diff --cached --quiet; then
  echo "没有变更，仅尝试推送"
else
  git commit -q -m "$MSG"
  echo "已提交 $(git rev-parse --short HEAD)"
fi
timeout 120 git push origin HEAD
