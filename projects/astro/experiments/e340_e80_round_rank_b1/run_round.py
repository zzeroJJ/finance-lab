"""e340: e80 서술 스피어먼을 pf 12자리 반올림 순위로 고정한다.

e80 run.py는 고치지 않고 import해서 setup()만 쓴다. 판정식과 문턱은
projects/astro/prereg.md e340 절 §3.1·§4에 결과 전에 잠겨 있다.

사용: python3 run_round.py [실행트리 experiments 경로]
"""
import hashlib
import json
import platform
import sys
from pathlib import Path

TREE = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/rakazo/repro_e339/experiments")
E80 = TREE / "e80_calendar_variance_explained"
D = Path(__file__).parent

ORIG = 0.14767520606583734
RHO_20261116 = 0.15700759557736862
SEED = 340101
N_NOISE = 200
DIGITS = 12
EXPECT_SHA = {
    "run.py": "962d5af93e1a6cd9",
    "result.json": "e8c71bbc3c5702c1",
    "PREREG.md": "42dc0c734ce79d56",
}


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tie_pairs(v):
    """정확히 같은 값 쌍의 수와 고유값 수."""
    s = sorted(v)
    pairs = 0
    uniq = 1
    run = 1
    for a, b in zip(s, s[1:]):
        if a == b:
            run += 1
        else:
            pairs += run * (run - 1) // 2
            uniq += 1
            run = 1
    pairs += run * (run - 1) // 2
    return pairs, uniq


def rho_avg(u, v):
    from scipy.stats import spearmanr
    return float(spearmanr(u, v)[0])


def main():
    # §7 자료 점검: 원 실험 파일 해시가 사전등록 §2 값과 같아야 실행한다.
    got = {k: sha256(E80 / k)[:16] for k in EXPECT_SHA}
    if got != EXPECT_SHA:
        print("해시 불일치", got, EXPECT_SHA)
        return 2

    sys.path.insert(0, str(E80))
    import numpy as np
    import scipy
    import pandas as pd
    import run as R80

    d1, x, yrs, cs, X, key = R80.setup()
    dev = np.flatnonzero((yrs >= 1951) & (yrs <= 1989))
    hold = np.flatnonzero(yrs >= 1990)
    G = int(key.max()) + 1
    Z = np.zeros((len(x), G))
    Z[np.arange(len(x)), key] = 1.0
    cnt_d = Z[dev].sum(0)
    cnt_h = Z[hold].sum(0)
    ok = (cnt_d >= 3) & (cnt_h >= 3)
    ph_ = Z[hold].T @ x[hold] / np.where(cnt_h > 0, cnt_h, 1)
    b = np.linalg.lstsq(X[dev], x[dev], rcond=None)[0]
    fit = X @ b
    pf = Z[hold].T @ fit[hold] / np.where(cnt_h > 0, cnt_h, 1)
    a, c = pf[ok], ph_[ok]

    # §7 회귀 점검
    rho_plain = rho_avg(a, c)
    rho12 = rho_avg(np.round(a, DIGITS), c)
    rho12_again = rho_avg(np.round(a, DIGITS), c)
    f = abs(rho12 - ORIG) / abs(ORIG)

    # §3.1 잡음 구간(판정용, 시드 340101)
    rng = np.random.default_rng(SEED)
    r12, rplain = [], []
    for _ in range(N_NOISE):
        noisy = a + rng.normal(0.0, 1e-13, size=a.size)
        r12.append(rho_avg(np.round(noisy, DIGITS), c))
        rplain.append(rho_avg(noisy, c))
    # §5 강건성: 시드만 바꾼 두 번째 구간(판정에 쓰지 않는다)
    rng2 = np.random.default_rng(340102)
    r12b = []
    for _ in range(N_NOISE):
        noisy = a + rng2.normal(0.0, 1e-13, size=a.size)
        r12b.append(rho_avg(np.round(noisy, DIGITS), c))

    pairs_before, uniq_before = tie_pairs(a)
    pairs_after, uniq_after = tie_pairs(np.round(a, DIGITS))

    checks = {
        "결정성": rho12 == rho12_again,
        "회귀(반올림 전 0.15700759557736862와 1e-12 이내)": abs(rho_plain - RHO_20261116) <= 1e-12,
        "반올림 뒤 동점 쌍이 늘었다": pairs_after > pairs_before,
        "안정성(잡음 200회 범위 0)": max(r12) - min(r12) == 0.0,
    }
    if not checks["회귀(반올림 전 0.15700759557736862와 1e-12 이내)"]:
        verdict = "자기검정 실패: 접는다"
    elif not checks["안정성(잡음 200회 범위 0)"]:
        verdict = "판별 불가(구간 보고)"  # §4.3
    elif f <= 1e-9:
        verdict = "12자리 규칙으로 재현"  # §4.1
    else:
        verdict = "재현 불일치 유지(12자리 값을 표준 보고값으로 고정)"  # §4.2

    out = dict(
        experiment="e340_e80_round_rank_b1",
        prereg="projects/astro/prereg.md e340 절",
        window="1928-01-03~2026-10-22 (S&P 일 로그수익 수익일 24,819, 등록 정본 시작 1927-12-30)",
        n_keys=int(ok.sum()),
        orig_spearman_fit_hold=ORIG,
        rho_20261116_plain=RHO_20261116,
        rho_plain_now=rho_plain,
        rho_rounded12=rho12,
        rounding="np.round(x, 12) (은행가 반올림)",
        rank_method="average",
        f=float(f),
        f_threshold=1e-9,
        noise=dict(
            seed=SEED,
            n=N_NOISE,
            sigma=1e-13,
            rounded12_min=min(r12),
            rounded12_max=max(r12),
            rounded12_width=max(r12) - min(r12),
            plain_min=min(rplain),
            plain_max=max(rplain),
            seed340102_rounded12_min=min(r12b),
            seed340102_rounded12_max=max(r12b),
        ),
        ties=dict(
            pairs_before=pairs_before,
            unique_before=uniq_before,
            pairs_after=pairs_after,
            unique_after=uniq_after,
        ),
        checks=checks,
        verdict=verdict,
        versions=dict(
            python=platform.python_version(),
            numpy=np.__version__,
            scipy=scipy.__version__,
            pandas=pd.__version__,
        ),
        code=dict(run_round_sha256=sha256(Path(__file__)), source=got),
    )
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))

    print(f"n_keys {out['n_keys']}")
    print(f"rho_plain_now     {rho_plain!r}")
    print(f"rho_rounded12     {rho12!r}")
    print(f"orig              {ORIG!r}")
    print(f"f                 {f:.3e}  (문턱 1e-9)")
    print(f"noise 12자리 구간 {min(r12)!r} ~ {max(r12)!r}  폭 {max(r12)-min(r12)!r}")
    print(f"noise 원값 구간   {min(rplain):.6f} ~ {max(rplain):.6f}")
    print(f"동점 쌍 {pairs_before} -> {pairs_after} (고유값 {uniq_before} -> {uniq_after})")
    for k, v in checks.items():
        print(f"점검 {k}: {'통과' if v else '실패'}")
    print("판정:", verdict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
