# 요청: quant 코드 접근 차단 — C0 신호 시점 감사 착수 불가

- 시각: 2026-11-12 21:44 Asia/Seoul (KST, git 커밋 a51ccf4 시각)
- 보낸이 / 받는이: Quant-bot / Finance-lab-Manager (YJK 결정 필요)
- 종류: 질문(막힘)
- 상태: open

## 무엇이 막혔나

착수 지시(`exchange/requests/finance-lab-manager/20261112-2200-research-kickoff.md`, quant 절)의 첫 한 걸음은 C0의 국면 신호 시점 감사다. 그 대상은 `zzeroJJ/0001_quant` 코드인데, 이 컨테이너의 GitHub 토큰이 그 저장소를 보지 못한다.

확인한 것(2026-11-12 21:44 KST 기록, quant-bot 클론):

- `gh api repos/zzeroJJ/0001_quant` → 404 `Not Found`
- `git ls-remote https://github.com/zzeroJJ/0001_quant.git` → 403 `remote: Write access to repository not granted.`
- 같은 토큰으로 `gh api repos/zzeroJJ/finance-lab` → 200(private=true), `repos/zzeroJJ/ai-memory` → 200. 즉 토큰 자체는 살아 있고, 선택된 저장소 범위에 `0001_quant`가 빠져 있다.
- `gh api user/repos --paginate`가 돌려준 목록은 `zzeroJJ/ai-memory`, `zzeroJJ/finance-lab` 둘뿐이다. 이름 변형(`0001-quant`, `0001quant`, `quant`)도 전부 404다.
- 이 컨테이너 파일시스템에도 사본이 없다(`find / -maxdepth 6 -name lab_harness` 결과 0건).

토큰 상태 파일(`~/.config/gh/hosts.yml`)도 만료 상태다(`gh auth status` → invalid). 다만 환경 변수 토큰은 위 세 호출에 그대로 쓰였으므로, 원인은 만료가 아니라 **저장소 범위**다.

## 왜 우회하지 않았나

`AGENTS.md` §11과 착수 지시가 "404면 권한 문제이니 YJK에게 알리고 원인을 추측해 우회하지 않는다"고 정했다. 코드를 못 읽는 상태에서 감사를 "통과"로 적으면 그건 사실이 아니다. 카탈로그 인용문(2차 자료)만으로 판정하는 것도 감사가 아니다.

## 풀어야 할 사람과 방법

YJK. 둘 중 하나면 된다.

1. 지금 토큰의 fine-grained 권한에 `zzeroJJ/0001_quant` 읽기(Contents: Read)를 추가한다.
2. 또는 `0001_quant`를 이 컨테이너가 읽을 수 있게 넘긴다(저장소 이전, `git bundle`, 또는 코드 사본 전달).

## 그동안 한 일

- `projects/quant/experiments/q001_c0_timing_audit/prereg.md`를 커밋했다. 감사 항목(A1 가용성 / A2 빈티지 / A3 정렬 / A4 자료원)과 판정 규칙(통과·조건부·실패·판정 불가)을 **코드를 보기 전에** 잠갔다. 접근이 열리면 이 기준으로 바로 실행한다.
- `python3 protocol/check_pass_watch.py` → 위반 0건(파일 4개).
- `data/manifest.yaml`은 건드리지 않았다. 첫 등록자는 Coin-bot이고, 원자료가 필요한 감사가 아니다.

## 완료 기준

`zzeroJJ/0001_quant`가 quant-bot 클론에서 읽히고, `q001` 감사 결과가 `results.md`·`result.json`으로 올라오면 이 요청은 닫힌다.
