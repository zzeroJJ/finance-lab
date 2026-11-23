"""r027 자료 점검: 필요한 계열의 시작·끝과 겹치는 구간을 센다. 판정 없음."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "experiments", "r016"))
import decade as D  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw")


def ser_csv(path, col, date_col=0, fmt="dash"):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        next(fh)
        for line in fh:
            c = line.strip().replace("\r", "").split(",")
            if len(c) <= col:
                continue
            try:
                if fmt == "dash":
                    k = D.mk(c[date_col][:10])
                elif fmt == "ym":
                    k = D.mk(c[date_col][:7])
                else:
                    p = c[date_col].split("/")  # MM/DD/YYYY
                    k = int(p[2]) * 12 + int(p[0]) - 1
                v = float(c[col])
            except (ValueError, IndexError):
                continue
            out[k] = v
    return out


def indpro_final():
    """ALFRED 빈티지 파일에서 관측일마다 가장 늦은 빈티지 값을 고른다."""
    path = os.path.join(RAW, "indpro_alfred_vintages_20261115.csv")
    best = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        next(fh)
        for line in fh:
            c = line.strip().replace("\r", "").split(",")
            if len(c) < 4:
                continue
            try:
                rs = c[0][:10]
                k = D.mk(c[2][:10])
                v = float(c[3])
            except ValueError:
                continue
            if k not in best or rs > best[k][0]:
                best[k] = (rs, v)
    return {k: v for k, (_, v) in best.items()}


def span(name, d):
    ks = sorted(d)
    print("%-10s %5d  %s ~ %s" % (name, len(ks), D.ym_str(ks[0]), D.ym_str(ks[-1])))
    return ks


def main():
    us = D.load_us()
    m = {k: i for i, k in enumerate(us["month"])}
    print("market %d %s ~ %s" % (len(m), D.ym_str(us["month"][0]), D.ym_str(us["month"][-1])))

    unrate = ser_csv(os.path.join(RAW, "unrate_fred.csv"), 1)
    baa = ser_csv(os.path.join(RAW, "baa_fred.csv"), 1)
    cape, gs10 = {}, {}
    with open(os.path.join(RAW, "shiller_ie_data_monthly.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 5:
                continue
            k = D.mk(c[0])
            try:
                cape[k] = float(c[4])
            except ValueError:
                continue
            try:
                gs10[k] = float(c[3])
            except ValueError:
                continue
    ip = indpro_final()
    vix = ser_csv(os.path.join(RAW, "cboe_vix_history.csv"), 4, fmt="mdy")

    for nm, d in [("unrate", unrate), ("baa", baa), ("cape", cape), ("gs10", gs10),
                  ("indpro", ip), ("vix", vix)]:
        span(nm, d)

    # 판정 표본: y(향후 12개월 낙폭) 계산에 12개월이 더 필요하다
    common = set(us["month"]) & set(unrate) & set(baa) & set(cape) & set(gs10) & set(ip)
    ks = sorted(common)
    print("F2 4축 공통 %d개월 %s ~ %s" % (len(ks), D.ym_str(ks[0]), D.ym_str(ks[-1])))
    last_t = us["month"][-1] - 12
    usable = [k for k in ks if k <= last_t]
    print("판정 표본 %d개월 %s ~ %s" % (len(usable), D.ym_str(usable[0]), D.ym_str(usable[-1])))
    vk = sorted(set(usable) & set(vix))
    print("VIX 패널 %d개월 %s ~ %s" % (len(vk), D.ym_str(vk[0]), D.ym_str(vk[-1])))


if __name__ == "__main__":
    main()
