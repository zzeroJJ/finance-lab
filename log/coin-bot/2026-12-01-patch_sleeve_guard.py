from pathlib import Path

p = Path('/home/rakazo/tmp/cf_v8/coin-frontier/sleeve.py')
src = p.read_text(encoding='utf-8')
old = "    short = span < 400\n"
new = ("    cover = int((P['close'].notna().sum() >= 400).sum())   # 400일 이상 관측이 있는 종목\n"
       "    short = cover < 0.9 * n_sym   # 지수 폭이 아니라 종목별 관측 길이로 판정한다\n")
if old not in src:
    raise SystemExit('target line not found')
if 'cover' in src:
    raise SystemExit('already patched')
src = src.replace(old, new, 1)
src = src.replace("                symbols=int(P['close'].shape[1]),",
                  "                symbols=int(P['close'].shape[1]), cover400=cover,", 1)
p.write_text(src, encoding='utf-8')
print('patched', p)
