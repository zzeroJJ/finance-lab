"""e378 — 고정 주기 사인파(18개월·40주·20주·10주). 사전등록 prereg.md §e378_fixed_periodicity.

사용: python driver.py [--selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
PERIODS = [378, 189, 94, 47]
BLOCK, B, SEED = 63, 5_000, 378001


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def design(n, P):
    t = np.arange(n, dtype=float)
    w = 2 * np.pi / P
    X = np.column_stack([np.ones(n), np.sin(w * t), np.cos(w * t)])
    return X, np.linalg.inv(X.T @ X)


def r2_of(X, XtX_inv, Y):
    beta = XtX_inv @ (X.T @ Y)
    resid = Y - X @ beta
    rss = np.einsum("ij,ij->j", resid, resid)
    yc = Y - Y.mean(0)
    tss = np.einsum("ij,ij->j", yc, yc)
    return 1 - rss / tss, beta


def boot_r2(r, X, XtX_inv, obs, seed, b, block=BLOCK, chunk=500):
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = int(np.ceil(n / block))
    span = np.arange(block)
    hit, left = 0, b
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = (st[:, :, None] + span[None, None, :]) % n
        Y = r[idx.reshape(c, -1)[:, :n]].T
        r2, _ = r2_of(X, XtX_inv, Y)
        hit += int(np.sum(r2 >= obs))
        left -= c
    return float((1 + hit) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def main():
    sel = "--selftest" in sys.argv
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    n = len(r)

    chk = {}
    # (a) 백색잡음에서 R²가 이론값 근처(약 3/n)이고 부트스트랩 p가 한쪽으로 몰리지 않는가
    rng = np.random.default_rng(11)
    Xw, iw = design(24819, 189)
    draws = []
    for k in range(6):
        y = rng.standard_normal(24819)
        obs = float(r2_of(Xw, iw, y[:, None])[0][0])
        pb = boot_r2(y, Xw, iw, obs, 900 + k, 400)
        draws.append((round(obs, 6), round(pb, 3)))
    obs_all = [d[0] for d in draws]
    p_all = [d[1] for d in draws]
    chk["white_noise"] = {
        "ok": bool(max(obs_all) < 5e-3 and min(p_all) > 0.02 and max(p_all) < 0.99),
        "r2": obs_all, "theory": round(3 / 24819, 6), "p": p_all,
    }

    # (b) 189일 사인 주입
    t = np.arange(n, dtype=float)
    yinj = r + 30.0 * np.sin(2 * np.pi * t / 189)
    Xi, ii = design(n, 189)
    obsi, _ = r2_of(Xi, ii, yinj[:, None])
    pbi = boot_r2(yinj, Xi, ii, float(obsi[0]), 378099, 800)
    chk["inject"] = {"ok": pbi < 0.01, "p": pbi}

    rows = []
    for P in PERIODS:
        X, inv = design(n, P)
        r2, beta = r2_of(X, inv, r[:, None])
        r2 = float(r2[0])
        bb = beta[:, 0]
        amp = float(2 * np.hypot(bb[1], bb[2]))
        phase = float(np.arctan2(bb[2], bb[1]))
        p = boot_r2(r, X, inv, r2, SEED + P, B)
        rows.append(dict(P=P, r2=r2, amp=amp, phase_rad=phase, p=p,
                         crest_day=int((np.pi / 2 - phase) / (2 * np.pi / P)) % P))
    adj = holm([z["p"] for z in rows])
    for z, a in zip(rows, adj):
        z["holm"] = float(a)
        z["pass"] = bool(a < 0.05)
    win = [z["P"] for z in rows if z["pass"]]
    alt = boot_r2(r, design(n, 189)[0], design(n, 189)[1],
                  [z for z in rows if z["P"] == 189][0]["r2"], 378002, 1_000)
    chk["seed_alt"] = {"ok": (alt < 0.05) == any(z["P"] == 189 and z["pass"] for z in rows), "p_seed378002": alt}
    chk["all_ok"] = bool(all(z.get("ok", True) for z in chk.values() if isinstance(z, dict)))

    out = dict(prereg="d3bf207", window=[str(dates.astype("datetime64[D]")[0]),
                                        str(dates.astype("datetime64[D]")[-1])],
               n_days=int(n), sha=sha, seed=SEED, boot=B, block=BLOCK, holm_m=len(PERIODS),
               selftest=chk, rows=rows,
               judge=("채택 " + ", ".join("%d일" % P for P in win)) if win else "고정 주기 없음, 닫음")

    print("표본 %s~%s %d일" % (out["window"][0], out["window"][1], n))
    for z in rows:
        print("P=%3d  R² %.5f  진폭 %.2fbp  주기 정점 t=%d  p %.4f  Holm %.4f %s" % (
            z["P"], z["r2"], z["amp"], z["crest_day"], z["p"], z["holm"], "채택" if z["pass"] else ""))
    print("자기검정:", chk)
    print("판정:", out["judge"])
    if not sel:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                       encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
