#!/bin/bash
# zip을 새 폴더에 풀고, extra json 은 남긴 채 산출물만 지우고 돌린다.
set -u
WORK=/tmp/cf7
rm -rf "$WORK"
mkdir -p "$WORK"
unzip -q /home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/coin-frontier.zip -d "$WORK"
cd "$WORK/coin-frontier"
uv venv .venv >/dev/null 2>&1
uv pip install --python .venv/bin/python -r requirements.txt >/dev/null 2>&1; echo "install_rc=$?"
date '+%F %T run'
rm -f results/results.json results/coin-frontier.html
rm -rf charts
.venv/bin/python run.py > /tmp/cf7_run.log 2>&1; echo "run_rc=$?"
date '+%F %T run_done'
md5sum results/results.json results/coin-frontier.html
ls results/extra charts
date '+%F %T end'
