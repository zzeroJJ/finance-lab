"""e360 — 가족평균 6행을 성분 97개로 쪼개기. 사전등록 projects/astro/prereg.md §e360.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
BASE_F = 31.831  # e76 위양성 기준선 (e358·e359와 같은 값)
MIN_N = 30


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")

fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False


def fam_names(M36):
    return {
        "e67": sorted([k for k in M36 if k.startswith("DECAN-")]),
        "e74": sorted([k for k in M36 if M36[k][1] == "C-WOMxDOW"]),
        "e99": sorted([k for k in M36 if k.startswith("SIGN-Mars-") or k.startswith("SIGN-Venus-")]),
        "e129": sorted([k for k in M36 if k.startswith("ASP-Sun-Moon-")]),
        "e75": ["PH_PRE", "SANTA", "TOM", "HAL-11to4", "WOM-1"],
        "e334": ["PH_PRE", "SANTA"],
    }


TITLE = {
    "e67": "e67 데칸 36",
    "e74": "e74 월내주차×요일",
    "e99": "e99 화성·금성 별자리 24",
    "e129": "e129 태양–달 5",
    "e75": "e75 달력 군집 5",
    "e334": "e334 휴장 전일+산타 2",
}


def get_mask(nm, M36, MU):
    if nm in M36:
        return M36[nm][0]
    return MU[nm]


def summarize(comps):
    fs = np.array([c["f"] for c in comps], float)
    mean = float(fs.mean())
    rng = float(fs.max() - fs.min())
    ratio = None if abs(mean) < 0.5 else round(rng / abs(mean), 3)
    if ratio is None:
        verdict = "평균 0 근처"
    elif ratio > 2:
        verdict = "분해 필요"
    else:
        verdict = "평균 유지"
    same_sign = bool((fs > 0).all() or (fs < 0).all())
    top = max(comps, key=lambda c: c["f"])
    bot = min(comps, key=lambda c: c["f"])
    big = max(comps, key=lambda c: abs(c["f"]))
    return dict(k=len(comps), mean_f=round(mean, 3), median_f=round(float(np.median(fs)), 3),
                min_f=round(float(fs.min()), 3), max_f=round(float(fs.max()), 3),
                range_f=round(rng, 3), ratio=ratio, same_sign=same_sign,
                n_pos=int((fs > 0).sum()), verdict=verdict,
                top=(top["mask"], top["f"]), bottom=(bot["mask"], bot["f"]),
                biggest=(big["mask"], big["f"]), biggest_sd=big["sd"])


def draw(fams, out):
    order = ["e67", "e74", "e99", "e129", "e75", "e334"]
    fig, axes = plt.subplots(2, 3, figsize=(15.6, 9.6))
    axes = axes.ravel()
    for ax, eid in zip(axes, order):
        comps = fams[eid]["comps"]
        s = fams[eid]["sum"]
        f = np.array([c["f"] for c in comps])
        sd = np.array([c["sd"] for c in comps])
        ax.axvline(0, color="#333", lw=1.0, zorder=1)
        ax.axvline(s["mean_f"], color="#C0392B", lw=1.4, ls="--", zorder=1)
        if f.min() < BASE_F < f.max():
            ax.axvline(BASE_F, color="#B07A2A", lw=1.0, ls=":", zorder=1)
        pos = f > 0
        ax.scatter(f[pos], sd[pos], s=34, c="#2F6B2C", alpha=0.9, zorder=3)
        ax.scatter(f[~pos], sd[~pos], s=34, c="#8E44AD", alpha=0.9, zorder=3)
        hi = max(comps, key=lambda c: c["f"])
        lo = min(comps, key=lambda c: c["f"])
        for c, right in ((hi, True), (lo, False)):
            ax.annotate(c["mask"].replace("ASP-Sun-Moon-", "SM-").replace("SIGN-", ""),
                        (c["f"], c["sd"]), textcoords="offset points",
                        xytext=(7, 7) if right else (-7, 7),
                        ha="left" if right else "right", fontsize=7.4, color="#222")
        ax.margins(0.16)
        rat = ("폭 %.1f (%.1f배)" % (s["range_f"], s["ratio"])) if s["ratio"] else ("폭 %.1f" % s["range_f"])
        ax.set_title("%s  평균 %+.2f  %s  %s  (양수 %d/%d)"
                     % (TITLE[eid], s["mean_f"], rat, s["verdict"], s["n_pos"], s["k"]), fontsize=9.6)
        ax.set_xlabel("f (bp/일)", fontsize=8.6)
        ax.set_ylabel("σ비", fontsize=8.6)
        ax.grid(alpha=0.16)
        ax.tick_params(labelsize=8)

    fig.suptitle("e360 가족평균 6행을 성분으로 쪼갬 — 점 하나가 성분 마스크 하나, 빨간 점선이 가족평균 · "
                 "S&P 1928-01-03~2026-10-22, 사고보유 432.9배(CAGR 6.30%)",
                 fontsize=13.4, x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out, dpi=150, bbox_inches="tight")
    print("saved", out)


def table(fams, path):
    L = ["# e360 가족평균 6행의 성분 분해 (창 끝 2026-10-22)", "",
         "S&P500 일 로그수익, f = (평균_m − 평균_¬m)×1e4 bp/일. 성분 97개(n≥30).", "",
         "## 가족 요약", "",
         "| 가족 | 성분 | 평균 f | 중앙값 | 최소 | 최대 | 폭 | 폭배수 | 양수 | 부호 일치 | 판정 |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for eid in ("e67", "e74", "e99", "e129", "e75", "e334"):
        s = fams[eid]["sum"]
        L.append("| %s | %d | %+.2f | %+.2f | %+.2f | %+.2f | %.2f | %s | %d | %s | %s |"
                 % (eid, s["k"], s["mean_f"], s["median_f"], s["min_f"], s["max_f"], s["range_f"],
                    ("%.2f" % s["ratio"]) if s["ratio"] else "—", s["n_pos"],
                    "예" if s["same_sign"] else "아니오", s["verdict"]))
    L += ["", "## 성분별", ""]
    for eid in ("e67", "e74", "e99", "e129", "e75", "e334"):
        s = fams[eid]["sum"]
        L += ["### %s — %s" % (eid, TITLE[eid]),
              "평균 %+.2f, 폭 %.2f(%.2f배), 양수 %d/%d, 대표 %s %+.2f, 최악 %s %+.2f"
              % (s["mean_f"], s["range_f"], s["ratio"] or -1, s["n_pos"], s["k"],
                 s["biggest"][0], s["biggest"][1], s["bottom"][0], s["bottom"][1]),
              "", "| 성분 | n | w % | f | σ비 | 승률차 pp |", "|---|---|---|---|---|---|"]
        for c in sorted(fams[eid]["comps"], key=lambda c: -c["f"]):
            L.append("| %s | %d | %.2f | %+.2f | %.3f | %+.2f |"
                     % (c["mask"], c["n"], c["w"], c["f"], c["sd"], c["pm"]))
        L.append("")
    sk = [c for e in fams for c in fams[e]["skipped"]]
    if sk:
        L += ["## n<30으로 뺀 성분", ""] + ["- %s (%s) n=%d" % (x["mask"], x["fam"], x["n"]) for x in sk]
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("table", path)


def main(selftest=False):
    dates, r, sha = F.load_sp()
    M36 = F.e336_masks(dates)
    MU = F.unit_masks(dates, r)
    e356 = {x["id"]: x for x in json.loads((E356 / "result.json").read_text())["rows"]}

    fams, checks = {}, []
    for eid, names in fam_names(M36).items():
        comps, skipped = [], []
        for nm in names:
            m = get_mask(nm, M36, MU)
            st = F.stats(r, m)
            if st["n"] < MIN_N:
                skipped.append(dict(mask=nm, fam=eid, n=st["n"]))
                continue
            comps.append(dict(mask=nm, **st))
        fams[eid] = dict(names=names, comps=comps, skipped=skipped, sum=summarize(comps))

    # 자기검정
    tot = sum(fams[e]["sum"]["k"] for e in fams)
    checks.append(("(a) 성분 합 97", tot == 97, tot))
    bad = []
    for e in fams:
        want = e356[e]["f"]
        got = fams[e]["sum"]["mean_f"]
        if abs(got - want) > 0.01:
            bad.append((e, got, want))
    checks.append(("(b) 가족평균 재현", not bad, bad))
    ph = []
    for e in ("e75", "e334"):
        c = [x for x in fams[e]["comps"] if x["mask"] == "PH_PRE"][0]
        ph.append((e, c["f"], c["sd"], c["n"]))
    checks.append(("(c) PH_PRE 동일", len({(a, b, c) for _, a, b, c in ph}) == 1, ph))
    e334 = fams["e334"]["comps"]
    avg334 = float(np.mean([c["f"] for c in e334]))
    checks.append(("(d) e334 두 성분 평균", abs(avg334 - e356["e334"]["f"]) <= 0.01, round(avg334, 3)))

    for name, ok, v in checks:
        print(name, ok, v)

    res = dict(experiment="e360_split_families", end=F.END, sp_sha=sha, n_days=int(len(r)),
               min_n=MIN_N, n_components=tot, base_f=BASE_F,
               checks=[dict(name=n, ok=bool(o), value=str(v)) for n, o, v in checks],
               families={e: dict(names=fams[e]["names"], summary=fams[e]["sum"],
                                 comps=fams[e]["comps"], skipped=fams[e]["skipped"]) for e in fams})
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    table(fams, D / "components.md")
    draw(fams, D / "families.png")
    for e in ("e67", "e74", "e99", "e129", "e75", "e334"):
        s = fams[e]["sum"]
        print("%-5s k %2d 평균 %+7.2f 폭 %6.2f 배 %5s %s 대표 %s %+.2f"
              % (e, s["k"], s["mean_f"], s["range_f"], s["ratio"], s["verdict"],
                 s["biggest"][0], s["biggest"][1]))
    print("selftest", all(o for _, o, _ in checks))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
