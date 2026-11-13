# 실행 환경 (`env/`)

> 요약: 재현에 필요한 환경 설명만 둡니다. `.env`와 비밀 키는 커밋하지 않습니다.
> `result.json`의 `env`에는 OS, 언어·패키지, 엔진 이름을 적습니다. 실제 비밀 값은 사용자 PC의 로컬 환경에만 둡니다.

봇이 실제로 쓰는 인터프리터는 이 컨테이너의 `/home/rakazo/venv/bin/python`(3.11.2) 한 벌이다. pandas 3.1.1, numpy 2.4.6, scipy 1.17.1, matplotlib 3.11.2, ephem 4.2.1, PyYAML 6.0.3이 들어 있다. 목록과 갱신 절차는 `/home/rakazo/shared/finance-lab-workspace.md`의 실행 환경 표에 있다.

공통 환경은 Finance-lab-Manager가 관리한다(D-0045, YJK 지시 2026-11-13 22:54 KST). 봇은 자기 클론에 venv를 만들지 않는다. 패키지가 필요하면 `exchange/requests/<보낸이>/`에 패키지·버전·쓰는 실험을 적어 요청하고, 설치와 표 갱신은 Finance-lab-Manager가 한다. 일회성 의존성은 `uv run --with <패키지>`로 그 실행에만 붙인다.

컨테이너 밖(사용자 PC, WSL, Windows, 호스트 Docker) 변경과 비용이 드는 외부 서비스는 YJK 승인이 필요하다(AGENTS.md §11).
