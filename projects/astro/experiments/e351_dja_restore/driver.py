"""e351 — dja.csv 복원 뒤 e111·e123 재현. 사전등록 projects/astro/prereg.md §e351.

원 코드(e111 은 EXT 한 줄만 경로 치환)를 실행 트리에서 그대로 돌리고,
스냅숏 원본 result.json 과 숫자 잎을 재귀 비교한다.
사용: python driver.py [selftest]
"""
import sys, json, hashlib, subprocess, time
from pathlib import Path

D = Path(__file__).parent
SRC = Path("/home/rakazo/ai-memory-snap/projects/astro/experiments")
WORK = Path("/home/rakazo/repro_e344/experiments")
PY = "/home/rakazo/venv/bin/python"
DJ = Path("/home/rakazo/e111d/dja.csv")
DJ_SHA = "8853e101ddc7603b6b2ff8dab4e71d53c76db103288eb4b33d4ff546d96419fa"
TOL = 1e-9
IGN = {"data_sha", "sha", "code_sha", "sha256", "run_py"}
CAND = [("e111", "e111_crawford_mu_followup", "51ab79210822c61b599428e5f290c73e9dd1b570c81d4ade9eea41b3c402d5ae"),
        ("e123", "e123_kamstra_dst_weekend", "baef7fb39bb08b61df045ba73336a1d618ac618fa4fe0deb7817a4eb2b725ff2")]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None


def walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) - set(b)):
            out.append(dict(path=path + "/" + str(k), kind="key_missing"))
        for k in sorted(set(b) - set(a)):
            if k in ("grade_nogate",):
                continue
            out.append(dict(path=path + "/" + str(k), kind="key_extra"))
        for k in sorted(set(a) & set(b)):
            if k in IGN:
                continue
            walk(a[k], b[k], path + "/" + str(k), out)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(dict(path=path, kind="len", old=len(a), new=len(b)))
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (path, i), out)
        return
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            out.append(dict(path=path, kind="val", old=a, new=b))
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        fa, fb = float(a), float(b)
        if fa == fb or (fa != fa and fb != fb):
            return
        rel = abs(fa - fb) / max(abs(fa), abs(fb), 1e-12)
        if rel > TOL:
            out.append(dict(path=path, kind="num", old=fa, new=fb, rel=rel))
        return
    if a != b:
        seg = path.rsplit("/", 1)[-1]
        out.append(dict(path=path, kind="grade" if seg == "grade" or seg.endswith("_grade") else "val", old=a, new=b))


def rows_by_name(obj, key):
    return {r.get("name"): r for r in obj.get(key, []) if isinstance(r, dict)}


def per_row(old, new, key):
    o, n = rows_by_name(old, key), rows_by_name(new, key)
    out = []
    for nm in o:
        if nm not in n:
            out.append(dict(name=nm, status="행 없음"))
            continue
        diffs = []
        walk(o[nm], n[nm], "", diffs)
        nums = [d["rel"] for d in diffs if d["kind"] == "num"]
        same_n = o[nm].get("n") == n[nm].get("n") if "n" in o[nm] or "n" in n[nm] else True
        f = max(nums, default=0.0)
        out.append(dict(name=nm, f=f, n_old=o[nm].get("n"), n_new=n[nm].get("n"),
                        status="재현" if (f <= TOL and same_n and not [d for d in diffs if d["kind"] not in ("num", "grade")]) else "새 실행",
                        n_diffs=len(diffs)))
    return out


