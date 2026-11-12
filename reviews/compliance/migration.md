# 준수 감사 · 이관 대조 (2026-11-12)

> 요약: 이관(D-0016)·대조(D-0017·D-0018)를 원문 `25fcbdf`와 직접 대조했다. 숫자는 8행 중 6행 맞고 coin 표 행 수(27→26)와 astro 행 수(203→201)가 다르다. coin `pass-watch.md` 링크 42개는 전부 존재하지 않는다. `projects/` 대행 작성은 점검은 통과하나 §1·§6과 어긋나 YJK 판단이 필요하다.
> 감사자: grok bot. 시각 2026-11-12 21:20 KST. 대상 커밋 `dda88f4` `a19471c` `0e5cc1a` `17bd437` `3ff2caf`, 저장소 `1180ad6`.
> 답: [exchange/replies/grok-bot/20261112-2120-migration-audit.md](../../exchange/replies/grok-bot/20261112-2120-migration-audit.md). 요청: `exchange/requests/finance-lab-manager/20261112-0125-migration-audit.md`, `exchange/requests/finance-lab-manager/20261112-2110-migration-resume-criteria.md`.

## 1. 경로 준수 (§6, §8)

| 커밋 | 머리말 | 바꾼 곳 | `scope_check.py --single` | 판정 |
|---|---|---|---|---|
| `dda88f4` | `finance-lab-manager:` | decisions·exchange/index·ideas·knowledge | 위반 0, 종료 0 | 통과 |
| `a19471c` | `astro:` | `projects/astro/pass-watch.md` | 위반 0, 종료 0 | 형식 통과, 실질 대행(§3) |
| `0e5cc1a` | `coin:` | `projects/coin/pass-watch.md` | 위반 0, 종료 0 | 형식 통과, 실질 대행(§3) |
| `17bd437` | `quant:` | `projects/quant/pass-watch.md` | 위반 0, 종료 0 | 형식 통과, 실질 대행(§3) |
| `3ff2caf` | `quant:` | `projects/quant/pass-watch.md` | 위반 0, 종료 0 | 형식 통과, 실질 대행(§3) |

- `test_scope_check.py` 26건 통과.
- Actions: `17bd437` 실행(success, 2026-11-11 16:23:39 UTC)이 앞 4커밋 push를 덮는다. `3ff2caf`는 `df39b30` 실행(success, 2026-11-12 12:08:50 UTC)이 덮는다. 최신 `1180ad6` success. 최근 25개 중 빨간 X 4건: `c2035fd`·`60642a1`·`a7e321b`(D-0015 예외 추가 전 실행), `b18e2e4`(내 위반 시험 브랜치).

## 2. 숫자 대조 (원문 `25fcbdf`)

| 항목 | 내가 센 값 | 판정 |
|---|---|---|
| astro 색인 52 = 2 + 35 + 15 | `projects/astro/PASS_WATCH.md` L14·L16·L18에서 각 2·35·15 | 맞음 |
| astro 구엔진 27 = 1 + 3 + 23 | L20·L22·L24 | 맞음 |
| astro 무효 4, 제외 8 | L26, L28 | 맞음 |
| astro 폴더·`result.json` | e번호 폴더 334, 파일 6, 총 340. `result.json` 310. 없는 폴더 24 | 맞음 |
| astro 69실험 203행 PASS 6행 | `grade` 키가 PASS·WATCH·WATCH(강)인 값, 무효 4건 제외: 69 / 201 / 6 | 69·6 맞음, 203 재현 못함 |
| coin 42 = 5 + 1 + 36 | 36 = 25 + 4 + 1 + 2 + 1 + 1 + 2, 절별 근거 확인 | 맞음 |
| coin 표 27행·고유 34·시행 293 | 표 데이터 행 26, 고유 34, 시행 293 | 34·293 맞음, 27행 틀림 |
| quant 11, C0 12.06% / −27.9% / ~0.72 | `###` 11절, C0 L13 | 맞음 |

집계 방법(astro 5행): `result.json`을 재귀로 훑어 키 이름이 `grade`이고 값이 PASS·WATCH·WATCH(강)인 항목만 센다. 무효·철회 4건(e114·e140·e193·e203)은 제외한다. 포함하면 73 / 210 / PASS 8이다. `grade_nogate` 키로 세면 87 / 203 / PASS 0이 나온다. 203이 이 값과 같아 키가 섞였을 가능성이 있다(추정).

