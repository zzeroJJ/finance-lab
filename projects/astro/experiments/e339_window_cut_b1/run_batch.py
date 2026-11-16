"""e339_window_cut_b1 드라이버 - 절단 입력으로 같은 10건 재현 판정.

e338 드라이버(run_batch2.py)와 비교 로직이 같다. 입력 절단은 truncate_inputs.py 가 끝낸 상태를 전제한다. 원 코드가 읽는 입력 파일이
이번에는 원본 바이트가 아니므로 result.json 의 `data` 문자열(입력 sha256 기록)이
반드시 달라진다. 그래서 `data` 는 구조 차이에서 빼고 `provenance` 로 따로 적는다.
판정은 사전등록 §4 의 연속값 f 하나다(숫자 최대 상대차).

사용:
    /home/rakazo/venv/bin/python run_batch2.py
    /home/rakazo/venv/bin/python run_batch2.py --ids e249 e330 --tol 1e-6
"""
from __future__ import annotations

import argparse, hashlib, json, math, os, shutil, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "manifest.json"
SRC = Path(os.environ.get("REPRO_SRC", "/home/rakazo/ai-memory-readonly/projects/astro/experiments"))
WORK = Path(os.environ.get("REPRO_WORK", "/home/rakazo/repro_b1/experiments"))
PY = os.environ.get("REPRO_PY", "/home/rakazo/venv/bin/python")
REPORT = HERE / "report.json"
LOGS = HERE / "logs"
TOL = 1e-9
WATCH = ("WATCH", "WATCH(강)")
IGNORE_NEW_KEYS = {"grade_nogate"}          # 엔진이 덧붙이는 진단 키(사전등록 §4.1)


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def walk(a, b, path, out, tol):
    """원본(a) 과 새 값(b) 의 구조·숫자 차이를 out 에 적는다."""
    if isinstance(a, dict) and isinstance(b, dict):
        ka, kb = set(a), set(b)
        for k in sorted(ka - kb):
            out.append(dict(path=path + "/" + str(k), kind="key_missing_new"))
        for k in sorted(kb - ka):
            if k in IGNORE_NEW_KEYS:
                continue
            out.append(dict(path=path + "/" + str(k), kind="key_extra_new"))
        for k in sorted(ka & kb):
            walk(a[k], b[k], path + "/" + str(k), out, tol)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(dict(path=path, kind="len", old=len(a), new=len(b)))
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (path, i), out, tol)
        return
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            out.append(dict(path=path, kind="val", old=a, new=b))
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        fa, fb = float(a), float(b)
        if fa == fb or (math.isnan(fa) and math.isnan(fb)):
            return
        rel = abs(fa - fb) / max(abs(fa), abs(fb), 1e-12)
        if rel > tol:
            out.append(dict(path=path, kind="num", old=fa, new=fb, rel=rel))
        return
    if a != b:
        # 등급 문자열은 재적용 결과다. 재현 판정과 섞지 않는다.
        # grade, pool_grade, *_grade 처럼 등급을 담는 키를 모두 등급 차이로 센다.
        seg = path.rsplit("/", 1)[-1]
        if path == "/data":
            # 입력 파일 sha256 을 적는 출처 칸. 입력 판본이 다르면 반드시 달라진다(사전등록 §4).
            out.append(dict(path=path, kind="provenance", old=a, new=b))
            return
        kind = "grade" if (seg == "grade" or seg.endswith("_grade")) else "val"
        out.append(dict(path=path, kind=kind, old=a, new=b))


def graded_rows(obj):
    """(path, row) — grade 와 p_main 이 함께 있는 dict."""
    out = []

    def rec(x, path):
        if isinstance(x, dict):
            if "grade" in x and "p_main" in x:
                out.append((path, x))
            for k, v in x.items():
                rec(v, path + "/" + str(k))
        elif isinstance(x, list):
            for i, v in enumerate(x):
                rec(v, "%s[%d]" % (path, i))

    rec(obj, "")
    return out


def reason(old_row, new_row):
    if "mde" in new_row and "dstar" in new_row and new_row["mde"] is not None and new_row["dstar"] is not None:
        try:
            if float(new_row["mde"]) > float(new_row["dstar"]):
                return "MDE 게이트 미통과 (MDE %.2f > δ* %s)" % (float(new_row["mde"]), new_row["dstar"])
        except (TypeError, ValueError):
            pass
    if "grade_nogate" in new_row:
        return "엔진 변경 (grade_nogate %s)" % new_row["grade_nogate"]
    return "엔진 변경"