def run_one(eid, folder, want_sha, do_run=True):
    wd = WORK / folder
    res = dict(id=eid, folder=folder, work=str(wd))
    res["orig_run_py_sha"] = sha(SRC / folder / "run.py")
    res["work_run_py_sha"] = sha(wd / "run.py")
    res["sha_matches_manifest"] = res["orig_run_py_sha"] == want_sha
    res["work_differs_from_orig"] = res["work_run_py_sha"] != res["orig_run_py_sha"]
    if not do_run:
        return res
    old_res = wd / "result.json"
    if old_res.exists():
        old_res.replace(wd / "result.pre_e351.json")
    t0 = time.time()
    t0s = time.time()
    log = D / (folder + ".log")
    with log.open("w") as fh:
        code = subprocess.run([PY, "run.py"], cwd=str(wd), stdout=fh, stderr=subprocess.STDOUT).returncode
    res["seconds"] = round(time.time() - t0, 1)
    res["exit"] = code
    new = wd / "result.json"
    res["new_result"] = str(new)
    if not new.exists():
        res["status"] = "새 result.json 없음"
        return res
    res["new_result_sha"] = sha(new)
    res["new_result_mtime"] = time.strftime("%H:%M:%S", time.localtime(new.stat().st_mtime))
    if new.stat().st_mtime < t0s - 1:
        res["status"] = "새 파일 아님(실행이 result.json 을 쓰지 않았다)"
        return res
    old_obj = json.loads((SRC / folder / "result.json").read_text())
    new_obj = json.loads(new.read_text())
    diffs = []
    walk(old_obj, new_obj, "", diffs)
    nums = [d["rel"] for d in diffs if d["kind"] == "num"]
    res["f_overall"] = max(nums, default=0.0)
    res["n_diffs"] = len(diffs)
    res["struct_diffs"] = [d for d in diffs if d["kind"] in ("len", "key_missing", "key_extra")][:10]
    rows = []
    for key in ("sp", "eu"):
        rows += per_row(old_obj, new_obj, key)
    # 최상위 스칼라(n_sp·n_eu·n_sp 등)
    for k in ("n_sp", "n_eu", "n"):
        if k in old_obj and k in new_obj:
            rows.append(dict(name=k, f=0.0 if old_obj[k] == new_obj[k] else 1.0,
                             n_old=old_obj[k], n_new=new_obj[k],
                             status="재현" if old_obj[k] == new_obj[k] else "새 실행", n_diffs=0))
    res["rows"] = rows
    res["n_repro"] = sum(1 for r in rows if r["status"] == "재현")
    res["n_new"] = sum(1 for r in rows if r["status"] == "새 실행")
    res["status"] = "ok" if code == 0 else "exit_%s" % code
    res["new_summary"] = {r.get("name"): dict(n=r.get("n"), obs=r.get("obs"), grade=r.get("grade"))
                          for k in ("sp", "eu") for r in new_obj.get(k, []) if isinstance(r, dict)}
    return res


def main(selftest=False):
    out = dict(created=time.strftime("%Y-%m-%d %H:%M:%S"), driver_sha=sha(D / "driver.py"),
               dja=dict(path=str(DJ), sha=sha(DJ), expect=DJ_SHA, ok=sha(DJ) == DJ_SHA),
               tol=TOL, results=[])
    # (a) dja 파싱 확인
    import csv
    with DJ.open() as fh:
        rd = list(csv.reader(fh))
    hdr = rd[4]
    body = [r for r in rd[5:] if r and r[0].strip()]
    pre = [r for r in body if r[0].endswith("1927") or r[0].split("/")[-1] in ("1925", "1926", "1927")]
    out["dja_rows"] = dict(header=hdr, n=len(body), first=body[0][0], last=body[-1][0], rows_to_1927=len(pre))
    for eid, folder, want in CAND:
        if selftest:
            break
        out["results"].append(run_one(eid, folder, want))
    if selftest:
        old = json.loads((SRC / "e111_crawford_mu_followup" / "result.json").read_text())
        new = json.loads(json.dumps(old))
        new["sp"][2]["obs"] = new["sp"][2]["obs"] * (1 + 1e-6)
        d = []
        walk(old, new, "", d)
        f = max([x["rel"] for x in d if x["kind"] == "num"], default=0.0)
        print("(b) 1e-6 흔든 사본의 f =", "%.3e" % f, "→ 1e-9 초과", f > TOL)
        out["selftest_b"] = dict(f=f, caught=bool(f > TOL))
        code = subprocess.run([PY, "-c", "import sys;sys.exit(0)"], capture_output=True).returncode
        print("(a) dja sha ok", out["dja"]["ok"], "rows", out["dja_rows"]["n"], out["dja_rows"]["first"], out["dja_rows"]["last"])
        (D / "selftest.out").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
        print(json.dumps(out["dja_rows"], ensure_ascii=False))
        return
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    for r in out["results"]:
        print(r["id"], r.get("status"), "exit", r.get("exit"), "f %.3e" % r.get("f_overall", 0.0),
              "재현", r.get("n_repro"), "새 실행", r.get("n_new"), r.get("seconds"), "s")
        for x in r.get("rows", []):
            print("   %-10s %-8s f %.3e n %s→%s" % (x["name"], x["status"], x["f"], x["n_old"], x["n_new"]))
        print("   ", r.get("struct_diffs"))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
