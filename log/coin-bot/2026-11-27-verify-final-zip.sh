#!/bin/bash
# 최종 zip(dist/coin-frontier.zip)을 새 폴더에 풀어 실제로 돌린다. 시각을 그대로 찍는다.
set -u
HOME_DIR=/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc
ZIP="$HOME_DIR/dist/coin-frontier.zip"
WORK=/tmp/cf5
rm -rf "$WORK"
mkdir -p "$WORK"
date '+%F %T start'
unzip -q "$ZIP" -d "$WORK"
echo "unzip_rc=$?"
date '+%F %T unzipped'
find "$WORK/coin-frontier" -name '__pycache__' -o -name '*.pyc' | wc -l
ls "$WORK/coin-frontier/cache/raw" "$WORK/coin-frontier/cache/raw/books" "$WORK/coin-frontier/cache/raw/um/fr" | wc -l
cd "$WORK/coin-frontier"
date '+%F %T doctor'
uv run --quiet --with 'pandas==3.1.1' --with 'numpy==2.4.6' python run.py --doctor; echo "doctor_rc=$?"
date '+%F %T check1'
uv run --quiet --with 'pandas==3.1.1' --with 'numpy==2.4.6' python run.py --check; echo "check1_rc=$?"
date '+%F %T check2'
uv run --quiet --with 'pandas==3.1.1' --with 'numpy==2.4.6' python run.py --check; echo "check2_rc=$?"
date '+%F %T run'
rm -rf results
uv run --quiet --with 'pandas==3.1.1' --with 'numpy==2.4.6' python run.py > /tmp/cf5_run.log 2>&1; echo "run_rc=$?"
date '+%F %T run_done'
md5sum results/results.json results/coin-frontier.html
ls results/extra charts 2>/dev/null
date '+%F %T missing_file_test'
rm -f cache/raw/books/C022.csv
uv run --quiet --with 'pandas==3.1.1' --with 'numpy==2.4.6' python run.py; echo "missing_rc=$?"
date '+%F %T end'
