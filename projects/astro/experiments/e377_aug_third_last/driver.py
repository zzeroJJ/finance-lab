"""e377 — 8월 뒤에서 3번째 거래일. 사전등록 prereg.md §e377_aug_third_last.

사용: python driver.py [--selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
BLOCK, B, SEED = 63, 10_000, 377001
HALF = "1977-01-01"
MDEK = 2.49


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def boot_p(v, seed, block=BLOCK, b=B, chunk=400):
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    hit, left = 0, b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = (st[:, :, None] + span[None, None, :]) % n
        hit += int(np.sum(v[idx.reshape(c, -1)].mean(1) <= 0))
        left -= c
    return float((1 + hit) / (b + 1))


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    x = dates.astype("datetime64[D]")
    key = x.astype("datetime64[M]").astype("int64")
    mo = key % 12 + 1
    yr = x.astype("datetime64[Y]").astype(int) + 1970

    tdl = np.zeros(len(dates), int)
    for k in np.unique(key):
        idx = np.where(key == k)[0]
        tdl[idx] = np.arange(len(idx), 0, -1)

    M = (mo == 8) & (tdl == 3)
    v = r[M]
    n = int(M.sum())
    f = float(v.mean())
    sd = float(v.std(ddof=1))
    t = f / (sd / np.sqrt(n))
    p = boot_p(v, SEED)
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    h1 = float(r[M & (dates < hs)].mean())
    h2 = float(r[M & (dates >= hs)].mean())
    win = float((v > 0).mean())
    base = float((r > 0).mean())
    per_year = np.array([int(M[yr == y].sum()) for y in np.unique(yr)])
    alt = boot_p(v, 377002)

    chk = {}
    chk["n_days"] = {"ok": 95 <= n <= 102, "n": n}
    chk["one_per_year"] = {"ok": bool(np.all(per_year == 1) or np.any(per_year == 0)), "years": int(len(per_year)),
                           "bad": int(np.sum(per_year > 1))}
    y26 = int(np.datetime64("2026-08-27", "D").astype("int64"))
    chk["aug2026"] = {"ok": bool(M[dates == y26].any())}
    chk["seed_alt"] = {"ok": (alt < 0.05) == (p < 0.05), "p_seed377002": alt}
    chk["all_ok"] = bool(all(z.get("ok", True) for z in chk.values() if isinstance(z, dict)))

    ok = bool(f > 0 and p < 0.05 and h1 > 0 and h2 > 0)
    out = dict(prereg="d3bf207", n=n, f=f, sd=sd, t=t, p=p, mde=MDEK * sd / np.sqrt(n),
               h1=h1, h2=h2, win=win, base=base, selftest=chk,
               judge="채택" if ok else "기각")
    print("n %d  f %.2f  t %.2f  p %.4f  MDE %.2f  반쪽 %.2f / %.2f  승률 %.1f%% (기저 %.1f%%)" % (
        n, f, t, p, out["mde"], h1, h2, win * 100, base * 100))
    print("자기검정:", chk)
    print("판정:", out["judge"])
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                       encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
