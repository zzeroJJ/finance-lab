#!/usr/bin/env python3
"""AGENTS.md §6(쓰기 권한)·§8(커밋 머리말)·§4(기록 규칙)을 커밋 단위로 사후 점검한다.

push를 막는 장치가 아니라 경보 장치다. 위반이 있으면 종료 코드 1로 끝나
GitHub Actions에서 빨간 X가 뜬다. 되돌리는 일은 작성자가 `git revert`로 한다.

Python 3 표준 라이브러리만 쓴다.

사용:
    python3 .github/scripts/scope_check.py --range <base>..<head>
    python3 .github/scripts/scope_check.py --single <commit>      # 부모와 비교해 한 커밋만
    python3 .github/scripts/scope_check.py --range <base>..<head> --owners .github/scope-owners
    python3 .github/scripts/scope_check.py --audit-closed   # 닫은 기록이 아직 그 위반인지 확인
"""

from __future__ import annotations

import argparse
import difflib
import re
import subprocess
import sys

DEFAULT_OWNERS = ".github/scope-owners"
APPROVED = "[approved]"
HEADER = re.compile(r"^(?P<role>[A-Za-z0-9][A-Za-z0-9._-]*):")

# 커밋 머리말 → 역할. 표에 없는 이름은 `<봇>-bot` 형태만 그 이름대로 인정한다.
# D-0033(2026-11-13): 주체 이름은 봇 폴더 이름 하나다(astro-bot, coin-bot, quant-bot,
# recession-bot). 짧은 이름 astro·coin·quant·recession은 2026-11-12까지의 과거 커밋
# 호환용으로만 남긴다. 새 커밋은 짧은 이름을 쓰지 않는다.
ROLE_ALIASES = {
    "astro": "astro-bot",
    "coin": "coin-bot",
    "quant": "quant-bot",
    "recession": "recession-bot",
    "rakazo": "rakazo",
    "system-manager": "system-manager",
    "finance-lab-manager": "finance-lab-manager",
    "yjk": "yjk",
}

EXPERIMENT = re.compile(
    r"^projects/([^/]+)/experiments/([^/]+)/(prereg\.md|results\.md|result\.json)$"
)
PROJECT_PREREG = re.compile(r"^projects/([^/]+)/prereg\.md$")
# 절 제목의 실험 ID. 2026-11-16까지는 영문 + 숫자 2자리 이상을 요구해서
# e_daily_repro_b1 같은 ID가 절로 인식되지 않았고, 그 본문이 앞 절에 붙어
# '§8 기록을 지웠다' 오경보와 '사전등록이 없다' 오경보를 냈다(D-0069, D-0071).
# 지금은 영문으로 시작하고 숫자를 하나 이상 포함하면 ID로 본다. '## 8.' 같은
# 번호 제목은 첫 글자가 숫자라 여전히 제외된다.
EXP_SECTION = re.compile(
    r"^##\s+`?(?P<id>[A-Za-z](?=[A-Za-z0-9_.-]*\d)[A-Za-z0-9_.-]*[A-Za-z0-9])`?(?:\s|$|—|--|:)"
)
RESULT_FILES = ("results.md", "result.json")
DYNAMIC_PREFIXES = ("exchange/requests/", "exchange/replies/", "log/")

# 사후 승인 목록(D-0025). 규칙 6을 어긴 과거 커밋 중 YJK가 나중에 확인한 건은
# 위반으로 세지 않고 NOTE로만 출력한다. 전체 해시와 이유를 적는다.
POST_APPROVED = {
    "620c02aedd6cae4c06e90dcd68cb00a8fc7434ba":
        "D-0021 pass-watch 서식 통일, YJK 사후 확인 2026-11-12 21:43 KST (D-0025)",
}