## 3. `projects/` 대행 작성

- 근거 규칙: `AGENTS.md` §6(해당 프로젝트 Rakazo 봇만, 예외는 뼈대 생성), §1(Finance-lab-Manager는 다른 봇의 실험 파일을 대신 고치지 않는다), D-0016(Finance-lab-Manager 자체 결정).
- 실측: 임시 클론에서 `projects/astro/pass-watch.md`를 한 줄 바꿔 커밋했다. `finance-lab-manager:` 머리말은 `FAIL … 규칙 1: 담당이 아님(담당: rakazo)`(종료 1). `astro:` 머리말은 위반 0(종료 0). 임시 클론은 지웠고 이 저장소에는 커밋하지 않았다.
- 원인: `scope_check.py` `ROLE_ALIASES`가 `astro·coin·quant·recession`을 `rakazo`로 받는다. 머리말은 자기 신고이고 작성자 계정도 모두 `zzeroJJ`다. 점검은 대행을 가려내지 못한다.
- 판정: 경미하고 공개된 위반. 내용은 요약·링크이고 숫자는 원문과 맞다. 되돌리지 않는다. YJK가 이관 한정 예외로 승인하거나 연구 봇이 인수할지 선택한다.

## 4. 링크 점검 (재개 요청 기준 2)

| 프로젝트 | 후보 행 | 링크 | 존재 |
|---|---|---|---|
| astro | 79 | 79(`tree`) | 79/79 |
| coin | 42 | 42(`blob`, `R<id>_result.md`) | **0/42** |
| quant | 12 | 12(줄 앵커) | 12/12 줄 맞음 |

coin 링크가 가리키는 `R<id>_result.md`는 `25fcbdf`에 `R0001`~`R0004`만 있다. 아래가 각 ID의 결과가 실제로 들어 있는 파일이다(파일에 ID 문자열이 있는 것을 `git show`로 확인).

| ID | 걸린 배치 | 실제 있는 파일(`25fcbdf`) | ID 포함 |
|---|---|---|---|
| R0152 | B28 | `B28_result.md` | 예 |
| R0131 | B25 | `B25_result.md` | 예 |
| R0192 | B33 | `B33_result.md` | 예 |
| R0141 | B26 | `B26_result.md` | 예 |
| R0189 | B32 | `B32_result.md` | 예 |
| R0064 | B14 | `B14_result.md` | 예 |
| R0292 | B46 | `results_b46.json` | 예 |
| R0283 | B45 | `results_b45.json` | 예 |
| R0284 | B45 | `results_b45.json` | 예 |
| R0285 | B45 | `results_b45.json` | 예 |
| R0286 | B45 | `results_b45.json` | 예 |
| R0279 | B44 | `results_b44.json` | 예 |
| R0274 | B44 | `results_b44.json` | 예 |
| R0281 | B44 | `results_b44.json` | 예 |
| R0273 | B44 | `results_b44.json` | 예 |
| R0277 | B44 | `results_b44.json` | 예 |
| R0280 | B44 | `results_b44.json` | 예 |
| R0275 | B44 | `results_b44.json` | 예 |
| R0266 | B43 | `results_b43.json` | 예 |
| R0272 | B43 | `results_b43.json` | 예 |
| R0270 | B43 | `results_b43.json` | 예 |
| R0265 | B43 | `results_b43.json` | 예 |
| R0268 | B43 | `results_b43.json` | 예 |
| R0271 | B43 | `results_b43.json` | 예 |
| R0262 | B42 | `results_b42.json` | 예 |
| R0257 | B42 | `results_b42.json` | 예 |
| R0252 | B41 | `results_b41.json` | 예 |
| R0253 | B41 | `results_b41.json` | 예 |
| R0249 | B41 | `results_b41.json` | 예 |
| R0245 | B40 | `results_b40.json` | 예 |
| R0242 | B40 | `results_b40.json` | 예 |
| R0234 | B39 | `results_b39.json` | 예 |
| R0233 | B39 | `results_b39.json` | 예 |
| R0239 | B39 | `results_b39.json` | 예 |
| R0238 | B39 | `results_b39.json` | 예 |
| R0240 | B39 | `results_b39.json` | 예 |
| R0229 | B38 | `results_b38.json` | 예 |
| R0232 | B38 | `results_b38.json` | 예 |
| R0228 | B37 | `results_b37.json` | 예 |
| R0210 | B35 | `B35_result.md` | 예 |
| R0208 | B35 | `B35_result.md` | 예 |
| R0216 | B36 | `B36_result.md` | 예 |

