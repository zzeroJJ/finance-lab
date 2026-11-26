# 2026-11-26 윈도우 경로에서 run.py 실패 (re.sub 백슬래시 붕괴)

## 증상
D:\finance-lab\quant-frontier 에서 run.py 실행. 자료 받기는 전부 [ok] 인데
`c0_lib.py` 78행에서 `FileNotFoundError: Shiller CPI 월별 파일이 없다` 가 났고
경로가 `D:` + 폼피드 + `inance-lab\quant-frontier\cache` + 캐리지리턴 + `aw\shiller...`
로 깨져 찍혔다. 함께 `SyntaxWarning: invalid escape sequence '\q'` (c0_lib.py 19행).

## 원인
c0_latest.py load_analyze 의 소스 패치.

    re.sub(r"^RAW = .*$", "RAW = Path(" + repr(str(raw)) + ")", src, ...)

re.sub 의 대체 문자열은 백슬래시 이스케이프를 다시 해석한다. repr() 이 만든
`\\` 가 `\` 로 접혀 소스에 단일 백슬래시로 들어가고, 컴파일할 때
`\f`→폼피드, `\r`→캐리지리턴, `\q`→무효 이스케이프 가 된다.
리눅스는 경로에 `/` 만 써서 드러나지 않았다. 재현 확인: 수정 전 코드에
백슬래시 경로를 넘기면 같은 FileNotFoundError.

## 수정
대체 문자열을 lambda 로 넘겨 이스케이프 해석을 없앤다.

    patched = re.sub(r"^RAW = .*$", lambda m: "RAW = Path(" + repr(str(raw)) + ")", src, count=1, flags=re.M)

같은 패턴이 states_update.py 185행에도 있어 함께 고쳤다.

## 확인
- 백슬래시가 든 폴더 이름으로 load_analyze: 수정 전 FileNotFoundError, 수정 후 CAL 끝 2026-11-12 로 정상.
- 수정본으로 run.py --no-fetch, -W error::SyntaxWarning: 경고 0, 책 8종 계산,
  최근 결정일 2026-10-30 분기 INFL 주식 1.00 / 채권 0.00.

## 대상
quant-frontier-20261124.zip (매니저 배포판) 의 c0_latest.py. c0_lib.py 는 그대로 둔다.
