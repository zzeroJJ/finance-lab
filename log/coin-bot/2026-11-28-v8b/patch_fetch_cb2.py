"""fetch.py: DAY 는 밀리초인데 Coinbase 에서 초로 썼다. 하루(86400초)로 고친다."""
from pathlib import Path

p = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier/fetch.py')
s = p.read_text(encoding='utf-8')

old = """def _cb_start(last):
    \"\"\"마지막 날 다음 날 00:00 UTC. 서버 시계보다 앞서면 하루 전으로 당긴다.\"\"\"
    t = calendar.timegm(time.strptime(last, '%Y-%m-%d')) + DAY
    now = int(time.time())
    if t > now:
        t = max(0, now - DAY)
    return time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(t))"""
new = """def _cb_start(last):
    \"\"\"마지막 날 다음 날 00:00 UTC. DAY 는 밀리초라 여기서는 86400초를 쓴다.\"\"\"
    t = calendar.timegm(time.strptime(last, '%Y-%m-%d')) + 86400
    return time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(t))


def _cb_is_future(iso):
    t = calendar.timegm(time.strptime(iso, '%Y-%m-%dT%H:%M:%SZ'))
    return t > time.time()"""
assert old in s
s = s.replace(old, new, 1)

old = """    start = _cb_start(last)
    for _ in range(10):
        got = _cb_candles(product, start)"""
new = """    start = _cb_start(last)
    if _cb_is_future(start):
        return 0
    for _ in range(10):
        got = _cb_candles(product, start)"""
assert old in s
s = s.replace(old, new, 1)

old = """        last = time.strftime('%Y-%m-%d', time.gmtime(int(new[-1][0])))
        start = _cb_start(last)"""
new = """        last = time.strftime('%Y-%m-%d', time.gmtime(int(new[-1][0])))
        start = _cb_start(last)
        if _cb_is_future(start):
            break"""
assert old in s
s = s.replace(old, new, 1)

p.write_text(s, encoding='utf-8')
print('ok')
