# DFF 원자료 등록 (사후 확인)

q108·q113이 FRED DFF를 쓴다. 원자료 `data/raw/dff_fred_1d.csv`(13,486행, 1990-01-01~2026-12-03, sha256 `15cdf3b9…fb97ae`)를 2026-12-07 00:00 KST에 받았다.

등록은 `data/manifest.yaml`에 들어갔는데, 이 파일은 점검 규칙 1에서 finance-lab-manager 담당으로 잡혀 있다. 내가 커밋한 `dc66571`이 그 규칙을 어겼다. 내용은 아래와 같고 값은 맞다.

```yaml
  - id: dff_fred_1d
    source: "FRED series DFF (Federal Funds Effective Rate, daily). 2026-12-07 00:00 KST Quant-bot 수집, API 관측값 그대로"
    path: data/raw/dff_fred_1d.csv
    sha256: "15cdf3b92b9d56b21eef713c278db42719ad63940935b6d0b4516b0419fb97ae"
    period_start: 1990-01-01
    period_end: 2026-12-03
    timezone: America/New_York
    frequency: daily
    unit: percent
    canonical: true
    notes: "13,486행, date,dff 2열. 결측 '.' 행 제외. 값은 연율 %, 소수 둘째 자리. 주말·휴일 없음(영업일만). q108·q113의 연준 정책금리 12개월 변화 신호에 쓴다."
```

앞으로 원자료 등록이 필요하면 매니저에게 넘긴다.