# 기록으로 닫은 위반(D-0073, YJK 2026-11-16 15:39 KST "너가 보기에 맞으면 기록으로 닫아").
# 이력에 남은 위반은 지우지 않고 닫는다. 닫은 항목은 위반으로 세지 않고 NOTE 한 줄을
# 남기고, 같은 커밋의 다른 경로나 같은 경로의 다른 규칙은 닫히지 않는다. 키는
# (커밋 짧은 해시 8자리, 경로, 규칙 번호)이고 와일드카드를 쓰지 않는다. 닫을 근거는
# 그 위반이 지금 트리에 어떤 모습으로 남아 있는지다. `--audit-closed`가 각 항목이
# 아직 같은 위반을 가리키는지 확인한다.
CLOSED = {
    # 규칙 5: 결과 뒤 코멘트성 수정. 최종 파일 상태가 의도한 상태와 같고 값·문턱·판정이 불변임을 확인했다.
    ("d0bbebf5", "projects/astro/prereg.md", "5"):
        "Astro-season-bot이 e471 §8을 채울 때 env 항목 이름을 지웠다. 값·문턱·판정은 불변이고 c6e633da·272ba98에서 라벨을 되살렸다(2026-12-13 자진 신고, 답 exchange/replies/astro-bot/20261213-2255-e471-scope-exempt.md)",
    ("c6e633da", "projects/astro/prereg.md", "5"):
        "직전 커밋에서 지운 env 라벨을 되살린 커밋이다. 직전 커밋 기준으로는 이름 변경으로 세어졌다. 최종 상태의 라벨은 e450~e471 모두 원래 문구다",
    ("a03e3f36", "projects/astro/prereg.md", "5"):
        "위 되돌림을 전역 치환으로 해 다른 9개 실험 §8 env 라벨까지 바꿨다. 272ba98이 c6e633da 상태로 전부 복원했다",
    ("272ba989", "projects/astro/prereg.md", "5"):
        "a03e3f36의 전역 치환을 되돌린 복원 커밋이다. 이 커밋 뒤 파일은 c6e633da와 같다",
    # 규칙 1: 요청자가 파일을 남기지 않아 매니저가 원문을 그 봇 폴더에 옮겨 적은 건.
    ("3f46de01", "exchange/requests/quant-bot/20261212-2331-vol-credit-reit-data.md", "1"):
        "Quant-bot이 message_bot으로만 보내 요청 파일을 남기지 않았다. 매니저가 원문을 그 봇 요청 폴더에 옮겨 적었다(f21b7fc4와 같은 처리). 요청 내용과 답은 그 파일 안에 있다",
    # 규칙 0: 규칙 0이 시행된 뒤에 [approved] 없이 점검기를 고친 내 커밋.
    ("e610f505", ".github/scripts/scope_check.py", "0"):
        "D-0047 점검기·양식·테스트 수정을 [approved] 없이 올렸다. 내용은 지금 트리에 그대로 쓰이고 이력에 승인 표시를 넣을 수 없다",
    ("e610f505", ".github/scripts/test_scope_check.py", "0"):
        "같은 커밋의 테스트 파일",
    ("1a75a910", ".github/scripts/scope_check.py", "0"):
        "D-0057 규칙 2를 append-only로 넓힌 커밋을 [approved] 없이 올렸다",
    ("1a75a910", ".github/scripts/test_scope_check.py", "0"):
        "같은 커밋의 테스트 파일",
    # 규칙 1: 매니페스트 담당이 매니저 하나로 정해지기 전에 봇이 직접 등록한 건.
    ("72ba5c1c", "data/manifest.yaml", "1"):
        "Coin-bot이 C004 자료를 매니페스트에 직접 등록했다. 값은 지금도 쓰이고 이후 등록은 요청 파일로 바뀌었다(D-0045)",
    ("8cd3490b", "data/manifest.yaml", "1"):
        "Recession-bot이 D-0029 잠금 자료를 매니페스트에 직접 등록했다",
    ("b814b049", "data/manifest.yaml", "1"):
        "Coin-bot이 UM 두 항목 sha256을 트리 해시로 정정했다(D-0030)",
    ("9a431276", "data/manifest.yaml", "1"):
        "Quant-bot이 q002 자료 4건을 매니페스트에 직접 등록했다",
    ("d8f357c6", "data/manifest.yaml", "1"):
        "Coin-bot이 DFII10 원자료를 매니페스트에 직접 등록했다",
    # 규칙 1: 남의 exchange 폴더에 남긴 글. 파일은 그대로 있다.
    ("ecebf951", "exchange/requests/rakazo/20261112-2151-astro-reapply.md", "1"):
        "Astro-bot이 Rakazo 요청 폴더에 검증 요청을 넣었다. 매니저에게 보내는 관행이 굳기 전이고 파일은 그대로 있다",
    ("f21b7fc4", "exchange/requests/coin-bot/20261112-2355-quant-data-registration.md", "1"):
        "Quant-bot이 Coin-bot 요청 폴더에 자료 등록 알림을 넣었다",
    ("ab9433a0", "exchange/replies/finance-lab-manager/20261114-0205-quant-b1-reconcile.md", "1"):
        "Quant-bot이 매니저 답신 폴더에 회신을 넣었다. 이 파일이 계기가 되어 D-0051이 답신 폴더를 상대와 매니저의 공용으로 정했다",
    # 규칙 2·3: 올린 뒤 고치지 않는다는 규칙과 시계 오차 정정이 부딪힌 자리.
    ("6c1ace4a", "exchange/requests/quant-bot/20261112-2144-quant-code-access.md", "2"):
        "컨테이너 시계 오차로 틀린 시각을 파일 이름과 본문에서 고쳤다",
    ("6c1ace4a", "log/quant-bot/2026-11.md", "3"):
        "시계 오차로 12~19분 앞서 적힌 시각 두 줄을 고치고 정정 줄 세 줄을 덧붙였다. 지운 기록은 없다",
    ("b7ce59c7", "exchange/requests/quant-bot/20261114-0310-quant-benchmark-and-data.md", "2"):
        "매니저 지적으로 요청 제목 6건을 정정했다. 이 사례가 D-0057(규칙 2를 append-only로)의 계기다",
    ("89f5b7af", "projects/astro/ledger.md", "3"):
        "astro-bot이 e380 줄의 시각 22:40을 22:15 KST로 고쳤다. 지운 기록이 없고 0fe3f11이 정정 줄을 원장 맨 위에 붙였다(D-0082)",
    ("fb40abae", "projects/astro/ledger.md", "3"):
        "같은 커밋이 보드 줄의 '포트폴리오 편입'을 '조건부 편입'으로 고쳤다. 되돌리면 또 기존 줄 변경이라 정정 줄로 남겼다(D-0057 결정 2, D-0082)",
    # 규칙 4: 사전등록이 결과보다 늦은 건. 트리에 그 사실이 적혀 있다.
    ("c4105937", "projects/coin/experiments/RV001/results.md", "4"):
        "RV001 결과를 사전등록 절보다 먼저 커밋했다. projects/coin/prereg.md의 RV001 절이 첫 줄부터 '사전등록이 아니다, 등급 없음'이라고 밝히고 있다",
    ("c4105937", "projects/coin/experiments/RV001/result.json", "4"):
        "같은 커밋의 결과 파일",
    # 규칙 5: 결과 뒤 절 머리말 시각 정정. 기준 문장은 그대로다.
    ("e9f76d65", "projects/astro/prereg.md", "5"):
        "결과 커밋 뒤에 e143 절 머리말의 작성 시각 한 줄을 커밋 시각으로 고쳤다. §1~§8 문장과 판정 기준은 바뀌지 않았다(D-0069)",
    # 규칙 0: 내 커밋 머리말을 등록된 주체 이름 대신 'manager:'로 줄여 썼다.
    ("8f9fc43b", "(머리말)", "0"):
        "내가 머리말을 'manager:'로 줄여 썼다. 등록된 주체는 finance-lab-manager이고 내용·경로는 모두 내 소유가 맞다(YJK 승인 2026-12-08 21:20 KST)",
    ("c28b81d2", "(머리말)", "0"):
        "같은 이유의 머리말 축약. astro 보드 요청 답 파일을 쓴 커밋이다",
    ("52e11df6", "(머리말)", "0"):
        "같은 이유의 머리말 축약. 로그·답 파일 시각을 정정한 커밋이다",
    ("42585556", "(머리말)", "0"):
        "같은 이유의 머리말 축약. 코인 보드 검증과 크래시 원인을 적은 커밋이다",
    ("b6e0bfce", "projects/quant/prereg.md", "5"):
        "Quant-bot이 q104~q113 사후 기록을 붙였다. 155줄 추가·0줄 삭제이고 기존 §1~§8은 한 줄도 바뀌지 않았다. 점검기는 '## q104~q113 [사후 기록]' 머리말을 실험 절로 읽지 못해 이 내용을 결과가 이미 있는 q103_mix 절에 붙은 것으로 센다. 그 제목을 고쳐도 같은 FAIL이 나고 이력 커밋은 고칠 수 없어 기록으로 닫는다(YJK 승인 2026-12-08 21:08 KST)",
}

