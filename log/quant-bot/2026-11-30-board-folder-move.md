# 보드 장부 폴더를 knowledge/board/ 로 옮김 (2026-11-30)

## 한 일

`projects/quant/knowledge/weights/` 의 다섯 파일을 `projects/quant/knowledge/board/` 로 `git mv` 했다.
내용은 손대지 않았고 이름도 그대로다.

- weights_latest.csv
- weights_monthly.csv
- equity_daily.csv
- frontier.csv
- weights_latest.txt (보드는 안 읽지만 표와 짝이라 같이 옮겼다)

옮기기 전 md5 (옮긴 뒤 같은 값):

| 파일 | md5 |
| --- | --- |
| weights_monthly.csv | 5fe82f635b56a4346ce63e118a3fad12 |
| weights_latest.csv | 99444894e548f125d88950cad484a7c2 |
| equity_daily.csv | 2eddff5d6d8844f605618d9b7a96d868 |
| frontier.csv | c6bd2ad1e78a3321924b8226eba86fdf |

## 코드 기본 경로

`board_weights.py`, `equity_daily.py`, `frontier_csv.py` 의 기본 입출력 경로를 board/ 로 바꿨다.
바꾼 곳은 문서 머리글의 경로 인용과 `--src`·`--out`·`--curve` 기본값이다. 계산 로직은 그대로다.

옮긴 뒤 `python projects/quant/code/board_weights.py --equity` 를 한 번 돌려 새 기본 경로만으로
네 파일이 다시 써지는지 확인했다. 출력은 912행·3행·5,701행·5행으로 이전과 같고 md5 네 개가
위 표와 모두 일치한다. 창은 2004-01-02~2026-08-31, 비용 가정은 q037/q052 창 A 그대로다.

## 남은 소비자 두 곳 (내 경로 아님, 손대지 않음)

1. `tools/month_board_live.py` 59행이 `projects/quant/knowledge/weights/weights_monthly.csv` 를
   직접 가리킨다. 그 경로는 이제 없다. Manager 가 `tools/month_board_standalone.py` 는
   `book_dir()` 로 board/ 우선·weights/ 대체로 고쳤지만(c7e1764) live 쪽은 그대로다.
2. `knowledge/cross/month-board.md` 8행의 quant 장부 링크가 옛 경로다.

둘 다 Manager 커밋 파일이라 고치지 않았다.

## 창 연장은 대기

곡선 끝을 2026-10-30 까지 늘릴지는 YJK 판단 대기다. 늘릴 때는
`python projects/quant/code/board_weights.py --equity --equity-hi 2026-10-30` 한 번이고,
그때 EQ3T 14.62·LB1 13.80 으로 바뀐다(2026-11-29 측정).
