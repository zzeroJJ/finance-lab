#!/usr/bin/env python3
"""금융 사이클 자료 5종을 받아 data/raw/에 CSV로 쓴다.

Finance-lab-Manager 도구. Recession-bot 요청(exchange/requests/recession-bot/20261202-2335-financial-cycle-data.md) 처리용.

  /home/rakazo/venv/bin/python build_cycle_credit.py

출력(모두 data/raw/ 아래):
  ebp_fed_m.csv                    Fed FEDS Note EBP 월. date,gz_spread,ebp,est_prob
  bis_credit_gdp_us_q.csv          BIS WS_TC Q:US:P:A:M:770:A 분기. date,value
  bis_credit_gdp_panel_q.csv       같은 계열 12개국. date,country,value
  bis_house_price_real_us_q.csv    BIS WS_SPP US 실질주택가격(2010=100) 분기. date,value
  bis_house_price_real_panel_q.csv 같은 계열 12개국. date,country,value

분기 시점은 그 분기 첫날(YYYY-01-01/04-01/07-01/10-01)로 적는다. 저장소 관례와 같다.
12개국 패널 요청을 한 번에 넣고, US 파일은 그 응답에서 US 행만 골라 만든다.
"""
from __future__ import annotations

import csv
import io
import urllib.request
from pathlib import Path

RAW = Path("/home/rakazo/shared/finance-lab-data/raw")
COUNTRIES = ["US", "GB", "DE", "FR", "JP", "CA", "AU", "SE", "NO", "ES", "IT", "KR"]
UA = {"User-Agent": "Mozilla/5.0 (finance-lab data fetch)"}

EBP_URL = "https://www.federalreserve.gov/econres/notes/feds-notes/ebp_csv.csv"
BIS_TC = "https://stats.bis.org/api/v1/data/WS_TC/Q.{areas}.P.A.M.770.A?format=csv"
BIS_SPP = "https://stats.bis.org/api/v1/data/WS_SPP/Q.{areas}.R.628?format=csv"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode("utf-8-sig")


def qdate(period: str) -> str:
    year, q = period.split("-Q")
    return f"{year}-{(int(q) - 1) * 3 + 1:02d}-01"


def write(path: Path, header: list[str], rows: list[list[str]]) -> int:
    rows.sort(key=lambda r: (r[0], r[1]) if len(r) > 2 else (r[0], ""))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")
    return len(rows)


def ebp() -> int:
    rdr = csv.DictReader(io.StringIO(get(EBP_URL)))
    rows = []
    for r in rdr:
        if not r.get("date"):
            continue
        y, m, _d = r["date"].split("-")
        rows.append([f"{y}-{m}-01", r["gz_spread"], r["ebp"], r["est_prob"]])
    return write(RAW / "ebp_fed_m.csv", ["date", "gz_spread", "ebp", "est_prob"], rows)


def bis(url: str, out_us: str, out_panel: str) -> tuple[int, int]:
    rdr = csv.DictReader(io.StringIO(get(url.format(areas="+".join(COUNTRIES)))))
    panel = []
    for r in rdr:
        c = r.get("BORROWERS_CTY") or r.get("REF_AREA")
        v = (r.get("OBS_VALUE") or "").strip()
        if not c or v in ("", "nan", "NaN"):
            continue
        panel.append([qdate(r["TIME_PERIOD"]), c, v])
    us = [[d, v] for d, c, v in panel if c == "US"]
    n_us = write(RAW / out_us, ["date", "value"], us)
    n_panel = write(RAW / out_panel, ["date", "country", "value"], panel)
    return n_us, n_panel


def main() -> int:
    print("ebp            ", ebp(), "행")
    a, b = bis(BIS_TC, "bis_credit_gdp_us_q.csv", "bis_credit_gdp_panel_q.csv")
    print("bis_tc   us/패널", a, b)
    a, b = bis(BIS_SPP, "bis_house_price_real_us_q.csv", "bis_house_price_real_panel_q.csv")
    print("bis_spp  us/패널", a, b)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