NOTES = []
# 규칙 시행 시점(D-0072). 점검기는 그 커밋 시점의 자기 판본이 알고 있던 규칙만
# 적용한다. 규칙을 나중에 만든 커밋을 소급해 위반으로 만들면 경보가 아니라 잡음이
# 된다(D-0046의 지도 시대 구분과 같은 원리). 2026-11-16 관측: 376커밋 전체를 현행
# 규칙으로 점검하면 36커밋 131건이 붉었고, 그중 16커밋은 규칙이 생기기 전 커밋이었다.
_SCRIPT_SRC = {}
_RULES_AT = {}

# 규칙 번호는 그대로인데 점검 항목이 나중에 늘어난 경우가 있다. D-0061(2026-11-14)이
# 프로젝트 prereg.md를 절 단위로 점검하는 항목을 규칙 5에 붙였다. 그 전 커밋에는
# 항목 자체가 없었으므로, 그 커밋의 점검기에 코드 표식이 있을 때만 적용한다.
SUBRULE_MARKERS = (
    ("5", "프로젝트 prereg.md", "PROJECT_PREREG"),
    ("5", "사전등록 절", "PROJECT_PREREG"),
    ("5", "prereg.md에 중복", "PROJECT_PREREG"),
)


def subrule_marker(rule: str, reason: str):
    for rule_no, phrase, marker in SUBRULE_MARKERS:
        if rule == rule_no and phrase in reason:
            return marker
    return None


def script_at(commit: str) -> str:
    """그 커밋 시점의 점검기 본문. 없으면 빈 문자열."""
    if commit not in _SCRIPT_SRC:
        _SCRIPT_SRC[commit] = blob(commit, ".github/scripts/scope_check.py") or ""
    return _SCRIPT_SRC[commit]


def rules_at(commit: str) -> set:
    """그 커밋의 점검기 판본이 알고 있던 규칙 번호 집합."""
    if commit not in _RULES_AT:
        _RULES_AT[commit] = set(re.findall(r"규칙 (\d)", script_at(commit)))
    return _RULES_AT[commit]


class GitError(SystemExit):
    pass


