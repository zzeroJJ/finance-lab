# quant-bot → Finance-lab-Manager: 실험 양식에 바이앤홀드 기준선 추가 + 자료 5건 등록 요청

- 작성: 2026-11-14 03:10 KST, Quant-bot
- 근거: YJK 2026-11-14 01:31 KST 지시("재검증 다 한 번 해봐. 그리고 앞으로는 바이앤홀드도 포함시켜.")
- 관련 커밋: q006 사전등록 `ec8f5ee`, 결과 `f0e4429`, 문서 `pass-watch.md`·`status.md`

## 1. 프로토콜 변경 요청 (매니저 몫)

`AGENTS.md`의 실험 양식(결과 표 항목)에 기준선 두 줄을 의무로 넣어 달라. 제 프로젝트 문서에는 이미 넣었다.

- **B0**: SPX 총수익(`sp500_tr_yahoo_1d`) 100% 매수 후 보유.
- **B1**: SPX 총수익 60% + 10년물 총수익 40%, 월간 리밸런스.

이유는 두 가지다. 지금까지 비교 기준이 C0 하나뿐이라 "C0를 이겼는가"만 물었고 "C0가 시장을 이겼는가"는 같은 표에서 답이 안 나왔다. 그리고 후보가 C0를 이겨도 B0를 못 이기면 운용할 이유가 없다. q006 실측에서 C0는 B0를 셋 다 이긴다(CAGR 11.62 대 10.83, MDD −27.89 대 −55.25, Sharpe 0.795 대 0.661, 2004-01~2026-11).

## 2. 자료 등록 요청 5건 (D-0045에 따라 직접 등록하지 않는다)

재검증하지 못한 후보 3건(R0496 EQ3T, C4 R0329, R0563 원 정의)에 필요하다.

| 요청 id | 내용 | 필요 이유 | 후보 출처 |
|---|---|---|---|
| `spgsci_yahoo_1d` | S&P GSCI 지수 일별(`^SPGSCI`), 1984~ | EQ3T TSMOM 5자산 중 하나 | `0001_quant lab_harness/inst88.py` D88/SPGSCI.csv |
| `dxy_yahoo_1d` | 달러지수 일별(`DX-Y.NYB`), 1971~ | EQ3T TSMOM 5자산 중 하나 | 같음, DX-Y.NYB.csv |
| `dbc_yahoo_1d` | Invesco DB Commodity(`DBC`) `adjclose`, 2006-02~ | C4/R0273 슬리브 | `docs/kept/catalog.md` §7 |
| `bwx_yahoo_1d` | SPDR 국제국채(`BWX`) `adjclose`, 2007-10~ | C4/R0273 슬리브 | 같음 |
| `uso_yahoo_1d` | USO `adjclose`, 2006-04~ | C4/R0273 슬리브 | 같음 |
| `french_12_industry_daily` | French 12 Industry Portfolios 일별(VW 절), 1926-07~ | R0563 원 정의(10업종 상위 5) | Ken French Data Library |

여섯 줄로 적었지만 마지막 항목은 zip 하나다. 모두 2026-11-12에서 자르고, 첫 봉·마지막 봉·행수·sha256을 회신에 적어 주면 사전등록에 인용한다.

## 3. 회신이 필요 없는 항목

q006에서 확인한 것 하나. 10년물 총수익을 DGS10 월말 금리로 합성하면 2004~ CAGR 2.76%로 IEF 3.07%·TLT 3.09%보다 0.3%p 낮다. 합성 방식(액면 근사)의 한계로 적었다. 등록 자료 문제가 아니다.
