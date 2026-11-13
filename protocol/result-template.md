# 결과 양식 (`results.md`와 `result.json`)

> 요약: 사전등록한 그대로 실행한 결과를 적습니다. 등급은 `prereg.md`와 [grading.md](grading.md)를 따릅니다.
> `result.json`에는 `code_commit`, `seeds`, `data_hashes`, `env`가 필수입니다.
> 파일: `projects/<project>/experiments/<id>/results.md`, 같은 폴더의 `result.json`.

## results.md

```
# <id> 결과 — <한 줄 제목>

> 요약: 종합 등급과 핵심 숫자 한 줄.
> 사전등록 그대로인가 / 사후 변경이 있으면 무엇:
> 검증 요청 여부: 예(요청 경로) | 아니오
```

### 1. 실행 기록

- 사전등록 커밋:
- `code_commit` (해시와 URL):
- `data_hashes` (`data/manifest.yaml`의 id와 해시, 원자료는 커밋하지 않음):
- `seeds` (사전등록과 양방향 일치 여부):
- `env` (OS, 언어·패키지, 엔진, 사용한 모델):
- 자기검정 결과(링크):

### 2. 주 결과

사전등록한 검정만 표로 적는다. 숫자는 `result.json`과 같아야 한다.

| 구분 | 행 | n | 효과 | 단위 | p_boot | p_null | p_main | p_M | Holm | MDE | δ* | 등급 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 주 |  |  |  |  |  |  |  |  |  |  |  |  |

프로젝트 예외 지표(예: 코인 Calmar·MDD·CAGR)는 열을 바꾸되, 사전등록한 관문 숫자를 모두 넣는다.

바이앤홀드 기준선은 같은 구간·같은 비용 규칙으로 따로 적는다(D-0054). 퀀트는 아래 두 줄이 없으면 미완성이다. 다른 프로젝트는 자기 자산의 바이앤홀드를 같은 모양으로 적는다.

| 기준선 | 자료 id | CAGR | MDD | Sharpe | 비고 |
|---|---|---|---|---|---|
| B0 SPX TR 100% | `sp500_tr_yahoo_1d` |  |  |  |  |
| B1 SPX TR 60% + 10년물 40%, 월간 | `sp500_tr_yahoo_1d` + `ief_yahoo_1d` |  |  |  | 2002-07-30 이후만 |

### 3. 강건성

사전등록 §5에 적은 항목만 등급에 반영한다. 그 밖은 "사후 서술"로 표시하고 등급을 바꾸지 않는다.

- 표본 밖·하위 기간:
- 비용·제약 후:
- 파라미터 민감도:
- 그 밖:

### 4. 해석

- 무엇을 지지하고, 무엇을 지지하지 않는가:
- 사전등록 가설과 다른 점:
- 한계(표본 겹침, 검정력, 정의 제약, WATCH 상한 사유):

### 5. 버린 변형

시도했으나 채택하지 않은 변형, 이유, 핵심 숫자를 모두 적는다. 없으면 `없음`.

### 6. 종합

- 종합 등급:
- `ledger.md`에 넣을 한 줄:
- `pass-watch.md` 갱신 여부:
- 검증 요청이 필요한가(PASS·WATCH 후보, 또는 엔진·방법 변경):

## result.json 스키마

기계가 읽는 숫자의 원본이다. `results.md`의 표와 모순되면 JSON을 우선한다. `code_commit`, `seeds`, `data_hashes`, `env`가 없으면 미완성이다. 프로젝트 고유 키는 추가해도 된다.

```json
{
  "exp": "e001_example",
  "project": "astro",
  "prereg_commit": "<sha>",
  "code_commit": "<sha>",
  "code_commit_url": "https://github.com/zzeroJJ/finance-lab/commit/<sha>",
  "seeds": {"boot": 1001, "null": 1002, "selftest": 1003},
  "data_hashes": {
    "example_series": "sha256:<hex>"
  },
  "env": {
    "os": "Ubuntu WSL",
    "python": "3.x.x",
    "engine": "core 커밋 또는 모듈 이름",
    "model_used": null
  },
  "B": 10000,
  "unit": "bp",
  "overall_grade": "FAIL",
  "rows": [
    {
      "name": "H1",
      "kind": "주",
      "n": 0,
      "effect": 0.0,
      "unit": "bp",
      "p_boot": 0.0,
      "p_null": 0.0,
      "p_main": 0.0,
      "p_M": 0.0,
      "holm": 0.0,
      "mde": 0.0,
      "dstar": 0.0,
      "grade": "FAIL",
      "grade_nogate": "FAIL"
    }
  ],
  "robustness": {
    "oos": null,
    "costs": null,
    "subperiods": null,
    "sensitivity": null
  },
  "discarded_variants": [],
  "notes": ""
}
```

필드 안내:

- `code_commit`: 실행에 쓴 이 저장소 커밋 해시. URL은 `code_commit_url`에 병기한다.
- `seeds`: 사전등록과 양방향 일치.
- `data_hashes`: [`data/manifest.yaml`](../data/manifest.yaml)의 `id`를 키로, 같은 `sha256` 값을 넣는다.
- `env`: 재현에 필요한 환경. 비밀 값은 넣지 않는다.
- `p_main`: 기본은 `max(p_boot, p_null)`. 다른 정의면 `prereg.md`와 여기에 명시한다.
- `mde` / `dstar`: MDE와 `δ*`. 게이트를 끈 등급은 `grade_nogate`에 병기한다.
- `discarded_variants`: `{ "name", "why", "effect", "p_main", "grade" }` 목록.

원자료, 큰 로그, 차트 원본은 커밋하지 않는다.
