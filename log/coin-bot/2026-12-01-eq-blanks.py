import csv
from pathlib import Path
p = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/knowledge/board/equity_daily.csv')
rows = list(csv.reader(open(p, encoding='utf-8')))
head = rows[0]
body = rows[1:]
for i, c in enumerate(head):
    vals = [r[i] for r in body]
    blanks = sum(1 for v in vals if v.strip() == '')
    first = next((body[j][0] for j in range(len(body)) if body[j][i].strip()), '')
    print(f'{c:8s} blank={blanks:5d} first_value_date={first}')
