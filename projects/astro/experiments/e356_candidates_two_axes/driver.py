"""e356 — 후보 44건을 f·σ비·승률차 한 표로 (S&P 동일 자). 사전등록 prereg.md §e356.

사용: python driver.py [selftest]
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
E336 = D.parent / "e336_calendar_astro_space_audit"
E354 = D.parent / "e354_new_markets_units"
FOMC = ROOT / "data" / "raw" / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"
CNY = Path("/home/rakazo/ai-memory-snap/projects/astro/experiments/e64_world_calendars/cny.py")
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
END = "2026-10-22"
MIN_N = 30

SINGLE = {
    "e63": ("e336", "ASP-Mars-Saturn-60", "S&P"),
    "e87": ("e336", "ASP-Jupiter-Saturn-0", "S&P"),
    "e88": ("unit", "MIDTERM", "S&P"),
    "e95": ("fomc", "FOMC", "S&P (e353은 34시장)"),
    "e123": ("unit", "DST_FALL", "S&P"),
    "e142": ("lny", "LNY_PRE3", "원 실험은 아시아 6시장"),
    "e143": ("unit", "PH_PRE", "S&P"),
    "e144": ("unit", "SAD", "S&P"),
    "e158": ("unit", "MON", "S&P"),
    "e166": ("unit", "TUE", "원 실험은 닛케이"),
    "e169": ("unit", "QTR", "S&P"),
    "e180": ("unit", "TOM", "S&P"),
    "e305": ("unit", "REBOUND", "S&P"),
    "e311": ("unit", "MON", "원 실험은 금요일 β 통제판"),
    "e333": ("unit", "REBOUND", "원 실험은 시가→종가"),
}
FAMILY = {
    "e67": ("e336", 36, "DECAN-"),
    "e74": ("e336", 25, "C-WOMxDOW"),
    "e87x": None,
}
UNMAPPED = {
    "e249": "R1", "e253": "R1", "e264": "R1", "e267": "R1",
    "e82": "R2", "e320": "R2", "e330": "R2",
    "e77": "R3", "e78": "R3",
    "e65": "R4", "e72": "R4", "e83": "R4", "e91": "R4", "e93": "R4",
    "e110": "R4", "e111": "R4", "e134": "R4", "e147": "R4", "e182": "R4",
    "e76": "R5", "e79": "R5", "e80": "R5", "e81": "R5",
}
ALL44 = ["e63", "e65", "e67", "e72", "e74", "e75", "e76", "e77", "e78", "e79", "e80", "e81",
         "e82", "e83", "e87", "e88", "e91", "e93", "e95", "e99", "e110", "e111", "e123", "e129",
         "e134", "e142", "e143", "e144", "e147", "e158", "e166", "e169", "e180", "e182", "e249",
         "e253", "e264", "e267", "e305", "e311", "e320", "e330", "e333", "e334"]


def load_sp():
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    lp = np.log(d["Close"].values.astype(float))
    keep = dt[1:] <= int(np.datetime64(END, "D").astype(int))
    return dt[1:][keep], np.diff(lp)[keep], hashlib.sha256(RAW.read_bytes()).hexdigest()


def e336_masks(dates):
    s = importlib.util.spec_from_file_location("e336", E336 / "run.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    E = m.build_eph(21)
    out = {}
    for name, msk, fam in m.calendar_masks(dates) + m.astro_masks(dates, E):
        out[name] = (msk, fam)
    return out


def unit_masks(dates, r):
    s = importlib.util.spec_from_file_location("e354", E354 / "run.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.masks(dates, r)


def fomc_mask(dates):
    t = pd.read_csv(FOMC)
    ds = set(int(np.datetime64(x, "D").astype(int)) for x in t["date"].astype(str))
    return np.array([x in ds for x in dates])


def lny_mask(dates):
    s = importlib.util.spec_from_file_location("cny", CNY)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    msk = np.zeros(len(dates), bool)
    for y in range(1900, 2028):
        try:
            c = int(np.datetime64(str(m.cny(y)), "D").astype(int))
        except Exception:
            continue
        i = np.searchsorted(dates, c)
        if i >= len(dates):
            continue
        for k in (1, 2, 3):
            j = i - k
            if j >= 0:
                msk[j] = True
    return msk


def stats(r, m):
    a, b = r[m], r[~m]
    return dict(n=int(m.sum()), w=round(100.0 * m.sum() / len(r), 3),
                mm=round(float(a.mean() * 1e4), 3), mo=round(float(b.mean() * 1e4), 3),
                f=round(float((a.mean() - b.mean()) * 1e4), 3),
                pm=round(float(((a > 0).mean() - (b > 0).mean()) * 100), 3),
                sd=round(float(a.std(ddof=1) / b.std(ddof=1)), 4))


def main(selftest=False):
    dates, r, sha = load_sp()
    M36 = e336_masks(dates)
    MU = unit_masks(dates, r)
    MF = fomc_mask(dates)
    ML = lny_mask(dates)
    res = json.loads((E336 / "result.json").read_text())
    orig = {x["name"]: x for x in res["rows"]}
    rows, issues = [], []

    def pick(kind, spec):
        if kind == "e336":
            return M36[spec][0]
        if kind == "unit":
            return MU[spec]
        if kind == "fomc":
            return MF
        if kind == "lny":
            return ML
        raise KeyError((kind, spec))

    # 단일 15행
    for eid, (kind, spec, note) in SINGLE.items():
        m = pick(kind, spec)
        st = stats(r, m)
        f_raw = float((r[m].mean() - r[~m].mean()) * 1e4)
        row = dict(id=eid, kind="단일", mask=spec, series=note, **st)
        if kind == "e336":
            o = orig[spec]
            row["e336_f"] = round(float(o["obs"]), 3)
            row["agree"] = abs(f_raw - float(o["obs"])) <= 1e-6 * max(1.0, abs(float(o["obs"])))
            if not row["agree"]:
                issues.append(("mismatch", eid, spec, row["f"], o["obs"]))
            row["grade"] = o.get("grade")
        rows.append(row)

    # 가족평균 6행
    fam_def = {
        "e67": [k for k in M36 if k.startswith("DECAN-")],
        "e74": [k for k in M36 if M36[k][1] == "C-WOMxDOW"],
        "e99": [k for k in M36 if k.startswith("SIGN-Mars-") or k.startswith("SIGN-Venus-")],
        "e129": [k for k in M36 if k.startswith("ASP-Sun-Moon-")],
        "e75": ["PH_PRE", "SANTA", "TOM", "HAL-11to4", "WOM-1"],
        "e334": ["PH_PRE", "SANTA"],
    }
    exp_n = {"e67": 36, "e74": 25, "e99": 24, "e129": 5, "e75": 5, "e334": 2}
    for eid, names in fam_def.items():
        ss = []
        for nm in names:
            if nm in M36:
                m = M36[nm][0]
            elif nm in MU:
                m = MU[nm]
            else:
                issues.append(("missing_mask", eid, nm))
                continue
            if m.sum() < MIN_N:
                continue
            ss.append(stats(r, m))
        if len(ss) != exp_n[eid]:
            issues.append(("family_size", eid, len(ss), exp_n[eid]))
        rows.append(dict(id=eid, kind="가족평균", mask="+".join(names)[:60], series="S&P",
                         n=int(np.mean([x["n"] for x in ss])),
                         w=round(float(np.mean([x["w"] for x in ss])), 3),
                         mm=round(float(np.mean([x["mm"] for x in ss])), 3),
                         mo=round(float(np.mean([x["mo"] for x in ss])), 3),
                         f=round(float(np.mean([x["f"] for x in ss])), 3),
                         pm=round(float(np.mean([x["pm"] for x in ss])), 3),
                         sd=round(float(np.mean([x["sd"] for x in ss])), 4),
                         fam=len(ss)))

    for eid, code in UNMAPPED.items():
        rows.append(dict(id=eid, kind="사유", reason=code, mask=None, series=None))

    ids = [x["id"] for x in rows]
    assert len(ids) == 44 and len(set(ids)) == 44, (len(ids), len(set(ids)))
    assert set(ids) == set(ALL44), sorted(set(ALL44) - set(ids))
    n_calc = sum(1 for x in rows if x["kind"] != "사유")

    out = dict(experiment="e356_candidates_two_axes", end=END, sp_sha=sha, n_days=int(len(r)),
               n_rows=len(rows), n_calc=n_calc, n_reason=len(UNMAPPED),
               reason_counts={c: sum(1 for v in UNMAPPED.values() if v == c) for c in "R1 R2 R3 R4 R5".split()},
               issues=[list(x) for x in issues], rows=rows)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

    print("rows %d, calc %d, reason %d, issues %d" % (len(rows), n_calc, len(UNMAPPED), len(issues)))
    for x in rows:
        if x["kind"] != "사유":
            print("%-5s %-6s %-22s n %5d w %5.2f%% f %+7.2f 승률 %+6.2f σ %.3f %s"
                  % (x["id"], x["kind"], x["mask"][:22], x["n"], x["w"], x["f"], x["pm"], x["sd"],
                     x.get("grade", "")))
    if selftest:
        ok = all(x.get("agree", True) for x in rows if x.get("agree") is not None)
        print("(a) e336 재계산 일치", ok)
        print("(b) 30일 미만 제외 규칙 적용", all(x["n"] >= MIN_N for x in rows if x["kind"] != "사유"))
        print("(c) 가족 크기", [(x["id"], x["fam"], exp_n[x["id"]]) for x in rows if "fam" in x])
        print("(d) 21+23=44", n_calc + len(UNMAPPED) == 44)


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
