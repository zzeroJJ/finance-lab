from pathlib import Path
p = Path('projects/recession/experiments/r019/run.py')
s = p.read_text(encoding='utf-8')
old = '''    d_mdd = ful["mdd_b0"] - ful["mdd"]          # 양수면 낙폭 개선(%p)'''
new = '''    # MDD 는 부호 있는 값(예: -45.6). 개선 = 낙폭 크기 감소 = |MDD(B0)| - |MDD(규칙)|.
    # 사전등록 §3 의 "MDD(B0) - MDD(규칙)" 는 낙폭을 크기로 읽는 관례를 따른 표기다.
    d_mdd = abs(ful["mdd_b0"]) - abs(ful["mdd"])'''
assert old in s
p.write_text(s.replace(old, new), encoding='utf-8')
print('patched')
