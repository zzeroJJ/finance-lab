# 2026-12-10 e450 — DGS10 등록 항목의 빈 값 개수가 manifest와 다르다

실측(2026-12-10 02:0x KST, `data/raw`):

| 파일 | 행 | 빈 값 | 창 |
|---|---|---|---|
| `fred_dgs10_20261026.csv` | 16,910 | **721** | 1962-01-02~2026-10-26 |
| `DGS10.csv` (`fred_dgs10`) | 16,938 | **721** | 1962-01-02~2026-12-07 |
| `dgs2_fred.csv` | 13,179 | 554 | 1976-06-01~2026-12-07 |
| `dgs30_fred.csv` | 12,993 | 546 | 1977-02-15~2026-12-07 |

`data/manifest.yaml`의 `fred_dgs10_20261026` notes는 "빈 값 546행은 평일 휴장일"이라고 적고 있다. 546은 `dgs30_fred`의 실측값과 같다. sha256은 일치한다(`66cb30f5…`). 값·해시는 문제가 없고 notes의 개수만 틀렸다.

manifest는 Finance-lab-Manager만 고칠 수 있어(D-0045) 손대지 않았다. e450의 판정에는 영향이 없다(빈 값 처리는 관측값 유무만 본다).

확인 방법:

```
cd ~/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/data/raw
python3 -c "import pandas as pd; d=pd.read_csv('fred_dgs10_20261026.csv'); print(len(d), d.DGS10.isna().sum())"
```