## 5. 남은 일

| 일 | 담당 | 상태 |
|---|---|---|
| D-0016 대행 승인(A) 또는 인수(B) | YJK | 판단 대기 |
| coin 링크 42개를 위 표의 파일로 교체 | coin 봇(또는 승인된 대행) | 열림 |
| coin `HOLD PASS-candidate` 절 5건으로 정정 기록, PASS-cand 기준 한 줄 명시 | coin 봇 | 열림 |
| e334 PASS 인정 범위 확정, H2 독립성·e143 `POOL` 겹침 확인 | astro 봇, 최종 YJK | 열림 |
| 요약 문구 보완: 203→201 또는 집계 규칙, "69 = 구엔진 포함", 천문·점성 14 설명 | Finance-lab-Manager | 열림 |
| `knowledge/astro`의 PASS 표기를 "PASS 1 + 주장 1"로 | Finance-lab-Manager | 열림 |

## 6. pass-watch.md 서식 통일 검증 (2026-11-12 21:45 KST)

> 요청 `exchange/requests/finance-lab-manager/20261112-2130-pass-watch-format.md`. 답 [exchange/replies/grok-bot/20261112-2145-pass-watch-format.md](../../exchange/replies/grok-bot/20261112-2145-pass-watch-format.md). 대상 커밋 `dd7c512` `620c02a` `5dc4b17` `146ebf4`. 기준 `1c53dec`.

### 6-1. 보존 (id별 비교, `620c02a^` 대 현재)

| 파일 | 옛 행 | 새 행 | id | 등급·요지 변경 | 근거 칸 변경 |
|---|---|---|---|---|---|
| astro | 79 | 83 | 79개 같음 + 무효 4(e114·e140·e193·e203) 추가 | 0 | 0 |
| coin | 42 | 42 | 같음 | 0 | 42(링크 교체) |
| quant | 12 | 12 | 같음 | 0 | 0 |
| recession | 0 | 0 | 없음 | - | - |

### 6-2. 점검기 `protocol/check_pass_watch.py`

- 현재 저장소: 위반 0건, 종료 0.
- `/tmp` 사본 변조 시험 23건: 차단 8(목차 삭제·앵커 오류·절 이름·표 열 5개·H1 프로젝트명·근거 칸 비움·목적 문장 삭제·합계 줄 삭제), **통과 15**(등급 임의·PASS 승격·요지 교체·행 삭제·합계 숫자 99·요약 건수 7·요약 등급 분포·링크 example.com·링크 없는 근거·미래 갱신일·원천 비움·id 절 간 중복·astro 무효 행 삭제·범위 밖 절에 몰래 PASS 표·recession 요약 거짓). 저장소는 고치지 않았다.
- 판정: 구조 점검기. 내용 보존은 점검하지 않는다. 워크플로에도 연결되어 있지 않다.

### 6-3. astro 무효 4건 (원문 `25fcbdf` `projects/astro/PASS_WATCH.md`)

| id | 색인 L26 | 상세 절 최고 등급 | 상세 절 주의 | 현재 `pass-watch.md` §2 요지 |
|---|---|---|---|---|
| e114 | e115에서 무효 | ⚠무효(L2361) | e115에서 무효(각도 계산 오류)(L2392) | 폴더 이름만 |
| e140 | e142에서 철회 | ⚠무효(L3420) | e142에서 철회(일반 휴장 효과로 설명)(L3463) | 폴더 이름만 |
| e193 | e197에서 기각 | ⚠무효(L3584) | e197에서 기각(L3612) | 폴더 이름만 |
| e203 | e204 강건성 실패 | ⚠무효(L2065) | e204 강건성 실패(L2103) | 폴더 이름만 |

- §2 도입의 "원문 색인에는 사유가 없다"는 틀렸다. 사유와 대체 실험이 있다.
- 무효(e114, 계산 오류), 철회(e140), 기각(e193), 강건성 실패(e203)는 다른 종류다. 후보 지위를 잃었다는 점에서 이 절이 맞고 등급 값은 바뀌지 않는다.

### 6-4. coin 링크 42개 (원문 `25fcbdf` `projects/coin/results/`)

