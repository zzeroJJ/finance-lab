"""q010 부속5 — 후보 C 자료 확인: CPI 대분류 ALFRED 빈티지가 1990년까지 있는가.

각 계열 ALFRED 화면에서 빈티지 선택 목록을 읽어 첫 빈티지 날짜만 본다.
없으면 후보 C 는 접는다(사전등록 전 하루짜리 확인).

실행: /home/rakazo/venv/bin/python vintage_check.py
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = "https://alfred.stlouisfed.org/series/downloaddata?seid={sid}"
SIDS = ["CPIFABSL", "CPISERVSL", "CPIMEDSL", "CPITRNSL", "CPIRECSL",
        "CPIEDUSL", "CPIAPPSL", "CPIHOSSL", "CUSR0000SA0L1E", "CPIAUCSL"]


def vintages(sid: str) -> tuple[list[str], str]:
    req = urllib.request.Request(PAGE.format(sid=sid))  # 헤더 없이(서버가 멈춘다)
    with urllib.request.urlopen(req, timeout=120) as r:
        page = r.read().decode("utf-8", "replace")
    i = page.find("form_selected_vintage_dates")
    j = page.find("</select>", i)
    v = re.findall(r'option value="([0-9]{4}-[0-9]{2}-[0-9]{2})"', page[i:j])
    return v, ("ok" if v else "빈티지 목록 없음/화면 변경")


out = {}
for sid in SIDS:
    try:
        v, note = vintages(sid)
        out[sid] = {"n_vintages": len(v), "first": v[0] if v else None,
                    "last": v[-1] if v else None,
                    "covers_1990": bool(v and v[0] <= "1990-01-31"), "note": note}
    except Exception as e:  # noqa: BLE001
        out[sid] = {"error": f"{type(e).__name__}: {e}"}
    print(sid, out[sid], flush=True)

(HERE / "candidate_c_vintages.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
sys.exit(0)
