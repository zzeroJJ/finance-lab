#!/usr/bin/env python3
"""q002 자료 수집. 원자료는 data/raw/에만 두고 커밋하지 않는다.

출처
  - CPIAUCSL ALFRED all-vintage: FRED ALFRED API로 내려받은 원장의 사본.
    원장 위치 /home/rakazo/shared/refs/0001_quant/results/runs/_alfred/ (커밋 7269013, 읽기 전용 참조).
  - Shiller ie_data.xls: shillerdata.com 이 링크하는 최신본을 내려받아 Data 시트를 CSV로 옮긴다.
  - French 49 Industry Portfolios: Ken French 라이브러리 zip 중 Average Value Weighted Returns -- Monthly.
  - Fidelity Select 33개 펀드 일별 조정종가: _floor_live/data/fid_select_adjclose.csv.gz 사본(같은 참조 커밋).

사용: uv run --with pandas --with xlrd python3 data/fetch/fetch_quant_q002.py
      (pandas·xlrd가 있는 환경이면 python3로 바로 실행해도 된다)
산출: data/raw/cpiaucsl_alfred_vintages.csv
      data/raw/shiller_ie_data_monthly.csv
      data/raw/french_49_industry_monthly.csv
      data/raw/fid_select_adjclose.csv.gz
      data/raw/quant_q002_sha256.txt
"""
import hashlib
import io
import os
import urllib.request
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
REFS = os.environ.get("QUANT_REFS", "/home/rakazo/shared/refs/0001_quant")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) finance-lab quant-bot q002"}

URL_SHILLER = (
    "https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/"
    "1449043e-a1ed-4e2e-8e9c-7b9a2a064493/ie_data.xls?ver=1791297298731"
)
URL_FRENCH49 = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/49_Industry_Portfolios_CSV.zip"
)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cpiaucsl():
    src = os.path.join(REFS, "results/runs/_alfred/CPIAUCSL_alfred_all_vintages.csv")
    dst = os.path.join(RAW, "cpiaucsl_alfred_vintages.csv")
    with open(src, "rb") as f:
        blob = f.read()
    with open(dst, "wb") as f:
        f.write(blob)
    return dst


def shiller():
    blob = get(URL_SHILLER)
    xls = os.path.join(RAW, "ie_data.xls")
    with open(xls, "wb") as f:
        f.write(blob)
    df = pd.read_excel(xls, sheet_name="Data", header=None)
    # 0:Date 1:P 2:D 3:E 4:CPI 6:GS10 12:CAPE. 행 0-7은 여러 줄 머리글.
    rows = []
    for _, r in df.iterrows():
        raw = r[0]
        if not isinstance(raw, float) or raw != raw or raw < 1871:
            continue
        s = f"{raw:.2f}"
        year, month = s.split(".")
        if not (1 <= int(month) <= 12):
            continue
        rows.append(
            {
                "month": f"{year}-{int(month):02d}",
                "sp_price": pd.to_numeric(r[1], errors="coerce"),
                "cpi": pd.to_numeric(r[4], errors="coerce"),
                "gs10": pd.to_numeric(r[6], errors="coerce"),
                "cape": pd.to_numeric(r[12], errors="coerce"),
            }
        )
    out = pd.DataFrame(rows).drop_duplicates("month").sort_values("month")
    dst = os.path.join(RAW, "shiller_ie_data_monthly.csv")
    out.to_csv(dst, index=False, float_format="%.10g")
    return dst


def french49():
    blob = get(URL_FRENCH49)
    z = zipfile.ZipFile(io.BytesIO(blob))
    name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
    lines = z.read(name).decode("latin-1").split("\n")
    start = None
    for i, ln in enumerate(lines):
        if "Average Value Weighted Returns -- Monthly" in ln:
            start = i
            break
    if start is None:
        raise RuntimeError("monthly VW section not found")
    header = [c.strip() for c in lines[start + 1].split(",")]
    rows = []
    for ln in lines[start + 2 :]:
        s = ln.strip()
        if not s or not s[0].isdigit():
            break
        parts = [p.strip() for p in s.split(",")]
        if len(parts) != len(header):
            continue
        ym = parts[0]
        rows.append([f"{ym[:4]}-{ym[4:6]}"] + [float(p) for p in parts[1:]])
    out = pd.DataFrame(rows, columns=["month"] + header[1:])
    num = out.columns[1:]
    # -99.99 / -999 는 결측 표시다. NaN으로 두고 계산에서 뺀다.
    out[num] = out[num].mask(out[num] <= -99)
    dst = os.path.join(RAW, "french_49_industry_monthly.csv")
    out.to_csv(dst, index=False, float_format="%.6g")
    return dst


def fid_prices():
    src = os.path.join(REFS, "results/runs/_floor_live/data/fid_select_adjclose.csv.gz")
    dst = os.path.join(RAW, "fid_select_adjclose.csv.gz")
    with open(src, "rb") as f:
        blob = f.read()
    with open(dst, "wb") as f:
        f.write(blob)
    return dst


def main():
    os.makedirs(RAW, exist_ok=True)
    paths = [cpiaucsl(), shiller(), french49(), fid_prices()]
    lines = []
    for p in paths:
        dig = sha256(p)
        lines.append(f"{dig}  {os.path.basename(p)}")
        print(f"{dig}  {os.path.basename(p)}  {os.path.getsize(p)} bytes")
    with open(os.path.join(RAW, "quant_q002_sha256.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
