"""e523 — 배포 시점 S&P500 ETF 공시 30일 중위 호가 스프레드 수집.

사전등록 prereg.md §e523. 값은 운용사 공시 문구에서 그대로 뽑는다(재계산 없음).
사용: python3 collect.py   -> raw/<fund>.html, result.json
"""
import re, json, hashlib, subprocess, datetime
from pathlib import Path

D = Path(__file__).parent
RAW = D / "raw"; RAW.mkdir(exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
PAGES = {
    "IVV": "https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf",
    "VOO": "https://investor.vanguard.com/investment-products/etfs/profile/voo",
    "SPLG": "https://www.ssga.com/us/en/intermediary/etfs/spdr-portfolio-sp-500-etf-splg",
}
PAT = {
    "IVV": r'MedianBidAskSpread&quot;:\{&quot;visible&quot;:true,&quot;label&quot;:&quot;([^&]{0,40})&quot;[^}]{0,200}?&quot;formattedValue&quot;:&quot;([0-9.]+)%&quot;',
    "VOO": r'MedianBidAskSpread&#34;:&#34;([0-9.]+)%&#34;',
    "SPLG": r'30-Day Median Bid/Ask Spread.{0,2500}?<td class="data">([0-9.]+)%</td>',
}


def fetch(url, path):
    t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="seconds")
    code = subprocess.run(["curl", "-sS", "-L", "-m", "60", "-A", UA, "-o", str(path),
                           "-w", "%{http_code}", url], capture_output=True, text=True).stdout.strip()
    b = path.read_bytes() if path.exists() else b""
    return dict(url=url, http=code, bytes=len(b), fetched_kst=t,
                sha256=hashlib.sha256(b).hexdigest() if b else None)


def main():
    out = {"experiment": "e523_spread_disclosure", "collected_kst":
           datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="seconds"),
           "delta_star_bp": 8.00, "funds": {}}
    for k, url in PAGES.items():
        p = RAW / f"{k}.html"
        meta = fetch(url, p)
        h = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        rec = dict(meta)
        if k == "VOO":
            m = re.search(PAT[k], h)
            rec["label"] = "MedianBidAskSpread"
            rec["pct"] = float(m.group(1)) if m else None
            rec["raw_snippet"] = h[max(0, m.start() - 80):m.end() + 80] if m else None
        else:
            m = re.search(PAT[k], h, re.S)
            if k == "IVV":
                rec["label"] = m.group(1) if m else None
                rec["pct"] = float(m.group(2)) if m else None
            else:
                rec["label"] = "30-Day Median Bid/Ask Spread"
                rec["pct"] = float(m.group(1)) if m else None
            rec["raw_snippet"] = h[max(0, m.start()):m.end()] if m else None
        rec["bp"] = None if rec["pct"] is None else round(rec["pct"] * 100.0, 6)
        out["funds"][k] = rec
    vals = [v["bp"] for v in out["funds"].values() if v["bp"] is not None]
    out["max_bp"] = max(vals) if vals else None
    ivv = out["funds"]["IVV"]["bp"]
    if ivv is None or len(vals) < 3:
        out["verdict"] = "측정 불가"
    elif out["max_bp"] <= 8.00:
        out["verdict"] = "통과"
    else:
        out["verdict"] = "불통"
    net = None if ivv is None else round(2.634 - 25.02 * ivv / 100.0, 4)
    out["net_increment_pct_yr"] = net
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: (v["bp"], v["label"], v["http"]) for k, v in out["funds"].items()},
                     ensure_ascii=False, indent=1))
    print("max", out["max_bp"], "verdict", out["verdict"], "net", net)


if __name__ == "__main__":
    main()