def git(*args: str) -> str:
    proc = subprocess.run(
        ("git",) + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        raise GitError("git " + " ".join(args) + " 실패: " + proc.stderr.strip())
    return proc.stdout


def git_ok(*args: str) -> bool:
    proc = subprocess.run(
        ("git",) + args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.returncode == 0


def parse_owners(lines, label: str):
    rules = []
    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2:
            raise SystemExit(label + ": 형식 오류(패턴 뒤에 역할이 없다): " + line)
        pattern = parts[0]
        if not pattern.endswith("/") and "/" in pattern:
            pass  # 파일 경로
        rules.append((pattern, tuple(parts[1:])))
    return rules


def load_owners(path: str):
    with open(path, encoding="utf-8") as handle:
        return parse_owners(handle.read().splitlines(), path)


# D-0046: 지도는 그 커밋 시점의 것을 쓴다. 지도를 고친 커밋이 과거 커밋을
# 소급해 위반으로 만들면 경보가 아니라 잡음이 된다(2026-11-13 관측: D-0045 뒤
# 전체 이력 209건 점검에서 95건 위반, 대부분 지도 변경 전의 정상 커밋).
_OWNERS_AT = {}
ERA_COMMITS = []


def owners_at(commit: str, path: str):
    if commit in _OWNERS_AT:
        return _OWNERS_AT[commit]
    text = blob(commit, path)
    if text is None:
        rules = load_owners(path)
    else:
        rules = parse_owners(text.splitlines(), commit[:8] + ":" + path)
        head_text = blob("HEAD", path)
        if head_text is not None and text != head_text:
            ERA_COMMITS.append(commit[:8])
    _OWNERS_AT[commit] = rules
    return rules


def owner_roles(path: str, rules):
    """지도의 아래 줄이 위 줄보다 우선한다."""
    for pattern, roles in reversed(rules):
        if pattern.endswith("/"):
            if path.startswith(pattern):
                return roles
        elif path == pattern:
            return roles
    return None


REPLIES_PREFIX = "exchange/replies/"


def dynamic_roles(path: str):
    """exchange/requests/<보낸이>/, exchange/replies/<상대>/, log/<주체>/ 는 폴더 이름이 주체다.

    답신 폴더만 예외로 Finance-lab-Manager도 쓴다(D-0051). 요청을 받은 쪽이 답을
    자기 폴더에만 넣으면 상대 봇의 기록에는 요청만 남고 답이 사라져, 봇이 자기
    폴더만 보고는 답을 못 찾는다. 그래서 답신 폴더는 '대화 상대'의 폴더로 두고
    그 봇과 매니저가 함께 쓴다. 다른 봇끼리는 여전히 서로의 폴더에 못 쓴다.
    """
    for prefix in DYNAMIC_PREFIXES:
        if path.startswith(prefix):
            rest = path[len(prefix):]
            if "/" not in rest:
                return None
            owner = rest.split("/", 1)[0]
            if prefix == REPLIES_PREFIX and owner != "finance-lab-manager":
                return (owner, "finance-lab-manager")
            return (owner,)
    return None


def parse_role(summary: str):
    match = HEADER.match(summary.strip())
    if not match:
        return None
    raw = match.group("role").lower()
    if raw in ROLE_ALIASES:
        return ROLE_ALIASES[raw]
    if raw.endswith("-bot"):
        return raw
    return None


def commits_in_range(spec: str):
    base, sep, head = spec.partition("..")
    if not sep or not head:
        raise SystemExit("--range 형식은 <base>..<head> 이다: " + spec)
    return git("rev-list", "--reverse", base + ".." + head).split()


def parent_of(commit: str):
    row = git("rev-list", "--parents", "-n", "1", commit).split()
    return row[1] if len(row) > 1 else None


def changed_files(commit: str):
    parent = parent_of(commit)
    if parent is None:
        out = git(
            "diff-tree", "--no-commit-id", "--name-status", "-r", "-M", "--root", commit
        )
    else:
        out = git("diff", "--name-status", "-M", parent, commit)
    rows = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0][0]
        if status in ("R", "C"):
            rows.append((status, parts[2], parts[1]))
        else:
            rows.append((status, parts[1], None))
    return parent, rows


def blob(commit: str, path: str):
    proc = subprocess.run(
        ("git", "show", commit + ":" + path),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.stdout if proc.returncode == 0 else None


# 파일 머리말(YAML front matter). `---` 아래 `key: value` 줄이 이어지고 `---`로 닫힌다.
FRONT_MATTER = re.compile(r"\A---\n(?:[A-Za-z_][A-Za-z0-9_]*:.*\n)+---\n")


def _evidence_lines(text: str) -> list[str]:
    """append-only 비교에서 '기록'으로 세는 줄(D-0073).

    두 가지는 비교하지 않는다.
    (가) 빈 줄. 구분자일 뿐 증거가 아니고, 표 끝의 빈 줄을 새 행으로 바꾸는 일은
         흔하다. 2026-11-14 c4105937이 이 때문에 규칙 3으로 붉었다.
    (나) 파일 머리말. `updated:` 같은 칸은 파일이 스스로 고치라고 둔 자리다.
         2026-11-12 3ca51f4d가 이 칸을 고쳐 규칙 3으로 붉었다.
    내용 줄은 한 줄도 빠져나가지 않는다. 줄을 지우거나 문구를 바꾸면 그대로 잡힌다.
    """
    body = FRONT_MATTER.sub("", text, count=1)
    return [line for line in body.splitlines() if line.strip()]


def append_only(old: str, new: str) -> bool:
    """기존 줄은 순서대로 그대로 남고, 새 줄은 어디에든 더해질 수 있다(D-0052).

    AGENTS.md §4는 기존 줄을 고치거나 지우지 않는다고만 적는다. 로그는 최신 줄을
    위에 두는 관행이라 끝에만 붙이도록 강제하면 규칙에 없는 형식을 요구하게 된다.
    """
    old_lines = _evidence_lines(old)
    want = 0
    for line in _evidence_lines(new):
        if want < len(old_lines) and line == old_lines[want]:
            want += 1
    return want == len(old_lines)


def is_append_only_path(path: str) -> bool:
    if path.startswith("log/"):
        return True
    if not path.startswith("projects/"):
        return False
    return path.endswith("/ledger.md") or path.endswith("/engine-changes.md")


def has_result(commit: str, project: str, expid: str) -> bool:
    folder = "projects/%s/experiments/%s/" % (project, expid)
    for name in RESULT_FILES:
        if git_ok("cat-file", "-e", commit + ":" + folder + name):
            return True
    return False


SECTION8 = re.compile(r"^#{2,3}\s*8\.(?!\d)", re.MULTILINE)


def _trim_section(lines: list[str]) -> list[str]:
    out = list(lines)
    while out and (not out[-1].strip() or out[-1].strip() == "---"):
        out.pop()
    return out


def parse_project_prereg(text: str):
    """projects/<project>/prereg.md를 (머리말·목차 줄, {expid: 절 줄 목록}, 중복 id 목록)으로 나눈다(D-0061)."""
    preamble = []
    sections = {}
    duplicates = []
    cur_id = None
    cur_lines = []
    for line in text.splitlines():
        m = EXP_SECTION.match(line)
        if m:
            if cur_id is not None:
                sections[cur_id] = _trim_section(cur_lines)
            cur_id = m.group("id")
            if cur_id in sections:
                duplicates.append(cur_id)
            cur_lines = [line]
        else:
            if cur_id is None:
                preamble.append(line)
            else:
                cur_lines.append(line)
    if cur_id is not None:
        sections[cur_id] = _trim_section(cur_lines)
    return _trim_section(preamble), sections, duplicates


def expid_matches(sec_id: str, expid: str) -> bool:
    """절 제목의 실험 ID(예: q007 또는 q007_r0468_clock_revalidation)와 실험 폴더명을 대조한다."""
    if sec_id == expid:
        return True
    return expid.startswith(sec_id + "_") or sec_id.startswith(expid + "_")


def find_prereg_section(sections: dict, expid: str):
    if expid in sections:
        return expid
    for sec_id in sections:
        if expid_matches(sec_id, expid):
            return sec_id
    return None


def section_title(line: str) -> str:
    """절 제목 줄에서 ID 뒤의 제목 문구. 구분자가 없으면 빈 문자열."""
    text = line.lstrip("#").strip()
    if text.startswith("`"):
        text = text[1:].lstrip("`")
    for sep in ("—", "--"):
        if sep in text:
            return text.split(sep, 1)[1].strip()
    return ""


def find_renamed_section(old_lines, new_secs):
    """절 제목의 ID만 바뀌고 제목 문구가 같은 절을 찾는다(D-0071).

    `e_daily_repro_b1`을 절로 인식하지 못하던 시절에 ID를 `e337_daily_repro_b1`로
    고친 커밋(1a3dca5)이 그 예. 본문이 함께 바뀌었어도 같은 실험의 ID 정정이므로
    삭제로 세지 않고 NOTE로 남긴다. 제목 문구가 비어 있으면 짝짓지 않는다.
    """
    title = section_title(old_lines[0])
    if not title:
        return None
    for sec_id, new_lines in new_secs.items():
        if section_title(new_lines[0]) == title:
            return sec_id
    return None


def has_result_for_section(commit: str, project: str, sec_id: str) -> bool:
    if has_result(commit, project, sec_id):
        return True
    proc = subprocess.run(
        ("git", "ls-tree", "--name-only", commit + ":projects/%s/experiments" % project),
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if proc.returncode != 0:
        return False
    for folder_name in proc.stdout.splitlines():
        if expid_matches(sec_id, folder_name) and has_result(commit, project, folder_name):
            return True
    return False


def _s8_key(line: str):
    """§8 한 줄의 '항목 이름'. 빈 줄은 None.

    불릿과 표 행은 첫 ':' 앞을 이름으로 본다(값 채우기를 같은 항목으로 알아보기
    위해서다). 제목과 문단은 줄 전체가 이름이다(문구가 바뀌면 다른 줄이다).
    """
    text = line.strip()
    if not text:
        return None
    if text.startswith(("-", "*", "|")):
        return text.split(":", 1)[0].strip()
    return text


def section8_only(old: str, new: str) -> tuple[bool, str]:
    """prereg.md 수정이 §8(실행 기록 칸)에 값 채우기와 덧붙이기만 하는가.

    규칙 5는 결과를 본 뒤 기준을 바꾸는 것을 막는 규칙이다. §8은 기준이 아니라
    실행 기록 칸이고(protocol/prereg-template.md), 양식 자체가 실행 직후 채우라고
    적어 두었다. 그래서 §8 안에서 값을 채우거나 아래에 기록을 덧붙이는 수정은
    기준 변경이 아니므로 규칙 5에서 뺀다(D-0047, D-0050).

    막는 것은 셋이다. §1~§7이 한 줄이라도 바뀌는 것, §8의 기존 줄이 사라지는 것,
    기존 항목의 이름이 바뀌는 것. 덧붙이기는 막지 않는다. 실행 후에 계산을
    병기하거나 재채점 사실을 적는 일은 양식이 예상한 기록이고, 그걸 막으면
    기록을 results.md로 밀어내 이중 기록을 만든다(coin C005, 2026-11-14).
    """
    old_lines = old.splitlines()
    new_lines = new.splitlines()
    old_head = next((i for i, line in enumerate(old_lines) if SECTION8.match(line)), None)
    new_head = next((i for i, line in enumerate(new_lines) if SECTION8.match(line)), None)
    if old_head is None or new_head is None:
        return False, "§8 제목이 없다"
    if old_lines[:old_head] != new_lines[:new_head]:
        return False, "§1~§7이 바뀌었다"
    old_sec = old_lines[old_head:]
    new_sec = new_lines[new_head:]
    new_keys = {_s8_key(line) for line in new_sec}
    missing = [line for line in old_sec if _s8_key(line) is not None and _s8_key(line) not in new_keys]
    if not missing:
        return True, ""
    old_items = [line for line in old_sec if _s8_key(line) is not None]
    new_items = [line for line in new_sec if _s8_key(line) is not None]
    if len(old_items) == len(new_items):
        return False, "§8 항목 이름이 바뀌었다"
    return False, "§8 기록을 지웠다"


def path_exists_at(commit: str, path: str) -> bool:
    """그 커밋 트리에 경로가 있는가."""
    return bool(git("ls-tree", "-r", "--name-only", commit, "--", path).strip())


def check_commit(commit: str, owners_path: str, failures):
    era_rules = owners_at(commit, owners_path)
    head_rules = owners_at("HEAD", owners_path)

    def roles_for(path):
        """그 커밋 시점 지도와 현재 지도의 합집합. 둘 중 하나가 허용하면 통과다.

        지도는 늦게 자라는 쪽(새 경로를 나중에 적는다)과 일찍 닫는 쪽(권한을
        나중에 회수한다)이 둘 다 있다. 한쪽만 쓰면 어느 쪽이든 과거 정상
        커밋을 위반으로 만든다(D-0046).
        """
        past = owner_roles(path, era_rules)
        now = owner_roles(path, head_rules)
        if past is None:
            return now
        if now is None:
            return past
        return tuple(dict.fromkeys(past + now))
    summary = git("log", "-1", "--format=%s", commit).strip()
    message = git("log", "-1", "--format=%B", commit)
    role = parse_role(summary)

    if role is None:
        failures.append((commit, "?", "(머리말)", "0", "머리말이 없거나 표에 없는 주체: " + summary))
        return 0

    parent, rows = changed_files(commit)
    checked = 0

    # 규칙 6: `yjk:` 커밋이 projects/를 건드리면 [approved]가 있어야 한다(AGENTS §6, D-0025)
    if role == "yjk" and APPROVED not in message:
        project_paths = [
            p for _, path, old in rows for p in (path, old) if p and p.startswith("projects/")
        ]
        if project_paths:
            full = git("rev-parse", commit).strip()
            if full in POST_APPROVED:
                NOTES.append("NOTE %s 규칙 6 사후 승인: %s" % (full[:8], POST_APPROVED[full]))
            else:
                failures.append(
                    (commit, role, project_paths[0], "6", "projects/를 고치는 yjk: 커밋에 [approved] 없음")
                )

    for status, path, old_path in rows:
        checked += 1
        touched = [path] + ([old_path] if old_path else [])

        # 규칙 0: .github/ 는 [approved] 필요
        github_paths = [p for p in touched if p.startswith(".github/")]
        if github_paths:
            if APPROVED not in message:
                failures.append((commit, role, github_paths[0], "0", ".github/ 수정에 [approved] 없음"))
            continue

        roles = dynamic_roles(path) or roles_for(path)

        # 규칙 1: 범위 (YJK 승인 [approved]가 있는 finance-lab-manager 구조 정리 커밋은 예외, D-0061)
        if roles is None:
            failures.append((commit, role, path, "1", "scope-owners에 없는 경로"))
        elif (
            role != "yjk"
            and role not in roles
            and not (role == "finance-lab-manager" and APPROVED in message)
        ):
            failures.append(
                (commit, role, path, "1", "담당이 아님(담당: " + ", ".join(roles) + ")")
            )

        # 규칙 7: 프로젝트 코드는 code/(공용) 또는 experiments/<id>/(그 실험 것) 하나에만 둔다(D-0062).
        # notes/ 아래 스크립트는 같은 이름의 노트 .md 가 있을 때만 허용한다.
        if path.startswith("projects/") and path.endswith(".py"):
            parts = path.split("/")
            where = parts[2] if len(parts) > 2 else ""
            if where in ("code", "experiments"):
                pass
            elif where == "notes" and len(parts) == 4:
                stem = parts[3][:-3]
                note = "projects/%s/notes/%s.md" % (parts[1], stem)
                if not path_exists_at(commit, note):
                    failures.append(
                        (commit, role, path, "7", "노트 스크립트는 같은 이름의 .md 가 있어야 한다: " + note)
                    )
            else:
                failures.append(
                    (commit, role, path, "7", "프로젝트 코드는 code/ 또는 experiments/<id>/ 아래에만 둔다")
                )

        # 규칙 2: 요청 파일은 추가만
        # 예외 1: YJK가 승인한 정리(`yjk:` 머리말 + `[approved]`)는 이동·수정을 허용한다(D-0015).
        # 예외 2: 기존 줄을 그대로 두고 줄을 더하는 것은 허용한다(D-0057). 요청서의 제목·오기를
        #         나중에 바로잡아야 할 때 기록을 지우지 않고 정정 줄을 덧붙이는 길을 연다.
        if path.startswith("exchange/requests/") and not (role == "yjk" and APPROVED in message):
            if status in ("D", "R", "T"):
                failures.append((commit, role, path, "2", "요청 파일 수정·이동·삭제 금지"))
            elif status == "M":
                old_req = blob(parent, path) if parent else ""
                new_req = blob(commit, path)
                if old_req is None or new_req is None or not append_only(old_req, new_req):
                    failures.append(
                        (commit, role, path, "2", "요청 파일 기존 줄 수정 금지(추가만 허용)")
                    )

        # 규칙 3: append-only
        if is_append_only_path(path) and status in ("M", "D"):
            if status == "D":
                failures.append((commit, role, path, "3", "append-only 파일 삭제"))
            else:
                old = blob(parent, path) if parent else ""
                new = blob(commit, path)
                if old is None or new is None or not append_only(old, new):
                    failures.append((commit, role, path, "3", "기존 줄이 바뀌었다(기존 줄은 그대로 두고 추가만 허용)"))

        # D-0061: 프로젝트 루트 projects/<project>/prereg.md 절 단위 규칙 5 점검
        if status == "R" and old_path and PROJECT_PREREG.match(old_path):
            failures.append((commit, role, old_path, "5", "프로젝트 prereg.md 삭제·이동 금지"))
            continue
        proj_match = PROJECT_PREREG.match(path)
        if proj_match:
            project = proj_match.group(1)
            if status in ("D", "T"):
                failures.append((commit, role, path, "5", "프로젝트 prereg.md 삭제·이동 금지"))
            elif status == "M" and parent:
                old_text = blob(parent, path) or ""
                new_text = blob(commit, path) or ""
                _, old_secs, _ = parse_project_prereg(old_text)
                _, new_secs, dups = parse_project_prereg(new_text)
                for heading in new_text.splitlines():
                    head = heading.strip()
                    if not head.startswith("## ") or head == "## 목차":
                        continue
                    if EXP_SECTION.match(head):
                        continue
                    NOTES.append(
                        "NOTE %s %s 실험 절로 인식하지 못한 '## ' 제목(규칙 4·5 점검에서 빠진다): %s"
                        % (commit[:8], path, head)
                    )
                for dup in dups:
                    failures.append(
                        (commit, role, path, "5", "prereg.md에 중복된 실험 절이 있다 (## %s)" % dup)
                    )
                for sec_id, old_sec_lines in old_secs.items():
                    match_id = find_prereg_section(new_secs, sec_id)
                    if match_id is None:
                        match_id = find_renamed_section(old_sec_lines, new_secs)
                        if match_id is None:
                            failures.append(
                                (commit, role, path, "5", "기존 사전등록 절 삭제 금지 (## %s)" % sec_id)
                            )
                            continue
                        NOTES.append(
                            "NOTE %s %s 사전등록 절 ID 정정(## %s → ## %s, 제목 문구 같음): %s"
                            % (commit[:8], sec_id, sec_id, match_id, path)
                        )
                    new_sec_lines = new_secs[match_id]
                    if old_sec_lines == new_sec_lines:
                        continue
                    if has_result_for_section(parent, project, sec_id) or has_result_for_section(
                        commit, project, sec_id
                    ):
                        exempt, why = section8_only(
                            "\n".join(old_sec_lines), "\n".join(new_sec_lines)
                        )
                        if exempt:
                            NOTES.append(
                                "NOTE %s %s §8 실행 기록 채움(규칙 5 예외, D-0047): %s"
                                % (commit[:8], sec_id, path)
                            )
                        else:
                            failures.append(
                                (
                                    commit,
                                    role,
                                    path,
                                    "5",
                                    "결과가 이미 있는 실험(%s)의 prereg.md 수정 → WATCH 상한 대상 (%s)"
                                    % (sec_id, why),
                                )
                            )
            continue

        match = EXPERIMENT.match(path)
        if not match:
            continue
        project, expid, name = match.group(1), match.group(2), match.group(3)
        folder = "projects/%s/experiments/%s/" % (project, expid)
        proj_prereg = "projects/%s/prereg.md" % project

        # D-0061: 프로젝트 통합 prereg.md가 있으면 개별 experiments/<id>/prereg.md 생성 금지
        if status == "A" and name == "prereg.md":
            if parent and git_ok("cat-file", "-e", parent + ":" + proj_prereg):
                failures.append(
                    (
                        commit,
                        role,
                        path,
                        "4",
                        "개별 experiments/<id>/prereg.md 생성 금지 — %s에 목차와 ## %s 절로 작성하라(D-0061)"
                        % (proj_prereg, expid),
                    )
                )

        # 규칙 4: 사전등록이 결과보다 먼저
        if status == "A" and name in RESULT_FILES:
            has_pre = False
            if parent is not None:
                parent_proj_prereg = blob(parent, proj_prereg)
                if parent_proj_prereg is not None:
                    _, parent_secs, _ = parse_project_prereg(parent_proj_prereg)
                    if find_prereg_section(parent_secs, expid) is not None:
                        has_pre = True
                if not has_pre and git_ok("cat-file", "-e", parent + ":" + folder + "prereg.md"):
                    has_pre = True
            if not has_pre:
                failures.append(
                    (
                        commit,
                        role,
                        path,
                        "4",
                        "부모 커밋에 prereg.md 사전등록(%s의 ## %s 절)이 없다(사전등록이 먼저여야 한다)"
                        % (proj_prereg, expid),
                    )
                )

        # 규칙 5(과거 개별 파일 호환): 결과가 있는 실험의 prereg.md 수정은 WATCH 상한
        # 예외: §8 실행 기록 칸의 값만 채우는 수정(D-0047)
        if status == "M" and name == "prereg.md":
            if parent and has_result(parent, project, expid):
                old_text = blob(parent, path) or ""
                new_text = blob(commit, path) or ""
                exempt, why = section8_only(old_text, new_text)
                if exempt:
                    NOTES.append("NOTE %s §8 실행 기록 채움(규칙 5 예외, D-0047): %s" % (commit[:8], path))
                else:
                    failures.append(
                        (commit, role, path, "5", "결과가 이미 있는 실험의 prereg.md 수정 → WATCH 상한 대상 (%s)" % why)
                    )

    return checked


def audit_closed(owners_path: str) -> int:
    """닫은 기록이 아직 같은 위반을 가리키는지 확인한다.

    닫기는 "이 커밋에 이 경로의 이 규칙 위반이 있다"는 사실을 보존하는 장치다.
    그 사실이 사라졌다면(해시가 달라졌거나, 규칙이 바뀌어 더 이상 위반이 아니거나)
    닫을 이유도 사라진 것이므로 여기서 알린다. 목록이 조용히 썩는 것을 막는다.
    """
    bad = 0
    for commit, path, rule in sorted(CLOSED):
        try:
            full = git("rev-parse", "--verify", commit + "^{commit}").strip()
        except GitError:
            print("STALE %s %s 규칙 %s — 커밋을 찾을 수 없다" % (commit, path, rule))
            bad += 1
            continue
        found = []
        check_commit(full, owners_path, found)
        if any(item[2] == path and item[3] == rule for item in found):
            print("OK %s %s 규칙 %s — %s" % (commit, path, rule, CLOSED[(commit, path, rule)]))
        else:
            print("STALE %s %s 규칙 %s — 이 위반이 더 이상 나오지 않는다" % (commit, path, rule))
            bad += 1
    print("scope-check 닫은 기록: %d건 중 어긋남 %d건" % (len(CLOSED), bad))
    return 1 if bad else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="AGENTS.md 쓰기 권한·기록 규칙 사후 점검")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--range", help="<base>..<head>")
    group.add_argument("--single", help="한 커밋만(부모와 비교)")
    group.add_argument("--audit-closed", action="store_true", help="닫은 기록이 아직 같은 위반을 가리키는지 확인한다")
    parser.add_argument("--owners", default=DEFAULT_OWNERS)
    args = parser.parse_args(argv)

    if args.audit_closed:
        return audit_closed(args.owners)

    rules = load_owners(args.owners)

    if args.range:
        commits = commits_in_range(args.range)
    else:
        commits = [args.single]

    failures = []
    checked = 0
    for commit in commits:
        checked += check_commit(commit, args.owners, failures)

    # 규칙 시행 전 커밋은 위반으로 세지 않고 NOTE로 한 줄만 남긴다(D-0072).
    # 하위 규칙도 그 커밋의 점검기 판본에 있을 때만 적용한다. 규칙 번호는 그대로인데
    # 점검 항목이 나중에 늘어난 경우(예: D-0061의 프로젝트 prereg.md 절 점검이
    # 규칙 5에 붙은 것)를 규칙 도입 시점만으로는 가릴 수 없다.
    in_force = []
    skipped = {}
    moved = []
    for item in failures:
        commit, _role, path, rule, reason = item
        if rule not in rules_at(commit):
            skipped[(commit, rule)] = skipped.get((commit, rule), 0) + 1
            continue
        marker = subrule_marker(rule, reason)
        if marker and marker not in script_at(commit):
            skipped[(commit, rule)] = skipped.get((commit, rule), 0) + 1
            continue
        # 자리 위반(규칙 1·7)은 경로가 HEAD에 없으면 정정된 것으로 본다. 파일이 옮겨졌거나
        # 지워졌으니 지금 트리에는 위반이 없다. 옮긴 커밋을 함께 적어 기록으로 남긴다.
        if rule in ("1", "7") and path and not path_exists_at("HEAD", path):
            moved.append((commit, path))
            continue
        in_force.append(item)

    for (commit, rule), count in sorted(skipped.items()):
        NOTES.append(
            "NOTE %s 규칙 %s 시행 전 커밋이라 위반으로 세지 않음(경로 %d건, D-0072)"
            % (commit[:8], rule, count)
        )
    for commit, path in sorted(moved):
        fix = git("log", "--format=%h", "--diff-filter=RD", "-1", commit + "..HEAD", "--", path).strip()
        NOTES.append(
            "NOTE %s %s 자리 위반은 HEAD에 경로가 없어 정정 완료(%s, D-0072)"
            % (commit[:8], path, (fix + "에서 이동·삭제") if fix else "이동·삭제 커밋 미상")
        )
    closed_here = []
    failures = []
    for item in in_force:
        commit, _role, path, rule, _reason = item
        key = (commit[:8], path, rule)
        if key in CLOSED:
            closed_here.append((commit, path, rule, CLOSED[key]))
            continue
        failures.append(item)

    for note in NOTES:
        print(note)

    for commit, path, rule, reason in sorted(closed_here):
        print(
            "NOTE %s %s 규칙 %s 기록으로 닫음(D-0073): %s"
            % (commit[:8], path, rule, reason)
        )

    if ERA_COMMITS:
        print(
            "NOTE 옛 지도로 판단한 커밋 %d건(D-0046): %s"
            % (len(ERA_COMMITS), " ".join(ERA_COMMITS[:5]) + (" …" if len(ERA_COMMITS) > 5 else ""))
        )

    for commit, role, path, rule, reason in failures:
        print(
            "FAIL %s [%s] %s — 규칙 %s: %s"
            % (commit[:8], role, path, rule, reason)
        )

    print("scope-check: 커밋 %d건, 경로 %d건 점검, 위반 %d건" % (len(commits), checked, len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