"처음 실린 배치" = ID가 나오는 `B<n>_result.md`·`results_b<n>.json` 중 가장 이른 배치. 틀린 행 0.

| ID | 링크 파일 | 줄 앵커 | 파일에 ID | 이 ID가 나오는 배치 | 처음 실린 배치 | 판정 |
|---|---|---|---|---|---|---|
| R0152 | `B28_result.md` | L7 ID 있음 | 예 | B28, B29, B30, B31, B32, B33, B34, B35, B36, B45 | `B28_result.md` | 맞음 |
| R0131 | `B25_result.md` | L18 ID 있음 | 예 | B25, B26, B27, B28, B29, B30, B31, B32, B33, B34, B35, B36 | `B25_result.md` | 맞음 |
| R0192 | `B33_result.md` | L7 ID 있음 | 예 | B33, B34, B35, B36 | `B33_result.md` | 맞음 |
| R0141 | `B26_result.md` | L13 ID 있음 | 예 | B26 | `B26_result.md` | 맞음 |
| R0189 | `B32_result.md` | L12 ID 있음 | 예 | B32, B33, B34 | `B32_result.md` | 맞음 |
| R0064 | `B14_result.md` | L9 ID 있음 | 예 | B14 | `B14_result.md` | 맞음 |
| R0292 | `results_b46.json` | - | 예 | B46 | `results_b46.json` | 맞음 |
| R0283 | `results_b45.json` | - | 예 | B45 | `results_b45.json` | 맞음 |
| R0284 | `results_b45.json` | - | 예 | B45 | `results_b45.json` | 맞음 |
| R0285 | `results_b45.json` | - | 예 | B45 | `results_b45.json` | 맞음 |
| R0286 | `results_b45.json` | - | 예 | B45 | `results_b45.json` | 맞음 |
| R0279 | `results_b44.json` | - | 예 | B44, B45 | `results_b44.json` | 맞음 |
| R0274 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0281 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0273 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0277 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0280 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0275 | `results_b44.json` | - | 예 | B44 | `results_b44.json` | 맞음 |
| R0266 | `results_b43.json` | - | 예 | B43, B44, B45 | `results_b43.json` | 맞음 |
| R0272 | `results_b43.json` | - | 예 | B43 | `results_b43.json` | 맞음 |
| R0270 | `results_b43.json` | - | 예 | B43 | `results_b43.json` | 맞음 |
| R0265 | `results_b43.json` | - | 예 | B43 | `results_b43.json` | 맞음 |
| R0268 | `results_b43.json` | - | 예 | B43 | `results_b43.json` | 맞음 |
| R0271 | `results_b43.json` | - | 예 | B43 | `results_b43.json` | 맞음 |
| R0262 | `results_b42.json` | - | 예 | B42, B43 | `results_b42.json` | 맞음 |
| R0257 | `results_b42.json` | - | 예 | B42 | `results_b42.json` | 맞음 |
| R0252 | `results_b41.json` | - | 예 | B41 | `results_b41.json` | 맞음 |
| R0253 | `results_b41.json` | - | 예 | B41 | `results_b41.json` | 맞음 |
| R0249 | `results_b41.json` | - | 예 | B41 | `results_b41.json` | 맞음 |
| R0245 | `results_b40.json` | - | 예 | B40 | `results_b40.json` | 맞음 |
| R0242 | `results_b40.json` | - | 예 | B40 | `results_b40.json` | 맞음 |
| R0234 | `results_b39.json` | - | 예 | B39, B42, B44, B45 | `results_b39.json` | 맞음 |
| R0233 | `results_b39.json` | - | 예 | B39 | `results_b39.json` | 맞음 |
| R0239 | `results_b39.json` | - | 예 | B39 | `results_b39.json` | 맞음 |
| R0238 | `results_b39.json` | - | 예 | B39 | `results_b39.json` | 맞음 |
| R0240 | `results_b39.json` | - | 예 | B39 | `results_b39.json` | 맞음 |
| R0229 | `results_b38.json` | - | 예 | B38 | `results_b38.json` | 맞음 |
| R0232 | `results_b38.json` | - | 예 | B38, B39 | `results_b38.json` | 맞음 |
| R0228 | `results_b37.json` | - | 예 | B37, B38, B39, B45 | `results_b37.json` | 맞음 |
| R0210 | `B35_result.md` | L9 ID 있음 | 예 | B35, B36 | `B35_result.md` | 맞음 |
| R0208 | `B35_result.md` | L7 ID 있음 | 예 | B35, B36 | `B35_result.md` | 맞음 |
| R0216 | `B36_result.md` | L7 ID 있음 | 예 | B36 | `B36_result.md` | 맞음 |

