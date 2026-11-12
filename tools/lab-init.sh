#!/bin/sh
# tools/lab-init.sh <클론 주인> — 이 클론의 주인을 표시하고 커밋 가드 훅을 켠다.
#
#   sh tools/lab-init.sh finance-lab-manager
#   sh tools/lab-init.sh astro-season-bot
#
# .bot-name은 클론마다 다른 로컬 파일이라 .gitignore에 있다. 훅은 이 파일이 없으면
# 아무것도 막지 않으므로, 클론을 새로 만들면 이 스크립트를 한 번 돌린다(D-0044 결정 4).
set -e
name="$1"
if [ -z "$name" ]; then
  echo "사용: sh tools/lab-init.sh <finance-lab-manager|astro-season-bot|coin-bot|quant-bot|recession-bot>" >&2
  exit 2
fi
root=$(git rev-parse --show-toplevel)
printf '%s\n' "$name" > "$root/.bot-name"
git -C "$root" config core.hooksPath "$root/tools/hooks"
echo "ok  $root"
echo "    주인    $name"
echo "    훅      $root/tools/hooks (commit-msg)"
