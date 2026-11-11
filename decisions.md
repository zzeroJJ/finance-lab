# 결정 기록 (ADR)

> 요약: 중요한 결정을 D-0001부터 순서대로 기록합니다.
> 삭제하지 않고, 바꿀 때는 새 결정을 추가하고 기존 상태를 `대체됨(D-xxxx)`으로 표시합니다.
> 형식: 맥락 / 결정 / 결과.

## D-0001 finance-lab 설립 (2026-11-11)
- 상태: 채택
- 맥락: 금융 연구(astro, coin, quant)를 재현 가능한 코드와 함께 한 저장소에서 이어가기 위해, 기록 전용 보관소와 분리된 독립 저장소가 필요했다. YJK가 2026-11-11에 `zzeroJJ/finance-lab` 설립을 승인했다.
- 결정:
  - 이 저장소는 비공개이며, 연구 기록과 이후의 코드를 담는다. 원자료와 비밀은 넣지 않는다.
  - Rakazo가 `astro`, `coin`, `quant`의 연구를 소유하고, 프로젝트 기록과 코드를 작성한다. 실행 전에 사전등록하고, System-Manager의 사전 검토를 기다리지 않는다.
  - System-Manager는 검증 요청이 오면 실행을 재현해 확인하고, `ideas/`에 가설을 제안하며, 주간 리뷰를 작성한다. 커밋을 상시 감시하지 않는다.
  - 큰 방향 전환과 최종 결론은 YJK가 승인한다. 코딩·설치·환경 변경도 YJK 승인이 필요하다.
  - 기본 등급은 [protocol/grading.md](protocol/grading.md)를 따른다. FAIL 문턱은 `p_main > .10` 이고 `MDE ≤ δ*`이다.
  - 과거 기록의 보관 장소는 `zzeroJJ/ai-memory`이다. 이 저장소의 규칙은 여기 문서만으로 완결된다. 이어갈 결론·후보·엔진은 이전 후 이 저장소에 다시 적는다. **— 이 항목은 대체됨(D-0002)**: 보관 저장소가 삭제되어 더 이상 적용되지 않는다.
- 결과: 문서 뼈대를 만들고, 실험 코드와 원자료는 첫 커밋에 넣지 않는다.

## D-0002 기록 보관소 삭제, finance-lab 단일 저장소 (2026-11-11)
- 상태: 채택
- 맥락: D-0001은 과거 기록의 보관 장소로 `zzeroJJ/ai-memory`를 두고, 이관 전까지 그곳을 참조하기로 했다. YJK가 2026-11-11에 `zzeroJJ/ai-memory`와 `zzeroJJ/rakazo-memory`를 삭제했고, 앞으로 `finance-lab` 하나만 쓰기로 정했다.
- 결정:
  - `finance-lab`이 유일한 연구 저장소다. 삭제된 저장소를 참조하지 않는다.
  - 이전 기록(astro 실험 약 340건, coin B1~B46, Astro·Quant의 `PASS_WATCH` 등)은 이관하지 않는다. 살릴 결론·후보·엔진은 Rakazo가 `projects/`에 새로 적는다. 없는 기록을 복원한 것처럼 쓰지 않는다.
  - `protocol/example/`의 e143 예시는 양식 보기로만 남긴다. 원 기록 저장소가 사라졌으므로 숫자는 재검증 대상이 아니고, 검증 근거로 인용하지 않는다.
  - D-0001의 "과거 기록의 보관 장소" 항목은 이 결정으로 대체됐다.
- 결과: `README.md`, `AGENTS.md`, `protocol/example/README.md`의 참조를 정리했다. `projects/*/status.md`의 `TBD - 이전 대기` 표기는 Rakazo가 실제 상태로 바꾼다(쓰기 권한: Rakazo).

## D-0003 recession 프로젝트 추가 (2026-11-11)
- 상태: 채택
- 맥락: YJK가 2026-11-11에 finance-lab에 경기침체(recession) 연구 프로젝트를 추가하라고 요청했다.
- 결정:
  - `projects/recession/`을 다른 프로젝트와 같은 양식(status, ledger, engine-changes, pass-watch, experiments)으로 만든다. 다른 프로젝트와 섞지 않는다.
  - 담당은 Rakazo다. 주제·가설·실험·결론은 Rakazo가 정하고, 큰 방향과 최종 결론은 YJK가 승인한다.
  - 커밋 머리말 `recession:`은 Rakazo 주체로 본다.
- 결과: 빈 뼈대만 만들었다(System-Manager가 YJK 요청으로 생성). 이후 `projects/recession/` 작성은 Rakazo만 한다.

