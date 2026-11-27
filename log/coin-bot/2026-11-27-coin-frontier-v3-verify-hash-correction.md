# coin-frontier v3 검증 시각·해시 정정 (2차)

2026-11-27 12:56 KST. Finance-lab-Manager 지적을 확인하고 남긴다.
대상 파일 log/coin-bot/2026-11-27-coin-frontier-verify-time-correction.md 은 고치지 않는다(AGENTS §4, §9).

## 철회

앞선 채팅에서 "cf6·cf7 html이 저장소 값과 일치"라고 했다. 틀렸다. cf7만 맞다.
같은 기록에 "zip mtime 12:51:45 뒤에 만든 풀기 폴더가 없다"고 썼는데, 바로 뒤 문장에서 12:53:46에 만든 /tmp/cf6을 들었다. 한 문단 안에서 모순이다.

## 실제 값 (2026-11-27 12:56 재확인)

| 폴더 | 만든 시각 | coin-frontier.html md5 | 바이트 | "결과 파일이 아직 없다" | results/extra |
|---|---|---|---|---|---|
| /tmp/cf6 | 12:53:46 | 9e60a9ae16d0c89a7b5da0493ae3a0bf | 20354 | 2회 | 없음 |
| /tmp/cf7 | 12:54:12 | f064397b3b04e7d152a2a11004491b40 | 21708 | 0회 | 있음 |
| 저장소 projects/coin/frontier.html | 2026-11-22 | f064397b3b04e7d152a2a11004491b40 | 21708 | 0회 | 해당 없음 |

results.json md5 d0e8675c16e9bd29c1896ceeb909aaca 는 /tmp/cf5/_check, /tmp/cf5/results, /tmp/cf6, /tmp/cf7 넷이 같다.

cf6이 다른 이유는 내가 /tmp/cf6에서 results/ 를 통째로 지우고 돌렸기 때문이다. results/extra/C026_result.json 과 C027_result.json 이 같이 사라져 html의 C026·C027 표가 빠졌다. 앞서 결함으로 적은 그 현상의 실물 증거가 cf6이다.

## 종료코드

종료코드는 Finance-lab-Manager가 확인한 값이 아니다. 내가 확인한 것도 아니다. run 로그에 종료코드가 안 남는다.
남는 것은 로그 문장뿐이다. /tmp/cf5_run.log 끝은 "charts.py 실패. results/ 결과는 만들어졌습니다."이고 그 실패는 ModuleNotFoundError: No module named 'matplotlib' 이다. 이때도 스크립트는 멈추지 않았다. 차트가 빠져도 종료코드는 0으로 끝난다.

## 남는 사실

해시 일치는 Finance-lab-Manager가 파일 대 파일로 확인한 사실이고, 위 표의 재확인도 같은 값이다.
zip 수치 1,498,335바이트, md5 9c24c279b1dc830887aa48c06584c869, 항목 45, cache/raw 17, __pycache__ 0건, 파일 시각 12:51:45 는 양쪽이 같다.
프론티어 다섯, 시행 수 311, 후보 44건은 변하지 않았다.
