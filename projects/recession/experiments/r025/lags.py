import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "result.json"), encoding="utf-8"))


def m(s):
    y, mo = s.split("-")
    return int(y) * 12 + int(mo) - 1


ev = [e for e in d["events"] if e.get("h_ym") and e.get("p_ym") and e.get("e_ym")]
hp = [m(e["p_ym"]) - m(e["h_ym"]) for e in ev]
pe = [m(e["e_ym"]) - m(e["p_ym"]) for e in ev]
he = [m(e["e_ym"]) - m(e["h_ym"]) for e in ev]
print("paired", len(ev), "of", len(d["events"]))
print("median H->P", st.median(hp), "mean", round(sum(hp) / len(hp), 2))
print("median P->E", st.median(pe), "mean", round(sum(pe) / len(pe), 2))
print("median H->E", st.median(he))
print("both true", sum(1 for e in ev if e["h_lt_p"] and e["p_lt_e"]), "/", len(ev))
print("both false", sum(1 for e in ev if not e["h_lt_p"] and not e["p_lt_e"]))
print("H<P", sum(1 for e in ev if e["h_lt_p"]), "P<E", sum(1 for e in ev if e["p_lt_e"]))
print("dropped", [e["h_ym"] for e in d["events"] if not (e.get("p_ym") and e.get("e_ym"))])
for e in ev:
    print(e["h_ym"], e["p_ym"], e["e_ym"], m(e["p_ym"]) - m(e["h_ym"]), m(e["e_ym"]) - m(e["p_ym"]))
