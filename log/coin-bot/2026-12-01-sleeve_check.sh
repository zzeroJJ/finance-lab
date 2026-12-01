#!/bin/bash
set -e
SCR=/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/tmp/sl_check
ENG=/home/rakazo/tmp/cf_v8/coin-frontier
rm -rf "$SCR"
mkdir -p "$SCR/cache"
cp "$ENG/sleeve.py" "$ENG/config.py" "$SCR/"
ln -s "$ENG/cache/raw" "$SCR/cache/raw"
cd "$SCR"
/home/rakazo/venv/bin/python sleeve.py 2>&1 | tail -12
echo "==== files written ===="
ls cache/computed
echo "==== holdings at panel end ===="
cat cache/computed/sleeve_latest.csv
echo "==== verified file (unchanged expected) ===="
ls -la "$ENG/results/sleeve_latest.csv"
