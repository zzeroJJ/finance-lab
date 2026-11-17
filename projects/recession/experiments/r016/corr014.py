"""r014 정정 요약: 비용 0 과 10bp 두 가지로 pooled D 와 양수 국가 수."""
import json
import sys

import numpy as np

import decade as D

sys.path.insert(0, "../r014")
import holdout as H


def main():
    out = {}
    for tag, cost in [("no_cost", 0.0), ("cost_10bp", 0.1)]:
        ds = []
        for s in H.load_all():
            f = H.signal(s["price"])
            idx = np.arange(H.start_index(s), len(s["price"]))
            wm = D.weights(f, "MA")
            wf = D.weights(f, "FIX12", hold=12)
            x = s["x"][idx]

            def dl(w):
                ww = w[idx]
                return 12.0 * float(np.mean(
                    (ww - ww.mean()) * x - cost * np.abs(ww - np.concatenate(([1.0], ww[:-1])))))
            ds.append({"name": s["name"], "D": dl(wm) - dl(wf)})
        out[tag] = {"pooled": float(np.mean([d["D"] for d in ds])),
                    "positive": int(sum(1 for d in ds if d["D"] > 0)),
                    "per_country": ds}
    with open("correction014.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(k, "pooled %+.3f" % v["pooled"], "positive", v["positive"], "/6")
        for d in v["per_country"]:
            print("   %-6s %+.2f" % (d["name"], d["D"]))


if __name__ == "__main__":
    main()
