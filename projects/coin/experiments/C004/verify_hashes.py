"""C004 자료 해시 검증. data/manifest.yaml의 항목을 data/raw/ 실제 파일과 대조한다.

사용:
    cd <repo>/projects/coin/experiments/C004
    python3 verify_hashes.py            # data_hashes_v2.json에 적힌 C004 자료 9건만
    python3 verify_hashes.py --all      # 매니페스트 전체
    python3 verify_hashes.py --manifest <경로>   # 다른 매니페스트로 시험(자체 점검용)

파일 해시: 파일 바이트의 sha256.
디렉터리 해시(트리 해시): path 아래 모든 파일을 상대경로 사전순으로 정렬해
"'sha256  상대경로' 줄을 만들고 개행으로 연결한 문자열의 sha256.
정규화: 상대경로는 '/' 구분자, 파일마다 줄 끝 '\n' 하나, 목록 끝에도 '\n' 하나.

보고 규칙 (2026-11-13 강화):
  - 항목 수를 먼저 센다. 해시 검사 건수와 총 항목 수를 마지막 줄에 함께 찍는다.
  - '  - id:'의 들여쓰기가 정확히 두 칸이 아니면 BAD-INDENT로 센다.
    (afe57cd의 unrate_fred가 열 0에 들어가 매니페스트 전체가 YAML로 안 읽혔는데,
     이 스크립트가 그 항목을 조용히 건너뛰어 '28 ok'로 보고했다.)
  - path나 sha256이 없어 검사할 수 없는 항목은 SKIP(검증 안 함)으로 센다. 조용히 넘기지 않는다.
  - PyYAML이 있으면 yaml.safe_load로 다시 읽어 항목 수가 같은지 본다. 없으면 그 사실을 찍는다.
  - 종료 코드: bad나 구조 이상이 있으면 1, 매니페스트가 없으면 2,
    --all에서 skip이 1건이라도 있으면 1.
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
MANIFEST = REPO / "data" / "manifest.yaml"

ITEM = re.compile(r"(?m)^([ \t]*)- id: (\S*)[ \t]*$")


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


def parse_items(txt):
    """들여쓰기와 무관하게 '- id:' 항목을 전부 집는다. (id, indent, body) 목록."""
    ms = list(ITEM.finditer(txt))
    items = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        items.append((m.group(2), m.group(1), txt[m.end():end]))
    return items


def yaml_count(path):
    """PyYAML이 있으면 datasets 항목 수를 돌려준다. 없으면 None. 실패는 문자열로."""
    try:
        import yaml
    except ImportError:
        return None
    try:
        doc = yaml.safe_load(path.read_text())
    except Exception as e:  # 파싱 실패 자체가 구조 이상이다
        return "PARSE-FAIL " + type(e).__name__ + ": " + str(e)
    if not isinstance(doc, dict) or not isinstance(doc.get("datasets"), list):
        return "NO-DATASETS-KEY"
    return len(doc["datasets"])


def main():
    args = sys.argv[1:]
    manifest = MANIFEST
    if "--manifest" in args:
        manifest = pathlib.Path(args[args.index("--manifest") + 1]).expanduser()
    if not manifest.exists():
        print("매니페스트 없음: " + str(manifest))
        return 2
    only = wanted()
    txt = manifest.read_text()
    items = parse_items(txt)

    ok = bad = skip = 0
    structural = 0

    for uid, indent, body in items:
        if only is not None and uid not in only:
            continue
        if indent != "  ":
            print("BAD-INDENT " + uid + " 들여쓰기 " + str(len(indent))
                  + "칸 (기대 2칸). YAML 파서가 파일 전체를 거부하고 이 스크립트도 건너뛴다.")
            structural += 1
            continue
        p = re.search(r"path: (\S+)", body)
        h = re.search(r'sha256: "?([0-9a-f]{64})', body)
        if not (p and h):
            why = "path 없음" if not p else "sha256 없음"
            print("SKIP " + uid + " (" + why + ") 검증 안 함")
            skip += 1
            continue
        target = REPO / p.group(1)
        if not target.exists():
            print("MISSING " + uid + " " + p.group(1))
            bad += 1
            continue
        if target.is_dir():
            got, n = tree_hash(target)
            extra = " files=" + str(n)
        else:
            got, extra = file_hash(target), ""
        if got == h.group(1):
            print("OK  " + uid + extra)
            ok += 1
        else:
            print("BAD " + uid + extra + "\n    manifest " + h.group(1)
                  + "\n    actual   " + got)
            bad += 1

    total = len(items)
    checked = ok + bad
    if only is not None:
        sel = sum(1 for uid, _, _ in items if uid in only)
        print("\n대상 " + str(len(only)) + "건 중 매니페스트에 있는 항목 " + str(sel) + "건")
    print("\n" + str(ok) + " ok, " + str(bad) + " bad, " + str(skip)
          + " skip (항목 " + str(total) + "건, 해시 검사 " + str(checked) + "건)")
    if structural:
        print("구조 이상 " + str(structural) + "건. 매니페스트를 YAML로 온전히 읽을 수 없다.")

    yc = yaml_count(manifest)
    if yc is None:
        print("구조 교차 검사: PyYAML 없음. 정규식 열거만 했다(항목 수 대조 못 함).")
    elif isinstance(yc, str):
        print("구조 교차 검사: " + yc)
        structural += 1
    elif yc != total:
        print("구조 교차 검사: YAML datasets " + str(yc) + "건 != 정규식 열거 "
              + str(total) + "건. 불일치.")
        structural += 1
    else:
        print("구조 교차 검사: YAML datasets " + str(yc) + "건 = 정규식 열거 " + str(total) + "건.")

    if bad or structural:
        return 1
    if only is None and skip:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