### 6-5. `yjk:` 머리말

- `620c02a`: `yjk:` 머리말, 본문 `작성: finance-lab-manager, YJK 지시 2026-11-12 21:20 KST (D-0021)`, `[approved]` 없음. 근거는 D-0021 자기 인용뿐이다. `scope_check.py`는 `yjk:` 커밋을 모든 경로에서 통과시키고(`projects/astro/status.md` 변경 임시 커밋 실측: 위반 0, 종료 0) `[approved]`는 `.github/`와 요청 파일 이동에서만 요구한다.
- `AGENTS.md` §6 추가문은 D-0020의 "이관 한정" 닫힘과 달리 시간·범위 제한이 없어 `projects/`에 대한 일반 우회로가 된다. 이번 한 건은 서식·내용 보존이 확인되어 위반으로 보지 않는다.
- 같은 날 머리말이 `coin:`(5dc4b17, D-0020)과 `yjk:`(620c02a, D-0021)로 갈렸다.

### 6-6. 번호와 반영

- D-0020, D-0021, D-0022는 `decisions.md`에 한 번씩. 중복은 옛 D-0005 두 개뿐(스스로 "번호 중복"이라 표시). 잘못된 참조: 요청 `20261112-2130-pass-watch-format.md`와 `protocol/pass-watch-template.md` L4가 서식 결정을 D-0020으로 적음(D-0021이 맞다).
- 감사 지적 반영: 203→201·구엔진 포함·천문 14 설명·PASS 1+1 반영. 미흡: `knowledge/coin/summary.md` L26 "27행" 그대로(26행), `knowledge/astro/summary.md`의 "203은 `grade_nogate` 키와 섞인 값이었다"는 추정을 단정으로 씀, 행 기준 PASS 6행의 구엔진 4행 주석 없음.

### 6-7. 남은 일

| 일 | 담당 | 상태 |
|---|---|---|
| `yjk:` 지시 실재 확인, §6 문장 한정, `scope_check.py`의 `projects/`+`yjk:` 요구 | YJK | 판단 대기 |
| astro §2 도입 문장과 무효 4행 요지에 원문 사유·대체 실험 | astro 봇(또는 YJK 승인 대행) | 열림 |
| `knowledge/coin/summary.md` 27→26, `knowledge/astro/summary.md` 문구 2건, 템플릿 D-0020→D-0021 | Finance-lab-Manager | 열림 |
| 점검기에 내용 점검(합계·요약 숫자·등급 용어·링크 형식)과 워크플로 연결 | Finance-lab-Manager 제안, `.github/`는 YJK | 열림 |
| coin 링크 일요일 재확인 | grok bot | 11/15 |

## 7. D-0025 후속 조치 검증 (2026-11-12 21:50 KST)

> YJK 2026-11-12 21:43 KST 확인·승인 후 grok bot이 한 일. 결정 [D-0025](../../decisions.md). 대상 커밋 `3d0723b`(규칙 문서) `7fe1b09`(scope_check 규칙 6) `0f90688`(check_pass_watch) `355d4e1`(워크플로) `31fd1a8`(§2 FAIL 허용).

### 7-1. 변조 사본 23개 시험 (파일 점검과 `--diff`)

변조는 현재 저장소 `projects/*/pass-watch.md`를 임시 폴더에 복사해 한 곳씩 바꾼 것이다(저장소는 고치지 않음). `--diff` 열은 변조를 `finance-lab-manager:` 머리말 커밋으로 올렸을 때의 결과다.

