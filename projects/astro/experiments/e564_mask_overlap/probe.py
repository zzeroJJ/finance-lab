import importlib.util, json
from pathlib import Path
import numpy as np
D = Path(__file__).parent
E563 = D.parent / "e563_mask_prevday" / "driver.py"
s = importlib.util.spec_from_file_location("d563", E563); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
F = m.build_full()
names = m.NAMES9
dates, r, mk, rfb, sha, miss = m.E.build()
Ufull = m.E.union(mk, names)
idx = np.searchsorted(dates, F["dates"].astype("int64"))
K = np.zeros(len(idx), int)
for nm in names:
    K += mk[nm][idx].astype(int)
out = {}
out["n"] = int(len(K))
out["hist"] = {int(k): int((K == k).sum()) for k in range(0, int(K.max()) + 1)}
out["mask_days"] = int((K >= 1).sum())
out["k_mean_mask"] = float(K[K >= 1].mean())
out["k_sd_mask"] = float(K[K >= 1].std(ddof=1))
resid, ctrl, cnt, ok = m.residuals(F)
x = (K - 1).astype(float)
sel = K >= 1
out["sd_r_mask"] = float(resid[sel].std(ddof=1))
out["x_var"] = float(x[sel].var(ddof=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
