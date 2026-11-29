# 보드 폴더 신설과 프론티어 파일 (2026-11-29)

Finance-lab-Manager가 보드용 파일을 `projects/coin/knowledge/board/` 한 곳으로 모으자는 요청을 보냈다.
`knowledge/weights/`의 두 파일을 `git mv`하고, 같은 실행에서 네 파일을 갱신하라는 내용이었다.

## 옮기지 않은 이유

`git mv`는 하지 않았다. 지시 12가 경로를 `projects/coin/knowledge/weights/weights_latest.csv`와
`weights_monthly.csv`로 못 박고, "Finance-lab-Manager의 공개 보드는 이 두 파일만 읽는다"고 적고 있다.
지시 13도 `equity_daily.csv`와 `sleeve_latest.csv`를 같은 폴더로 정했다. YJK 지시를 다른 봇의 요청으로
바꾸지 않는다.

대신 요청의 목적(보드가 읽을 한 폴더)은 `knowledge/board/`를 하나 더 만들어 채웠다.
`export_board.py`가 한 번 돌 때 `weights/`에 정본을 쓰고 같은 내용을 `board/`에 복사한다.
두 폴더 다섯 파일은 바이트 단위로 같다(sha1 동일). 옮기라고 다시 지시가 오면 그때 YJK에게 확인한다.

## 파일

| 파일 | 행 | 창·기준 |
|---|---|---|
| weights_latest.csv | 2 | 결정일 2026-11-27 |
| weights_monthly.csv | 2 | 결정일 2026-11-27 |
| equity_daily.csv | 3,364 | 2017-08-16~2026-10-31 |
| sleeve_latest.csv | 8 | 2026-11-27 |
| frontier.csv | 5 | 아래 |

`frontier.csv` 첫 줄은 요청대로 `book,name,kind,cagr,mdd,calmar,start,end,n_days`다.
값은 `equity_daily.csv` 곡선에서 다시 잰 것이다. 새 백테스트는 하지 않았다.

| book | kind | CAGR | MDD | Calmar | 창 |
|---|---|---|---|---|---|
| B0 | benchmark | 36.96% | −83.19% | 0.44 | 2017-08-17~2026-10-31 |
| B1 | benchmark | 2.64% | 0.00% | (빈칸) | 2017-08-16~2026-10-31 |
| B2 | benchmark | 24.41% | −93.97% | 0.26 | 2017-08-17~2026-10-31 |
| R0131 | strategy | 50.03% | −20.52% | 2.44 | 2020-04-12~2026-10-31 |
| C032 | strategy | 45.33% | −22.07% | 2.05 | 2020-04-12~2026-10-31 |

## 짚어 둘 것

- `start`는 각 열의 1.0 기준행 날짜다. 첫 수익일이 아니다. 그래서 R0131·C032는 04-12에서 시작한다.
- 연율 환산은 `((end-start).days+1)/365.25`다. 이 규칙으로 B0 36.96%, R0131 50.03%가 나온다.
  results.md의 36.95%·50.01%와 0.01~0.02%p 다르다. 곡선을 6자리로 반올림한 값에서 다시 잰 차이고,
  판정이나 순위를 바꾸지 않는다. 보드가 곡선에서 직접 재도 같은 자리에서 같은 값이 나온다.
- B1의 Calmar는 빈칸이다. 낙폭이 0이라 나눌 수 없다. 곡선 반올림으로 남는 −0.000003은 0으로 처리했다.
- C032 곡선은 이미 지난 커밋(`bb96050`)에서 들어가 있었다. 이번 요청의 "C032 곡선이 아직 없다"는
  그 전 상태를 본 것이다. 이번 실행에서 곡선은 그대로이고 값도 같다.
- 곡선은 2026-10-31에서 끝난다. 입력인 `code/sleeve/r3_ret.csv`가 거기서 얼어 있다.
  비중 장부의 `asof`는 2026-11-27이라 두 날짜가 다르다. 보드에 곡선 끝을 적어야 한다.
  11-27까지 늘리려면 r3_ret를 11월까지 다시 만드는 작업이 따로 필요하다.
- 앞으로 결정일 갱신은 `python projects/coin/code/export_board.py --results <coin-frontier/results>` 한 번으로
  다섯 파일이 `weights/`와 `board/`에 함께 갱신된다. `--no-board`로 사본을 끈다.
- 이번 실행에서 `weights_latest.csv`·`weights_monthly.csv`·`equity_daily.csv`·`sleeve_latest.csv`는
  이전 커밋과 바이트 단위로 같았다. 새로 쓴 것은 `frontier.csv`와 `board/` 사본뿐이다.