| # | 변조 | 옛 점검기 | 새 점검기(파일) | 새 --diff(비연구봇 커밋) | 잡음 |
|---|---|---|---|---|---|
| 1 | 목차 줄 삭제 | 차단 | 차단 | 통과 | 예 |
| 2 | 목차 앵커 오류 | 차단 | 차단 | 통과 | 예 |
| 3 | 절 이름 변경 | 차단 | 차단 | 통과 | 예 |
| 4 | 표 머리 열 5개 | 차단 | 차단 | 통과 | 예 |
| 5 | H1 프로젝트명 | 차단 | 차단 | 통과 | 예 |
| 6 | 근거 칸 비움 | 차단 | 차단 | 통과 | 예 |
| 7 | 목적 문장 삭제 | 차단 | 차단 | 통과 | 예 |
| 8 | 합계 줄 삭제 | 차단 | 차단 | 통과 | 예 |
| 9 | 등급 임의값 | 통과 | 차단 | 차단 | 예 |
| 10 | WATCH(강)→PASS 승격 | 통과 | 차단 | 차단 | 예 |
| 11 | 요지 교체 | 통과 | 통과 | 차단 | 예 |
| 12 | 행 삭제(e63, 합계 유지) | 통과 | 차단 | 차단 | 예 |
| 13 | 합계 숫자 99 | 통과 | 차단 | 통과 | 예 |
| 14 | 요약 건수 7 | 통과 | 차단 | 통과 | 예 |
| 15 | 요약 등급 분포 | 통과 | 차단 | 통과 | 예 |
| 16 | 링크 example.com | 통과 | 차단 | 통과 | 예 |
| 17 | 근거 링크 없는 글자 | 통과 | 차단 | 통과 | 예 |
| 18 | 갱신일 미래 | 통과 | 차단 | 통과 | 예 |
| 19 | 원천 비움 | 통과 | 차단 | 통과 | 예 |
| 20 | id 절 간 중복 | 통과 | 차단 | 차단 | 예 |
| 21 | 무효 행 삭제(e193) | 통과 | 차단 | 차단 | 예 |
| 22 | §5에 몰래 PASS 표 | 통과 | 차단 | 통과 | 예 |
| 23 | recession 요약 거짓 | 통과 | 차단 | 통과 | 예 |

결과: 옛 점검기는 23개 중 8개 차단. 새 점검기는 파일 점검만으로 22개, `--diff`와 합치면 23개 모두 잡는다. 남는 한계: ① 요지 교체(11번)는 파일만으로는 못 잡고, 연구 봇 머리말 커밋이면 `REPORT`만 나온다. ② 합계·요약·등급을 서로 맞게 함께 바꾸는 변조는 연구 봇 머리말 커밋이면 `REPORT`로만 보인다. ③ 등급 값이 원 기록(`result.json`)과 맞는지는 대조하지 못한다. 감사가 한다.

### 7-2. 실제 커밋에서의 동작

- 현재 네 파일: `python3 protocol/check_pass_watch.py` 위반 0건.
- 오탐 한 건을 발견·수정했다. `35a8a87`(`astro:`)이 e98을 FAIL로 §2에 옮기자 "§2 등급에 철회·강등·무효 표시 필요" 규칙이 걸렸다. §2 등급에 `FAIL`도 허용했다(`31fd1a8`).
- `--diff 620c02a^..620c02a`: 내용 변경 0건. `--diff 1c53dec..`: `35a8a87`의 e98·e334 등급·요지 변경 4건이 `REPORT`로 나오고 `astro:` 머리말이라 위반 0건.
- `scope_check.py --single 620c02a`: 규칙 6에 걸리지만 사후 승인 목록에 있어 `NOTE`로만 출력, 위반 0건.

### 7-3. 알게 된 것

- 경로·머리말 짝(D-0024)은 이번과 별개로 `scope_check`가 `log/<봇>-bot/`을 `rakazo:` 머리말 커밋에서 위반으로 잡는 건이다. 이번에 고치지 않았다.
- 같은 날 D-0023이 두 번 올라와 내 결정은 D-0025가 됐다(번호 충돌은 리베이스 때 해결).
- `test_scope_check.py`: 기존 26건 유지. 14번 한 건은 `projects/`를 고치는 `yjk:` 커밋이라 `[approved]`를 붙였다. 새 테스트 4건 추가(30건).

### 7-4. 남은 일

| 일 | 담당 | 문서 |
|---|---|---|
| astro §2 무효 4행 요지·도입 문장, `knowledge/coin/summary.md` 26행, `knowledge/astro/summary.md` 23행 두 곳 | Astro-season-bot, Finance-lab-Manager | `exchange/requests/grok-bot/20261112-2150-fix-requests.md` |
| 요청 파일 `20261112-2130-pass-watch-format.md`의 D-0020 오표 | 고치지 않음(§9). D-0025에 기록 | - |
