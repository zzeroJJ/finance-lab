"""r174 판정 밖 진단: 실시간 대 최종값 예측 차이와 개정 폭의 관계."""
import importlib.util, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("r174run", os.path.join(HERE, "run.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

d = m.R27RUN.build()
month = d["month"]; y = d["y"]
dU, dIP = m.rt_series(month, m.month_end_day)
ok = np.isfinite(np.column_stack([y, d["vol12"], d["ddpeak"], d["spread"], d["cape"],
                                  d["dunemp"], d["ipyoy"], dU, dIP])).all(1)
idx = np.flatnonzero(ok); month_i = month[idx]
one = np.ones((len(idx), 1))
X1 = np.column_stack([one, d["vol12"][idx], d["ddpeak"][idx]])
X2f = np.column_stack([X1, d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
X2r = np.column_stack([X1, d["spread"][idx], d["cape"][idx], dU[idx], dIP[idx]])
k0, k1 = m.mk(m.ORIGIN_START), m.mk(m.ORIGIN_END)
orig = [i for i in range(len(idx)) if k0 <= month_i[i] <= k1 and i >= m.MIN_TRAIN]
_, L1, L2, ys, q1, qs = m.losses(month_i, y[idx], None, X1, {"fin": X2f, "rt": X2r}, orig)
dp = np.abs(qs["rt"] - qs["fin"])
out = {
  "n_origins": len(orig),
  "pred_mean_abs_diff_pp": float(dp.mean()),
  "pred_max_abs_diff_pp": float(dp.max()),
  "frac_pred_diff_gt_0.5pp": float(np.mean(dp > 0.5)),
  "loss_M2_fin": float(L2["fin"].mean()),
  "loss_M2_rt": float(L2["rt"].mean()),
  "loss_diff_pct_of_M2": float(100.0 * (L2["rt"].mean() - L2["fin"].mean()) / L2["fin"].mean()),
}
print(json.dumps(out, indent=2, ensure_ascii=False))
open(os.path.join(HERE, "diag.json"), "w").write(json.dumps(out, indent=2, ensure_ascii=False))
