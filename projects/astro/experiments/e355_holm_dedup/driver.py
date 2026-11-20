"""e355 — 중복 마스크를 병합한 Holm m 재계산. 사전등록 projects/astro/prereg.md §e355.

p 값은 e336 result.json 에서 읽는다(재부트스트랩 없음). 마스크는 e336 run.py 를 import 해 다시 만든다.
사용: python driver.py [selftest]
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E336 = D.parent / "e336_calendar_astro_space_audit"
DSTAR_MDE = 5.0
ALPHA = 0.05


def holm(ps):
    """e336 과 같은 구현(복사, 수정 없음)."""
    ps = np.asarray(ps, float)
    o = np.argsort(ps, kind="stable")
    m = len(ps)
    out = np.empty(m)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, (m - i) * ps[j])
        out[j] = min(1.0, run)
    return out


def load_masks():
    s = importlib.util.spec_from_file_location("e336", E336 / "run.py")
    mod = importlib.util.module_from_spec(s)
    s.loader.exec_module(mod)
    dates, r, sha = mod.load_sp()
    E = mod.build_eph(21)
    masks = mod.calendar_masks(dates) + mod.astro_masks(dates, E)
    return mod, dates, r, sha, masks


def bits_hash(arr):
    return hashlib.sha256(np.packbits(arr.astype(np.uint8))).hexdigest()


def dedupe(names, masks):
    seen, groups = {}, {}
    for nm, msk in zip(names, masks):
        h = bits_hash(msk)
        groups.setdefault(h, []).append(nm)
        seen.setdefault(h, nm)
    keep = []
    for h, nm in seen.items():
        keep.append(sorted(groups[h])[0])
    dups = {h: v for h, v in groups.items() if len(v) > 1}
    rep = {nm: sorted(groups[h])[0] for h, v in groups.items() for nm in v}
    return keep, dups, rep


def grades(rows, holm_vals):
    out = {}
    for nm, hl in holm_vals.items():
        r = rows[nm]
        out[nm] = "WATCH" if (hl < ALPHA and r["mde"] <= DSTAR_MDE) else "미확정"
    return out


def main(selftest=False):
    mod, dates, r, sha, masks = load_masks()
    names = [x[0] for x in masks]
    assert len(names) == 488, len(names)
    res = json.loads((E336 / "result.json").read_text())
    rows = {x["name"]: x for x in res["rows"]}
    assert set(names) == set(rows), set(names) ^ set(rows)

    keep, dups, rep = dedupe(names, [x[1] for x in masks])
    p_all = np.array([rows[n]["p_main"] for n in names])
    idx = {n: i for i, n in enumerate(names)}

    # 전수 Holm (e336 재현)
    hl_all = holm(p_all)
    # 중복 제거 Holm
    kp = np.array([rows[n]["p_main"] for n in keep])
    hl_u = holm(kp)

    cmp = []
    for n in names:
        old = float(rows[n]["holm"])
        new = float(hl_u[keep.index(rep[n])])
        cmp.append((n, rows[n]["fam"], old, new))
    changed = [c for c in cmp if abs(c[2] - c[3]) > 1e-12]

    g_old = {n: ("WATCH" if (rows[n]["holm"] < ALPHA and rows[n]["mde"] <= DSTAR_MDE) else "미확정") for n in names}
    g_new = {n: ("WATCH" if (float(hl_u[keep.index(rep[n])]) < ALPHA and rows[n]["mde"] <= DSTAR_MDE) else "미확정") for n in names}
    gc = [n for n in names if g_old[n] != g_new[n]]

    astro = [n for n in names if n.startswith(("DECAN", "MOONPH", "SIGN", "ASP", "RETRO"))]
    cal = [n for n in names if n not in astro]
    out = dict(
        experiment="e355_holm_dedup",
        data_sha=sha,
        n_masks=len(names), m_all=len(names), m_uniq=len(keep),
        n_dup_groups=len(dups),
        dup_groups={h: v for h, v in dups.items()},
        holm_min_astro_all=min(float(rows[n]["holm"]) for n in astro),
        holm_min_astro_uniq=min(float(hl_u[keep.index(rep[n])]) for n in astro),
        holm_min_cal_all=min(float(rows[n]["holm"]) for n in cal),
        holm_min_cal_uniq=min(float(hl_u[keep.index(rep[n])]) for n in cal),
        n_changed_holm=len(changed),
        n_grade_changes=len(gc),
        grade_changes=gc,
        watch_old=sorted(n for n in names if g_old[n] == "WATCH"),
        watch_new=sorted(n for n in names if g_new[n] == "WATCH"),
        rows=[dict(name=n, fam=f, holm_all=o, holm_uniq=w, grade_old=g_old[n], grade_new=g_new[n],
                   p_main=float(rows[n]["p_main"]), mde=float(rows[n]["mde"]))
              for n, f, o, w in cmp],
    )
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("m_all %d  m_uniq %d  dup groups %d" % (out["m_all"], out["m_uniq"], out["n_dup_groups"]))
    for h, v in dups.items():
        print("  dup", v)
    print("holm min  astro %.4f -> %.4f   cal %.4f -> %.4f" %
          (out["holm_min_astro_all"], out["holm_min_astro_uniq"], out["holm_min_cal_all"], out["holm_min_cal_uniq"]))
    print("changed holm rows %d  grade changes %d %s" % (out["n_changed_holm"], out["n_grade_changes"], gc))
    print("WATCH old", out["watch_old"])
    print("WATCH new", out["watch_new"])




def selftest():
    mod, dates, r, sha, masks = load_masks()
    names = [x[0] for x in masks]
    res = json.loads((E336 / "result.json").read_text())
    rows = {x["name"]: x for x in res["rows"]}
    keep, dups, rep = dedupe(names, [x[1] for x in masks])
    L = []
    # (a) 알려진 TOM/EDGE 6쌍
    known = [{"TOM-2", "EDGE-L3"}, {"TOM-1", "EDGE-L2"}, {"TOM+0", "EDGE-L1"},
             {"TOM+1", "EDGE-F1"}, {"TOM+2", "EDGE-F2"}, {"TOM+3", "EDGE-F3"}]
    found = [set(v) for v in dups.values()]
    hit = sum(1 for k in known if k in found)
    L.append("(a) TOM/EDGE 6쌍 탐지 %d/6" % hit)
    # 구조적 0일 그룹
    zero = [x for x in masks if int(x[1].sum()) == 0]
    L.append("(a2) 0일 마스크 %d개, 그중 한 그룹으로 묶인 수 %d"
             % (len(zero), max(len(v) for v in dups.values())))
    # (b) 중복 제거 없이 계산하면 e336 holm 과 같은가
    p_all = np.array([rows[n]["p_main"] for n in names])
    hl_all = holm(p_all)
    same = all(abs(float(hl_all[i]) - float(rows[n]["holm"])) <= 1e-12 for i, n in enumerate(names))
    L.append("(b) 전수 Holm 이 e336 값과 일치 %s" % same)
    # (c) 인공 중복: 같은 p 두 번 → m 2에서 1, Holm 절반
    a = holm([0.02, 0.02])
    h1 = holm([0.02])
    L.append("(c) 인공 중복 holm(2개) %.4f, holm(1개) %.4f, 절반 일치 %s"
             % (a[0], h1[0], abs(a[0] - 2 * h1[0]) < 1e-12))
    # (d) 검정 가능/불가 분해
    testable = [n for n in names if int(rows[n]["n"]) >= 5]
    L.append("(d) 마스크 %d, 검정 가능 %d, 0일 %d" % (len(names), len(testable), len(zero)))
    (Path(D) / "selftest.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return all([hit == 6, same, abs(a[0] - 2 * h1[0]) < 1e-12])


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        selftest()
    else:
        main()