def grade_summary(old_obj, new_obj):
    om = {p: r for p, r in graded_rows(old_obj)}
    nm = {p: r for p, r in graded_rows(new_obj)}
    kept, changes = [], []
    for p, r in nm.items():
        o = om.get(p)
        og = o.get("grade") if o else None
        ng = r.get("grade")
        if str(og).startswith(WATCH) and str(ng).startswith(WATCH):
            kept.append(dict(path=p, name=r.get("name"), grade=ng, old_grade=og))
        elif og != ng:
            changes.append(dict(path=p, name=r.get("name"), old_grade=og, new_grade=ng,
                                reason=reason(o or {}, r)))
    # 원본에 있던 등급 행이 사라진 경우
    gone = [dict(path=p, name=r.get("name"), old_grade=r.get("grade"), new_grade=None,
                 reason="행이 새 결과에 없다") for p, r in om.items() if p not in nm]
    return kept, changes + gone


def run_one(cand, tol=TOL):
    folder = cand["folder"]
    wd = WORK / folder
    res = dict(id=cand["id"], folder=folder, status=None)
    if not wd.is_dir():
        res.update(status="source_missing", detail="작업 트리에 폴더 없음")
        return res
    if sha(wd / "run.py") != cand["run_py"]:
        res.update(status="code_mismatch", detail="run.py sha256 이 매니페스트와 다르다", sha=sha(wd / "run.py"))
        return res
    old_path = wd / "result.json"
    if old_path.exists():
        old_path.replace(wd / "result.src.json")
    t0 = time.time()
    LOGS.mkdir(exist_ok=True)
    log = LOGS / (folder + ".log")
    with log.open("w") as fh:
        try:
            code = subprocess.run([PY, "run.py"], cwd=wd, stdout=fh, stderr=subprocess.STDOUT,
                                  timeout=7200).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    res["seconds"] = round(time.time() - t0, 1)
    res["exit"] = code
    new_path = wd / "result.json"
    if not new_path.exists():
        res.update(status="no_result", detail="result.json 을 만들지 않았다 (종료코드 %s)" % code)
        return res
    old_obj = json.loads((SRC / folder / "result.json").read_text())
    new_obj = json.loads(new_path.read_text())
    diffs = []
    walk(old_obj, new_obj, "", diffs, tol)
    nums = [d for d in diffs if d["kind"] == "num"]
    struct = [d for d in diffs if d["kind"] not in ("num", "grade", "provenance")]
    grades = [d for d in diffs if d["kind"] == "grade"]
    prov = [d for d in diffs if d["kind"] == "provenance"]
    res["n_diffs"] = len(diffs)
    res["n_grade_diffs"] = len(grades)
    res["f"] = max([d["rel"] for d in nums], default=0.0)
    res["max_rel"] = res["f"]
    res["struct_diffs"] = struct[:20]
    res["n_struct"] = len(struct)
    res["n_provenance"] = len(prov)
    res["data_changed"] = bool(prov)
    kept, changes = grade_summary(old_obj, new_obj)
    res["kept_rows"] = kept
    res["grade_changes"] = changes
    ok = (code == 0) and not struct and res["f"] <= tol
    res["status"] = "reproduced" if ok else ("exit_%s" % code if code != 0 else "new_run")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--tol", type=float, default=TOL)
    args = ap.parse_args()
    man = json.loads(MANIFEST.read_text())
    cands = man["candidates"]
    if args.ids:
        want = set(args.ids)
        cands = [c for c in cands if c["id"] in want]
    if args.fresh and WORK.exists():
        shutil.rmtree(WORK)
    if not WORK.exists():
        print("copying source tree ->", WORK, flush=True)
        shutil.copytree(SRC, WORK, symlinks=True)
    LOGS.mkdir(exist_ok=True)
    import platform, numpy, pandas, scipy
    rep = dict(driver_sha256=sha(HERE / "run_batch2.py"), manifest_sha256=sha(MANIFEST),
               env=dict(python=platform.python_version(), numpy=numpy.__version__,
                        pandas=pandas.__version__, scipy=scipy.__version__),
               source=str(SRC), work=str(WORK), python=PY, tolerance=args.tol,
               started=time.strftime("%Y-%m-%d %H:%M:%S"), results=[])
    if REPORT.exists():
        old = json.loads(REPORT.read_text())
        keep = [r for r in old.get("results", []) if r["id"] not in {c["id"] for c in cands}]
        rep["results"] = keep
    for i, cand in enumerate(cands, 1):
        print("[%d/%d] %s %s" % (i, len(cands), time.strftime("%H:%M:%S"), cand["folder"]), flush=True)
        r = run_one(cand, args.tol)
        r["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
        print("      -> %s %ss kept=%d changed=%d max_rel=%.1e struct=%d" % (
            r["status"], r.get("seconds"), len(r.get("kept_rows", [])),
            len(r.get("grade_changes", [])), r.get("max_rel", 0.0), len(r.get("struct_diffs", []))), flush=True)
        rep["results"].append(r)
        REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str) + "\n")
    rep["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str) + "\n")
    ok = sum(1 for r in rep["results"] if r["status"] == "ok")
    print("done. ok=%d / %d" % (ok, len(rep["results"])))


if __name__ == "__main__":
    main()
