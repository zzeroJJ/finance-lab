import json
import subprocess

new = json.load(open("/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab/projects/recession/experiments/r025/result.json", encoding="utf-8"))
old_raw = subprocess.run(["git", "-C", "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab",
                          "show", "HEAD:projects/recession/experiments/r025/result.json"],
                         capture_output=True, text=True).stdout
old = json.loads(old_raw)

for k in ("n_h_peaks", "n_paired", "S"):
    print(k, "old(std)", old[k], "new(np)", new[k])

for col in ("h", "p", "e"):
    a, b = old["peaks"][col], new["peaks"][col]
    print(col, "std", len(a), "np", len(b), "diff", [x for x in a if x not in b], [x for x in b if x not in a])

oe = {e["h_ym"]: e for e in old["events"]}
for e in new["events"]:
    o = oe.get(e["h_ym"])
    if o is None:
        print("only np:", e["h_ym"])
    elif o["p_ym"] != e["p_ym"] or e["e_ym"] != o["e_ym"]:
        print("diff", e["h_ym"], "std", o["p_ym"], o["e_ym"], "np", e["p_ym"], e["e_ym"])
