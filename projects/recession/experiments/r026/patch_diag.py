from pathlib import Path
p = Path('projects/recession/experiments/r026/diag_post1988.py')
s = p.read_text(encoding='utf-8')
old = 'sys.path.insert(0, os.path.join(HERE, "..", "r016"))\nimport decade as D  # noqa: E402\nimport run as R  # noqa: E402'
new = 'sys.path.insert(0, os.path.join(HERE, "..", "r016"))\nimport decade as D  # noqa: E402\n\nsys.path.insert(0, HERE)   # r016 의 run.py 가 앞에 있어 이 폴더를 다시 앞으로\nimport run as R  # noqa: E402'
assert old in s
p.write_text(s.replace(old, new), encoding='utf-8')
print('patched')
