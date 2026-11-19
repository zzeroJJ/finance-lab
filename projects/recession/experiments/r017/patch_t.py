from pathlib import Path
p = Path('projects/recession/experiments/r017/run_daily.py')
s = p.read_text(encoding='utf-8')

old_sig = '''def nw_tstat(x, e, lag):
    """b = x'e / x'x 의 HAC t. e는 잔차."""
    xx = np.dot(x, x)
    b = np.dot(x, e) / xx'''
new_sig = '''def nw_tstat(x, e, b, lag):
    """주어진 b에 대한 HAC t. e는 잔차, x는 부분회귀 잔차."""
    xx = np.dot(x, x)'''
assert old_sig in s
s = s.replace(old_sig, new_sig)

old_ret = '''    se = math.sqrt(max(s, 1e-18)) / xx
    return b, b / se'''
new_ret = '''    se = math.sqrt(max(s, 1e-18)) / xx
    return b / se'''
assert old_ret in s
s = s.replace(old_ret, new_ret)

old_call = '''    e = ry - b * rf
    _, t = nw_tstat(rf, e, NW_LAG)'''
new_call = '''    e = ry - b * rf
    t = nw_tstat(rf, e, b, NW_LAG)'''
assert old_call in s
s = s.replace(old_call, new_call)

p.write_text(s, encoding='utf-8')
print('patched')
