"""r168~r171: 재진입 밴드의 내용 검사(패널 짝 비교).

사전등록 projects/recession/prereg.md ## r168~r171.
규칙: f = 100*ln(P/MA_L). f가 0 아래로 내려간 달의 다음 달부터 노출 0.
현금 중 f >= 100*ln(1+b) 인 달의 다음 달부터 노출 1. b=0 판본이 대조.
주 통계량은 같은 달·같은 국가군의 짝지은 샤프 차 ΔΔSR.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
import decade as D  # noqa: E402

COST = D.COST
BLOCK = 120
REPS = 2000
DELTA = 0.05


def weights_band(price, span=10, band=0.0):
    """b를 f 단위 문턱으로 받는 상태 기계. t월 상태가 t+1월 비중이 된다."""
    f = D.signal(price, span)
    n = len(f)
    w = np.ones(n)
    state = 1
    thr = 100.0 * float(np.log1p(band))
    for t in range(n):
        ft = f[t]
        if np.isnan(ft):
            if t + 1 < n:
                w[t + 1] = state
            continue
        if state == 1:
            if t > 0 and not np.isnan(f[t - 1]) and f[t - 1] >= 0.0 and ft < 0.0:
                state = 0
        else:
            if ft >= thr:
                state = 1
        if t + 1 < n:
            w[t + 1] = state
    return w


def country(cc, bundle):
    px = W.px_monthly(os.path.join(bundle, cc + ".csv"))
    return W.with_returns(W.series(px))


def returns_map(ser, w):
    idx = np.arange(len(ser["month"]))
    r = D.rseries(ser, w, idx, COST)
    return {int(m): float(v) for m, v in zip(ser["month"], r)}


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def boot_delta(rb, rp, seed, block=BLOCK, reps=REPS):
    n = len(rb)
    nb = int(np.ceil(n / float(block)))
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for i in range(reps):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in st])[:n]
        out[i] = sharpe(rb[idx]) - sharpe(rp[idx])
    return out


def run_panel(codes, span, band, vid, seed, bundle):
    sers, wb, wp = [], [], []
    for cc in codes:
        s = country(cc, bundle)
        w_b = weights_band(s["price"], span, band)
        w_0 = weights_band(s["price"], span, 0.0)
        if span == 10:
            # 코드 경로 대조: 기존 상태 기계와 비중이 같은가
            assert np.array_equal(w_0, D.weights(D.signal(s["price"], span), mode="MA")), cc
        sers.append(s)
        wb.append(w_b)
        wp.append(w_0)
    rb_maps = [returns_map(s, w) for s, w in zip(sers, wb)]
    rp_maps = [returns_map(s, w) for s, w in zip(sers, wp)]

    first = min(int(s["month"][0]) for s in sers)
    last = min(int(s["month"][-1]) for s in sers)
    months = [m for m in range(first, last + 1) if any(m in d for d in rb_maps)]
    m0 = 1950 * 12 + span
    months = [m for m in months if m >= m0]
    months = np.array(months)
    rb = np.array([np.mean([d[m] for d in rb_maps if m in d]) for m in months])
    rp = np.array([np.mean([d[m] for d in rp_maps if m in d]) for m in months])

    boot = boot_delta(rb, rp, seed)
    p = float((boot <= 0.0).mean())
    se = float(boot.std(ddof=1))
    mde = 2.8 * se
    half = len(months) // 2
    d1 = sharpe(rb[:half]) - sharpe(rp[:half])
    d2 = sharpe(rb[half:]) - sharpe(rp[half:])

    # 서술 전용: 국가별 짝 부호
    per = []
    for k, cc in enumerate(codes):
        ms = [m for m in months if m in rb_maps[k]]
        a = np.array([rb_maps[k][m] for m in ms])
        b = np.array([rp_maps[k][m] for m in ms])
        per.append({"country": cc, "dd_sr": sharpe(a) - sharpe(b), "n": len(ms)})

    out = dict(id=vid, span=span, band=band, codes=list(codes),
               n=int(len(months)), start=W.ym(int(months[0])), end=W.ym(int(months[-1])),
               dd_sr=sharpe(rb) - sharpe(rp), sr_band=sharpe(rb), sr_plain=sharpe(rp),
               sr_b0=float(np.sqrt(12.0) * (np.array([0.0] + [0.0] * (len(months) - 1))).mean() / 1.0) if False else None,
               cagr_band=float(D.cagr(rb)), cagr_plain=float(D.cagr(rp)),
               mdd_band=float(D.mdd(rb)), mdd_plain=float(D.mdd(rp)),
               expo_band=float(np.mean([np.mean(w[np.isin(s["month"], months)]) for s, w in zip(sers, wb)])),
               expo_plain=float(np.mean([np.mean(w[np.isin(s["month"], months)]) for s, w in zip(sers, wp)])),
               p=p, se=se, mde80=mde, half1=float(d1), half2=float(d2), per=per)
    out.pop("sr_b0")
    return out


def selftest(reps=100, n=900, span=10):
    """위양성(iid)과 검출(밴드 전용 수익 주입)."""
    fpr, det = 0, 0
    for k in range(reps):
        rng = np.random.default_rng(168001 + k)
        fp = []
        wbs, wps, paths = [], [], []
        for _ in range(11):
            x = rng.normal(0.6, 4.0, n)
            p = 100.0 * np.cumprod(1.0 + x / 100.0)
            paths.append(x)
            wbs.append(weights_band(p, span, 0.02))
            wps.append(weights_band(p, span, 0.0))
        # 위양성: iid 수익을 비중에 곱한다
        rb = np.mean([wb[span:] * x[span:] for wb, x in zip(wbs, paths)], axis=0)
        rp = np.mean([wp[span:] * x[span:] for wp, x in zip(wps, paths)], axis=0)
        b = boot_delta(rb, rp, 168001 + k, reps=400)
        if (b <= 0.0).mean() < .05:
            fpr += 1
        # 검출: 밴드가 피한(즉시 복귀했으면 들고 있던) 달에 밴드 +0.10%p/월 주입.
        # 밴드 노출은 plain 노출의 부분집합이라 '밴드만 노출된 달'은 존재하지 않는다.
        inj = np.mean([(wp[span:] - wb[span:]) * 0.10 for wb, wp in zip(wbs, wps)], axis=0)
        b2 = boot_delta(rb + inj, rp, 168001 + k, reps=400)
        if (b2 <= 0.0).mean() < .05:
            det += 1
    return {"fpr": fpr / float(reps), "detect": det / float(reps), "reps": reps}


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def main():
    bundle = W.BUNDLE
    specs = {
        168: dict(codes=W.MONTHLY, span=10, band=0.02, seed=168401),
        169: dict(codes=W.LONG, span=10, band=0.02, seed=168402),
        170: dict(codes=W.MONTHLY, span=10, band=0.01, seed=168403),
        171: dict(codes=W.MONTHLY, span=6, band=0.02, seed=168404),
    }
    out = {}
    for vid, kw in sorted(specs.items()):
        ev = run_panel(bundle=bundle, vid=vid, **kw)
        out[vid] = ev
        print("r%d %s~%s n %d dd_sr %+.4f sr %+.4f/%+.4f p %.4f mde %.4f halves %+.4f/%+.4f expo %.3f/%.3f"
              % (vid, ev["start"], ev["end"], ev["n"], ev["dd_sr"], ev["sr_band"], ev["sr_plain"],
                 ev["p"], ev["mde80"], ev["half1"], ev["half2"], ev["expo_band"], ev["expo_plain"]))
    ps = [out[v]["p"] for v in sorted(specs)]
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    runv = 0.0
    for rank, k in enumerate(idx):
        runv = max(runv, min(1.0, (m - rank) * ps[k]))
        adj[k] = runv
    for k, v in enumerate(sorted(specs)):
        ev = out[v]
        ev["holm"] = float(adj[k])
        ok = ev["dd_sr"] > 0 and ev["p"] < .05 and ev["half1"] > 0 and ev["half2"] > 0 and ev["holm"] < .05
        if not ok:
            ev["verdict"] = "정보 없음"
        elif ev["mde80"] > DELTA:
            ev["verdict"] = "판별 불가"
        else:
            ev["verdict"] = "정보 있음"
        kpos = sum(1 for x in ev["per"] if x["dd_sr"] > 0)
        ev["k_pos"] = kpos
        print("r%d %s holm %.4f k_pos %d/%d" % (v, ev["verdict"], ev["holm"], kpos, len(ev["per"])))
    st = selftest()
    out["_selftest"] = st
    print("selftest", st)
    os.makedirs("log/recession-bot", exist_ok=True)
    json.dump(clean(out), open("log/recession-bot/band_content_r168_r171.json", "w"),
              ensure_ascii=False, indent=1)
    print("saved")


if __name__ == "__main__":
    main()


def selftest2(reps=100, seed=168500):
    """보충 자기검정(사후 추가, 등급에 쓰지 않는다).

    실제 패널 r168의 수익 구조에서 짝 차이 잡음을 갈아끼워 추정기의 위양성과
    δ*=0.05 SR 만큼의 효과 검출을 잰다. 사전등록 자기검정은 iid 세계에서 밴드가
    드리프트를 잃는 성질 때문에 주입이 상쇄돼 검출이 0이 나왔다(설계 결함).
    """
    codes = W.MONTHLY
    sers, wb, wp = [], [], []
    for cc in codes:
        s = country(cc, W.BUNDLE)
        sers.append(s)
        wb.append(weights_band(s["price"], 10, 0.02))
        wp.append(weights_band(s["price"], 10, 0.0))
    bm = [returns_map(s, w) for s, w in zip(sers, wb)]
    pm = [returns_map(s, w) for s, w in zip(sers, wp)]
    first = min(int(s["month"][0]) for s in sers)
    last = min(int(s["month"][-1]) for s in sers)
    months = np.array([m for m in range(first, last + 1) if any(m in d for d in bm)])
    months = months[months >= 1950 * 12 + 10]
    rb = np.array([np.mean([d[m] for d in bm if m in d]) for m in months])
    rp = np.array([np.mean([d[m] for d in pm if m in d]) for m in months])
    sd = float(np.std(rb - rp, ddof=1))
    shift = 0.05 * float(np.std(rp, ddof=1)) / np.sqrt(12.0)
    rng = np.random.default_rng(seed)
    fpr = det = 0
    for k in range(reps):
        e = rng.normal(0.0, sd, len(months))
        b0 = boot_delta(rp + e, rp, seed + k, reps=400)
        if (b0 <= 0.0).mean() < .05:
            fpr += 1
        b1 = boot_delta(rp + e + shift, rp, seed + k, reps=400)
        if (b1 <= 0.0).mean() < .05:
            det += 1
    return {"fpr": fpr / float(reps), "detect": det / float(reps), "reps": reps,
            "sd_diff": sd, "shift_per_month": shift}
