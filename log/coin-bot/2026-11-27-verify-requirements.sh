#!/bin/bash
# requirements.txt 그대로 설치가 되는지, 그 환경에서 run.py 전체가 도는지 본다.
set -u
WORK=/tmp/cf6
rm -rf "$WORK"
mkdir -p "$WORK"
unzip -q /home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/coin-frontier.zip -d "$WORK"
cd "$WORK/coin-frontier"
date '+%F %T venv'
uv venv .venv >/dev/null 2>&1; echo "venv_rc=$?"
date '+%F %T install'
uv pip install --python .venv/bin/python -r requirements.txt 2>&1 | tail -6
echo "install_rc=$?"
cat requirements.txt
date '+%F %T run'
rm -rf results charts
.venv/bin/python run.py > /tmp/cf6_run.log 2>&1; echo "run_rc=$?"
date '+%F %T run_done'
tail -6 /tmp/cf6_run.log
ls results charts
md5sum results/results.json results/coin-frontier.html
date '+%F %T end'
