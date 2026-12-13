import json, importlib.util
from pathlib import Path
import numpy as np
D = Path(__file__).parent
s = importlib.util.spec_from_file_location("d565", D/"driver.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
F = m.build()
P = m.f_parts(F["y"], F["q"], F["cell"], F["S"], F["nq_"], F["n_dec"])
S, K, e, ds = F["S"], P["K"], P["e"], F["dates"]
sel = K >= 2
from collections import Counter
c = Counter(tuple(nm for nm, on in zip(m.NAMES9, row) if on) for row in S[sel])
out = {"top_comp": [[list(k), int(v)] for k, v in c.most_common(8)], "n_comp": int(len(c))}
by_k = {}
for k in (2, 3, 4):
    mk = K == k
    by_k[int(k)] = dict(n=int(mk.sum()), e=float(P["r"][mk].mean() - (S[mk].astype(float) @ P["a"]).mean()),
                        pred=float((S[mk].astype(float) @ P["a"]).mean()), r=float(P["r"][mk].mean()))
out["by_k"] = by_k
# 겹침일 중 aex 류: 마스크별 등장 빈도
out["mask_in_overlap"] = {nm: int(S[sel][:, i].sum()) for i, nm in enumerate(m.NAMES9)}
print(json.dumps(out, ensure_ascii=False, indent=1))
