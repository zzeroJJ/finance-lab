"""C004 자료 해시 검증. data/manifest.yaml의 항목을 data/raw/ 실제 파일과 대조한다.

사용:
    cd <repo>/projects/coin/experiments/C004
    python3 verify_hashes.py            # data_hashes_v2.json에 적힌 C004 자료 9건만
    python3 verify_hashes.py --all      # 매니페스트 전체

파일 해시: 파일 바이트의 sha256.
디렉터리 해시(트리 해시): path 아래 모든 파일을 상대경로 사전순으로 정렬해
"'sha256  상대경로'" 줄을 만들고 개행으로 연결한 문자열의 sha256.
정규화: 상대경로는 '/' 구분자, 파일마다 줄 끝 '\n' 하나, 목록 끝에도 '\n' 하나.
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
MANIFEST = REPO / "data" / "manifest.yaml"


def file_hash(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tree_hash(d):
    lines = []
    for f in sorted(d.rglob("*"), key=lambda x: str(x.relative_to(d))):
        if f.is_file():
            lines.append(file_hash(f) + "  " + f.relative_to(d).as_posix())
    blob = "".join(line + "\n" for line in lines)
    return hashlib.sha256(blob.encode()).hexdigest(), len(lines)


def wanted():
    if "--all" in sys.argv:
        return None
    ids = []
    meta = json.loads((HERE / "data_hashes_v2.json").read_text())
    ids += list(meta["datasets"]) + list(meta["unchanged"])
    return set(ids)


def main():
    only = wanted()
    txt = MANIFEST.read_text()
    ok = bad = 0
    for m in re.finditer(r"  - id: (\S+)\n(.*?)(?=\n  - id: |\Z)", txt, re.S):
        uid, body = m.group(1), m.group(2)
        if only is not None and uid not in only:
            continue
        p = re.search(r"path: (\S+)", body)
        h = re.search(r'sha256: "?([0-9a-f]{64})', body)
        if not (p and h):
            continue
        target = REPO / p.group(1)
        if not target.exists():
            print(f"MISSING {uid} {p.group(1)}")
            bad += 1
            continue
        if target.is_dir():
            got, n = tree_hash(target)
            extra = f" files={n}"
        else:
            got, extra = file_hash(target), ""
        if got == h.group(1):
            print(f"OK  {uid}{extra}")
            ok += 1
        else:
            print(f"BAD {uid}{extra}\n    manifest {h.group(1)}\n    actual   {got}")
            bad += 1
    print(f"\n{ok} ok, {bad} bad")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
