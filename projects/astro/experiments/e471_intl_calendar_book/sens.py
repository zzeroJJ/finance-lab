"""e471 사전등록 밖 서술용 진단: 미국 동조 성분을 뺀 뒤에도 남는가, S&P 참고 북의 반쪽."""
import json, importlib.util
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("d", "driver.py")
d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)

dates0, r0, m0, rfb0, br0, keep0, K0, sha, miss = d.build()
dates, U = dates0[keep0], d.union(m0, d.NAMES9)[keep0]
br, rsp, rf = br0[keep0], r0[keep0], rfb0[keep0]
n = len(br)
w = U.mean()

# 베타: 표본 전체 일별 회귀로 고정 (사전등록 밖, 서술)
beta = float(np.cov(br, rsp)[0, 1] / np.var(rsp, ddof=1))
res = br - beta * rsp
gA, _ = d.gross(res, U, rf)
gC, _ = d.const_book(res, rf, w, d.rebal_mask(dates))
yrs = d.years_of(dates)
f_res = (d.cagr(gA, yrs) - d.cagr(gC, yrs)) * 100.0
p_res, se_res, _ = d.boot_f(gA, gC, yrs)
h = dates < np.datetime64(d.SPLIT)
f_res_h = [ (d.cagr(gA[k], d.years_of(dates[k])) - d.cagr(gC[k], d.years_of(dates[k]))) * 100.0 for k in (h, ~h) ]

# S&P 참고 북 반쪽
sp = d.run(dates0, m0, rfb0, r0, keep0)
h1, h2 = d.half_f(sp["dates"], sp["gM"], sp["gC"], d.SPLIT)
h1b, h2b = d.half_f(sp["dates"], sp["gM"], sp["gC"], d.HALF2)
# 바스켓 마스크일/비마스크일 평균
out = dict(beta=beta, f_resid=f_res, p_resid=p_res, se_resid=se_res, halves_resid=f_res_h,
           sp_halves_2012=[h1, h2], sp_halves_2008=[h1b, h2b],
           mean_mask_bp=float(br[U].mean()), mean_non_bp=float(br[~U].mean()),
           mean_mask_sp_bp=float(rsp[U].mean()), mean_non_sp_bp=float(rsp[~U].mean()),
           corr=float(np.corrcoef(br, rsp)[0, 1]))
Path("sens.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