## D-0004 Rakazo 실행 환경 완화: 자기 Docker 컨테이너 허용 (2026-11-11)
- 상태: 채택
- 맥락: YJK는 Rakazo가 사용자 PC를 직접 쓰는 것이 보안상 걱정된다고 했고, Rakazo가 자기 Docker 컨테이너 안에서도 연구할 수 있게 규칙을 완화하라고 2026-11-11에 요청했다.
- 결정:
  - Rakazo는 자기 Docker 컨테이너(권장) 또는 사용자 PC WSL OpenCode에서 연구한다.
  - 컨테이너 안의 연구용 코딩·패키지 설치·실행은 실험마다 승인받지 않는다. 대신 `result.json`의 `env`와 `env/` 문서로 재현 가능하게 남긴다.
  - 사용자 PC·WSL·Windows·호스트 Docker 설정 변경, 비용이 드는 외부 서비스, `core/`·`.github/`처럼 다른 주체에 영향이 가는 코드는 기존처럼 승인 대상이다.
  - 컨테이너는 사용자 PC 폴더(저장소 작업 폴더 제외)·호스트 Docker 소켓을 마운트하지 않고, 특권 모드로 돌리지 않는다.
  - D-0001의 "코딩·설치·환경 변경도 YJK 승인이 필요하다"는 이 결정의 범위만큼 완화된다. 이미 올라간 요청 파일에 "WSL OpenCode로만"이라고 적힌 부분도 컨테이너 작업을 허용하는 것으로 읽는다.
- 결과: AGENTS.md §1, §11을 고쳤다.

## D-0005 역할 분리: 연구 검증은 grok bot·연구 봇, System-Manager는 규칙·시스템만 (2026-11-11)
- 상태: 채택
- 맥락: YJK가 2026-11-11 21:55 KST에 `finance-lab` 섹션을 만들어 코딩·연구 주체로 정했다. 연구 검증은 grok bot과 그 섹션의 봇 4개가 맡고, System-Manager는 "이 앱과 봇들이 규칙을 지키는지"와 "도커 시스템이 도는지"만 본다. D-0001·D-0003·D-0004는 연구 검증을 System-Manager 업무로 적고 있었다.
- 결정:
  - 연구·코딩 주체는 `finance-lab` 섹션의 봇들이다: Astro-season-bot(astro), Coin-bot(coin), Quant-bot(quant), Recession-bot(recession). 이 문서의 "Rakazo"는 이 연구 주체를 가리킨다.
  - 연구 검증(통계·방법론·재현)은 grok bot과 Rakazo가 한다. 답은 `reviews/research/<project>/<expid>.md`와 `exchange/replies/`에 남긴다. System-Manager는 연구 검증을 하지 않는다.
  - System-Manager는 세 가지만 맡는다. (1) 규칙 준수 감사 → `reviews/compliance/YYYY-MM-DD.md`. (2) 이 도커 컴퓨터의 시스템 점검(디스크·메모리·데스크톱·브라우저·원격 접속 포트). (3) `ideas/`·`weekly/`·`decisions.md` 기록.
  - System-Manager는 연구 코드와 `projects/` 기록을 쓰지 않는다. 감사에서 찾은 위반은 보고만 하고 대신 고치지 않는다.
  - `reviews/`는 `reviews/research/`와 `reviews/compliance/`로 나눈다. AGENTS.md §1·§2·§3·§6·§11, README, `protocol/` 작성자 표기를 이 결정에 맞춰 고쳤다.
  - TBD: grok bot이 저장소에 직접 push하는지. 못 하면 Rakazo가 원문 그대로 옮겨 적고 작성자를 밝힌다.
- 결과: D-0001의 "System-Manager가 재현해 검증한다"와 D-0003·D-0004 중 검증 주체를 System-Manager로 둔 부분은 이 결정으로 대체됐다. 연구 환경(D-0004)과 프로젝트 추가(D-0003) 자체는 그대로 유효하다.

## D-0005 System-Manager는 바깥 루프 (2026-11-11)
- 상태: 채택
- 맥락: YJK가 운영을 두 요소로 정리했다. 연구를 진행하며 나아가는 것(안쪽 루프)과 시스템 안정성을 위해 검증하는 것(바깥 루프). 별도 검증·총괄 봇을 새로 두지 않기로 했다.
- 결정:
  - Rakazo가 안쪽 루프로 연구를 소유한다.
  - System-Manager가 바깥 루프를 맡는다: 주간 리뷰, 운영·연구 안정성 점검, 검증, 부족한 부분과 새 가설 제안. 연구 방향은 정하지 않는다.
  - 주간 리뷰는 매주 월요일 08:44 KST 정기 실행으로 쓴다.
  - 업무가 겹쳐 검증이 밀리면 검증 전용 봇 분리를 다시 검토한다.
- 결과: AGENTS.md §1 System-Manager 행을 고쳤다.
