#!/usr/bin/env python3
"""scope_check.py 테스트. 임시 git 저장소를 만들어 통과·실패 사례를 확인한다.

    python3 -m unittest discover -s .github/scripts -p 'test_*.py' -v
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(HERE, "scope_check.py")
OWNERS = os.path.join(os.path.dirname(HERE), "scope-owners")

UNKNOWN = "0000000000000000000000000000000000000000"


def _read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class TempRepo:
    """테스트용 저장소. 첫 커밋에 점검 스크립트와 지도를 넣고, 그 뒤 커밋만 점검한다."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = self.tmp.name
        self.run("init", "-q", "-b", "main")
        self.run("config", "user.name", "test")
        self.run("config", "user.email", "test@example.com")
        self.write(".github/scope-owners", _read(OWNERS))
        self.write(".github/scripts/scope_check.py", _read(SCRIPT))
        self.write(".github/workflows/scope-check.yml", "name: scope-check\n")
        self.write("AGENTS.md", "# 규칙\n")
        self.write("README.md", "# 저장소\n")
        self.write("decisions.md", "# 결정\n")
        self.write("protocol/grading.md", "# 등급\n")
        self.write("projects/coin/ledger.md", "| id | 판정 |\n|---|---|\n")
        self.write("projects/coin/status.md", "> 요약: 시작\n")
        self.write("projects/recession/status.md", "> 요약: 시작\n")
        self.write("projects/quant/ledger.md", "| id | 판정 |\n|---|---|\n")
        self.write("exchange/index.md", "# 목록\n")
        self.write("exchange/requests/system-manager/20261111-0250-scope-check.md", "# 요청\n")
        self.write("reviews/compliance/2026-11-11.md", "# 감사\n")
        self.write("log/system-manager/2026-11.md", "- 11-11 시작\n")
        self.write("log/rakazo/2026-11.md", "- 11-11 시작\n")
        self.commit("yjk: 기준선 [approved]")
        self.base = self.head()

    def cleanup(self):
        self.tmp.cleanup()

    def run(self, *args):
        proc = subprocess.run(
            ("git",) + args,
            cwd=self.path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if proc.returncode != 0:
            raise AssertionError("git " + " ".join(args) + ": " + proc.stderr)
        return proc.stdout

    def write(self, path, text):
        full = os.path.join(self.path, path)
        os.makedirs(os.path.dirname(full) or self.path, exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)

    def append(self, path, text):
        with open(os.path.join(self.path, path), "a", encoding="utf-8") as handle:
            handle.write(text)

    def remove(self, path):
        os.remove(os.path.join(self.path, path))

    def commit(self, message, paths=None):
        if paths is None:
            self.run("add", "-A")
        else:
            self.run("add", *paths)
        self.run("commit", "-q", "-m", message)
        return self.head()

    def head(self):
        return self.run("rev-parse", "HEAD").strip()

    def check(self, head=None, base=None):
        head = head or self.head()
        base = base or self.base
        proc = subprocess.run(
            (sys.executable, SCRIPT, "--range", base + ".." + head),
            cwd=self.path,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        return proc.returncode, proc.stdout


class ScopeCheckTest(unittest.TestCase):
    def setUp(self):
        self.repo = TempRepo()

    def tearDown(self):
        self.repo.cleanup()

    def assertPass(self, head=None, base=None):
        code, out = self.repo.check(head=head, base=base)
        self.assertEqual(code, 0, "통과해야 하는데 실패했다:\n" + out)
        return out

    def assertFail(self, head=None, base=None, expect=()):
        code, out = self.repo.check(head=head, base=base)
        self.assertEqual(code, 1, "실패해야 하는데 통과했다:\n" + out)
        for needle in expect:
            self.assertIn(needle, out)
        return out

    # 1. 정상 Rakazo 커밋 통과
    def test_rakazo_project_commit_passes(self):
        self.repo.write("projects/coin/status.md", "> 요약: 코인 첫 실험\n")
        self.repo.commit("coin: e001 사전등록")
        self.assertPass()

    # 1-1. 프로젝트 코드는 code/ 또는 experiments/<id>/ 에 두면 통과 (D-0062)
    def test_project_code_location_passes(self):
        self.repo.write("projects/quant/code/c0_lib.py", "X = 1\n")
        self.repo.write("projects/quant/experiments/q001/run.py", "Y = 1\n")
        self.repo.write("projects/quant/notes/d001.md", "# 노트\n")
        self.repo.write("projects/quant/notes/d001.py", "Z = 1\n")
        self.repo.commit("quant-bot: 구조 통일")
        self.assertPass()

    # 1-2. 프로젝트 루트나 임의 폴더의 .py 는 실패
    def test_project_code_wrong_folder_fails(self):
        self.repo.write("projects/quant/tools/helper.py", "X = 1\n")
        self.repo.commit("quant-bot: 도구")
        self.assertFail(expect=("규칙 7",))

    # 1-3. 노트 .md 가 없는 노트 스크립트는 실패
    def test_note_script_without_note_fails(self):
        self.repo.write("projects/quant/notes/d002.py", "X = 1\n")
        self.repo.commit("quant-bot: 노트 스크립트")
        self.assertFail(expect=("규칙 7",))

    # 2. 정상 Finance-lab-Manager 규칙 문서 커밋 통과 (D-0010)
    def test_rule_doc_owner_commit_passes(self):
        self.repo.write("AGENTS.md", "# 규칙 v2\n")
        self.repo.commit("finance-lab-manager: 문구 정리")
        self.assertPass()

    # 2-1. YJK 승인 정리는 요청 파일 이동 허용 (D-0015)
    def test_yjk_approved_request_move_passes(self):
        os.makedirs(os.path.join(self.repo.path, "exchange/requests/grok-bot"), exist_ok=True)
        self.repo.run("mv", "exchange/requests/system-manager/20261111-0250-scope-check.md", "exchange/requests/grok-bot/20261111-0250-scope-check.md")
        self.repo.commit("yjk: 요청 폴더 정리 [approved]")
        self.assertPass()

    # 2-2. 승인 없는 요청 파일 이동은 실패
    def test_unapproved_request_move_fails(self):
        os.makedirs(os.path.join(self.repo.path, "exchange/requests/grok-bot"), exist_ok=True)
        self.repo.run("mv", "exchange/requests/system-manager/20261111-0250-scope-check.md", "exchange/requests/grok-bot/20261111-0250-scope-check.md")
        self.repo.commit("yjk: 요청 폴더 정리")
        self.assertFail(expect=("규칙 2",))

    # 3. 머리말 없음 실패
    def test_missing_header_fails(self):
        self.repo.write("projects/coin/status.md", "> 요약: x\n")
        self.repo.commit("사전등록 추가")
        self.assertFail(expect=("규칙 0", "머리말"))

    # 4. 남의 폴더 수정 실패
    def test_other_owner_path_fails(self):
        self.repo.write("AGENTS.md", "# 규칙 v3\n")
        self.repo.commit("coin: 규칙 고침")
        self.assertFail(expect=("규칙 1", "담당이 아님"))

    # 5. 요청 파일 기존 줄 수정 실패
    def test_modifying_request_fails(self):
        self.repo.write("exchange/requests/system-manager/20261111-0250-scope-check.md", "# 요청 수정\n")
        self.repo.commit("system-manager: 요청 고침")
        self.assertFail(expect=("규칙 2",))

    # 5-b. 요청 파일에 정정 줄 덧붙이기는 통과(D-0057)
    def test_appending_to_request_passes(self):
        self.repo.append(
            "exchange/requests/system-manager/20261111-0250-scope-check.md",
            "\n- 정정: 제목의 5건은 6건이 맞다\n",
        )
        self.repo.commit("system-manager: 요청 정정 줄 추가")
        self.assertPass()

    # 6. ledger 줄 삭제 실패
    def test_ledger_rewrite_fails(self):
        self.repo.write("projects/coin/ledger.md", "| id | 판정 |\n")
        self.repo.commit("coin: 원장 정리")
        self.assertFail(expect=("규칙 3",))

    def test_ledger_append_passes(self):
        self.repo.append("projects/coin/ledger.md", "| e001 | 미확정 |\n")
        self.repo.commit("coin: e001 원장 추가")
        self.assertPass()

    def test_log_append_passes(self):
        self.repo.append("log/rakazo/2026-11.md", "- 11-11 e001 실행\n")
        self.repo.commit("rakazo: 로그")
        self.assertPass()

    def test_log_insert_above_old_lines_passes(self):
        # D-0052: 기존 줄을 그대로 두고 새 줄을 위에 넣는 것도 허용한다.
        self.repo.write("log/rakazo/2026-11.md", "- 11-12 새 작업\n- 11-11 시작\n")
        self.repo.commit("rakazo: 로그 위에 추가")
        self.assertPass()

    def test_log_edit_line_fails(self):
        self.repo.write("log/rakazo/2026-11.md", "- 11-11 시작 (고침)\n")
        self.repo.commit("rakazo: 로그 줄 수정")
        self.assertFail(expect=("규칙 3",))

    def test_log_reorder_lines_fails(self):
        self.repo.write("log/rakazo/2026-11.md", "- 11-10 옛 줄\n- 11-11 시작\n")
        self.repo.commit("rakazo: 로그 작성")
        self.repo.write("log/rakazo/2026-11.md", "- 11-11 시작\n- 11-10 옛 줄\n")
        self.repo.commit("rakazo: 로그 순서 바꿈")
        self.assertFail(expect=("규칙 3",))

    # 7. prereg 없이 결과 추가 실패
    def test_results_without_prereg_fails(self):
        self.repo.write("projects/quant/experiments/e001/results.md", "# 결과\n")
        self.repo.commit("quant: e001 결과")
        self.assertFail(expect=("규칙 4", "prereg"))

    def test_results_with_same_commit_prereg_fails(self):
        self.repo.write("projects/quant/experiments/e002/prereg.md", "# 사전등록\n")
        self.repo.write("projects/quant/experiments/e002/results.md", "# 결과\n")
        self.repo.commit("quant: e002 결과")
        self.assertFail(expect=("규칙 4",))

    def test_prereg_before_results_passes(self):
        self.repo.write("projects/quant/experiments/e003/prereg.md", "# 사전등록\n")
        self.repo.commit("quant: e003 사전등록")
        self.repo.write("projects/quant/experiments/e003/results.md", "# 결과\n")
        self.repo.commit("quant: e003 결과")
        self.assertPass()

    # 8. .github/ 수정은 [approved] 필요
    def test_github_change_without_approval_fails(self):
        self.repo.write(".github/scope-owners", "AGENTS.md system-manager\n")
        self.repo.commit("system-manager: 지도 수정")
        self.assertFail(expect=("규칙 0", "[approved]"))

    def test_github_change_with_approval_passes(self):
        self.repo.write(".github/scope-owners", "AGENTS.md system-manager\n")
        self.repo.commit("system-manager: 지도 수정 [approved]")
        self.assertPass()

    # 9. recession 머리말이 Rakazo로 통과 (20261111-2140 보완 요청)
    def test_recession_header_passes(self):
        self.repo.write("projects/recession/status.md", "> 요약: Sahm rule 첫 실험\n")
        self.repo.commit("recession: 상태 갱신")
        self.assertPass()

    # 9-b. 봇 이름 머리말이 자기 프로젝트·자기 로그·공유 자료를 모두 쓴다 (D-0033)
    def test_bot_name_header_covers_project_and_log(self):
        self.repo.append("projects/quant/ledger.md", "| q001 | WATCH |\n")
        self.repo.commit("quant-bot: q001 원장 추가")
        self.repo.write("log/quant-bot/2026-11.md", "- 11-13 시작\n")
        self.repo.commit("quant-bot: q001 착수 로그")
        self.repo.write("data/fetch/fetch_quant_q001.py", "# q001 수집기\n")
        self.repo.commit("quant-bot: q001 수집기")
        self.assertPass()

    # 9-b-2. 공유 자료 등록은 Finance-lab-Manager만 (D-0045)
    def test_bot_name_header_cannot_touch_manifest(self):
        self.repo.write("data/manifest.yaml", "version: 1\ndatasets: []\n")
        self.repo.commit("quant-bot: 자료 등록")
        self.assertFail(expect=("규칙 1", "담당이 아님"))

    # 9-b-3. 지도는 그 커밋 시점 것과 현재 것을 함께 본다 (D-0046)
    def test_history_judged_by_map_at_that_commit(self):
        relaxed = _read(OWNERS).replace(
            "data/manifest.yaml finance-lab-manager",
            "data/manifest.yaml finance-lab-manager astro-bot",
        )
        self.repo.write(".github/scope-owners", relaxed)
        self.repo.commit("finance-lab-manager: 지도 완화 [approved]")
        self.repo.write("data/manifest.yaml", "version: 1\ndatasets: []\n")
        era = self.repo.commit("astro-bot: 옛 지도로 등록")
        self.assertPass(head=era)
        self.repo.write(".github/scope-owners", _read(OWNERS))
        self.repo.commit("finance-lab-manager: 지도 강화 [approved]")
        self.repo.write("data/manifest.yaml", "version: 2\ndatasets: []\n")
        self.repo.commit("astro-bot: 닫힌 뒤 등록")
        out = self.assertFail(expect=("규칙 1", "담당이 아님"))
        self.assertNotIn("FAIL " + era[:8], out)

    # 9-c. 남의 프로젝트는 봇 이름 머리말로도 못 쓴다
    def test_bot_name_header_cannot_touch_other_project(self):
        self.repo.write("projects/quant/ledger.md", "| x | y |\n")
        self.repo.commit("coin-bot: 남의 프로젝트")
        self.assertFail(expect=("규칙 1", "담당이 아님"))

    # 10. 지도에 없는 경로 실패
    def test_unknown_path_fails(self):
        self.repo.write("notes/scratch.md", "메모\n")
        self.repo.commit("coin: 메모")
        self.assertFail(expect=("규칙 1", "scope-owners에 없는 경로"))

    # 11. 비밀 저장소 인덱스·아이디어·주간은 Finance-lab-Manager
    def test_finance_lab_manager_paths_pass(self):
        self.repo.write("weekly/2026-W46.md", "# 주간 리뷰\n")
        self.repo.write("ideas/coin/c001-cost-sensitivity.md", "# 제안\n")
        self.repo.commit("finance-lab-manager: 주간 리뷰")
        self.assertPass()

    def test_finance_lab_manager_paths_fail_for_research_role(self):
        self.repo.write("weekly/2026-W46.md", "# 주간 리뷰\n")
        self.repo.commit("coin: 주간 리뷰")
        self.assertFail(expect=("규칙 1", "담당이 아님"))

    # 12. grok bot은 준수 감사를 쓸 수 있고 연구 폴더는 못 쓴다
    def test_grok_bot_compliance_passes(self):
        self.repo.write("reviews/compliance/2026-11-12.md", "# 감사\n")
        self.repo.commit("grok-bot: 2026-11-12 감사")
        self.assertPass()

    def test_grok_bot_project_path_fails(self):
        self.repo.write("projects/coin/status.md", "> 요약: 대신 씀\n")
        self.repo.commit("grok-bot: 상태 대신 씀")
        self.assertFail(expect=("규칙 1",))

    # 13. 결과가 있는 실험의 prereg.md 수정은 WATCH 상한
    def test_prereg_edit_after_results_fails(self):
        self.repo.write("projects/quant/experiments/e004/prereg.md", "# 사전등록\n")
        self.repo.commit("quant: e004 사전등록")
        self.repo.write("projects/quant/experiments/e004/results.md", "# 결과\n")
        self.repo.commit("quant: e004 결과")
        self.repo.write("projects/quant/experiments/e004/prereg.md", "# 사전등록 (기준 바꿈)\n")
        self.repo.commit("quant: e004 기준 변경")
        self.assertFail(expect=("규칙 5", "WATCH 상한"))

    # 13-1. 결과 뒤 §8 실행 기록 칸의 값만 채우는 수정은 통과한다(D-0047)
    def test_prereg_section8_fill_after_results_passes(self):
        prereg = "# 사전등록\n\n## 3. 설계\n\n- 주 검정: A\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋:\n- `code_commit`:\n"
        self.repo.write("projects/quant/experiments/e005/prereg.md", prereg)
        self.repo.commit("quant: e005 사전등록")
        self.repo.write("projects/quant/experiments/e005/results.md", "# 결과\n")
        self.repo.commit("quant: e005 결과")
        filled = prereg.replace("- 사전등록 커밋:", "- 사전등록 커밋: `479a887`").replace(
            "- `code_commit`:", "- `code_commit`: `d69bf20`"
        )
        self.repo.write("projects/quant/experiments/e005/prereg.md", filled)
        self.repo.commit("quant: e005 실행 기록")
        self.assertPass()

    # 13-2. §8이라도 항목 이름을 바꾸면 규칙 5에 걸린다
    def test_prereg_section8_rename_after_results_fails(self):
        prereg = "# 사전등록\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        self.repo.write("projects/quant/experiments/e006/prereg.md", prereg)
        self.repo.commit("quant: e006 사전등록")
        self.repo.write("projects/quant/experiments/e006/results.md", "# 결과\n")
        self.repo.commit("quant: e006 결과")
        self.repo.write(
            "projects/quant/experiments/e006/prereg.md",
            prereg.replace("- 사전등록 커밋:", "- 사전등록 커밋 정정: `479a887`"),
        )
        self.repo.commit("quant: e006 항목 이름 변경")
        self.assertFail(expect=("규칙 5", "§8 항목 이름"))

    # 13-3. §1~§7이 바뀌면 §8을 함께 채워도 규칙 5에 걸린다
    def test_prereg_body_change_after_results_fails(self):
        prereg = "# 사전등록\n\n## 3. 설계\n\n- 주 검정: A\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        self.repo.write("projects/quant/experiments/e007/prereg.md", prereg)
        self.repo.commit("quant: e007 사전등록")
        self.repo.write("projects/quant/experiments/e007/results.md", "# 결과\n")
        self.repo.commit("quant: e007 결과")
        changed = prereg.replace("- 주 검정: A", "- 주 검정: B").replace(
            "- 사전등록 커밋:", "- 사전등록 커밋: `479a887`"
        )
        self.repo.write("projects/quant/experiments/e007/prereg.md", changed)
        self.repo.commit("quant: e007 기준 변경")
        self.assertFail(expect=("규칙 5", "§1~§7"))

    # 13-4. §8에 사후 주석과 표를 덧붙이는 것은 통과한다(D-0050)
    def test_prereg_section8_append_after_results_passes(self):
        prereg = "# 사전등록\n\n## 3. 설계\n\n- 주 검정: A\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋:\n- `code_commit`:\n"
        self.repo.write("projects/coin/experiments/C008/prereg.md", prereg)
        self.repo.commit("coin-bot: C008 사전등록")
        self.repo.write("projects/coin/experiments/C008/results.md", "# 결과\n")
        self.repo.commit("coin-bot: C008 결과")
        filled = prereg.replace("- 사전등록 커밋:", "- 사전등록 커밋: `537f99f`").replace(
            "- `code_commit`:", "- `code_commit`: `2d63850`"
        )
        appended = filled + (
            "\n### 8.1 사후 주석. 지속성 규칙 적용\n\n"
            "| 계산 | 값 |\n|---|---|\n| Newey-West t (L=30) | 6.68 |\n\n"
            "해석: 일별 iid t는 등급에 쓰지 않는다.\n"
        )
        self.repo.write("projects/coin/experiments/C008/prereg.md", appended)
        self.repo.commit("coin-bot: C008 실행 기록과 사후 주석")
        self.assertPass()

    # 13-5. 덧붙이기가 허용돼도 §8의 기존 줄을 지우면 규칙 5에 걸린다(D-0050)
    def test_prereg_section8_delete_with_append_fails(self):
        prereg = "# 사전등록\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋:\n- `code_commit`:\n"
        self.repo.write("projects/coin/experiments/C009/prereg.md", prereg)
        self.repo.commit("coin-bot: C009 사전등록")
        self.repo.write("projects/coin/experiments/C009/results.md", "# 결과\n")
        self.repo.commit("coin-bot: C009 결과")
        cut = (
            "# 사전등록\n\n## 8. 실행 기록 칸\n\n- 사전등록 커밋: `537f99f`\n\n"
            "### 8.1 사후 주석\n\n덧붙임.\n"
        )
        self.repo.write("projects/coin/experiments/C009/prereg.md", cut)
        self.repo.commit("coin-bot: C009 기록 삭제")
        self.assertFail(expect=("규칙 5", "§8 기록을 지웠다"))

    # 13-5b. 프로젝트 단일 prereg.md(D-0061): ## <id> 절이 먼저 있으면 결과 추가 통과
    def test_project_prereg_section_before_results_passes(self):
        prereg = (
            "# quant 사전등록\n\n## 목차\n\n| 실험 ID | 제목 |\n|---|---|\n| q008_test | 실험 8 |\n\n"
            "## q008_test — 실험 8\n\n### 1. 가설\n\n- A\n\n### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        )
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q008_test/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q008 결과")
        self.assertPass()

    # 13-5c. 프로젝트 단일 prereg.md: 짧은 ID(## q009)도 폴더명(q009_slug)과 짝지어진다
    def test_project_prereg_short_id_matches_slug_folder(self):
        prereg = "# quant 사전등록\n\n## q009 — 짧은 ID\n\n### 1. 가설\n\n- A\n"
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q009 사전등록")
        self.repo.write("projects/quant/experiments/q009_slug_folder/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q009 결과")
        self.assertPass()

    # 13-5d. 프로젝트 단일 prereg.md에 해당 ## <id> 절 없이 결과를 추가하면 규칙 4 실패
    def test_project_prereg_missing_section_for_new_result_fails(self):
        prereg = "# quant 사전등록\n\n## q008 — 실험 8\n\n### 1. 가설\n\n- A\n"
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q010/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q010 결과")
        self.assertFail(expect=("규칙 4", "q010"))

    # 13-5e. 프로젝트 단일 prereg.md에 ## <id> 절과 결과를 같은 커밋에 올리면 규칙 4 실패
    def test_project_prereg_same_commit_section_and_results_fails(self):
        self.repo.write("projects/quant/prereg.md", "# quant 사전등록\n\n## q008 — 실험 8\n")
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.append("projects/quant/prereg.md", "\n## q011 — 실험 11\n")
        self.repo.write("projects/quant/experiments/q011/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q011 동시 등록·결과")
        self.assertFail(expect=("규칙 4", "q011"))

    # 13-5f. 프로젝트 prereg.md가 있을 때 개별 experiments/<id>/prereg.md를 새로 만들면 규칙 4 실패
    def test_per_experiment_prereg_blocked_when_project_prereg_exists(self):
        self.repo.write("projects/quant/prereg.md", "# quant 사전등록\n\n## q008 — 실험 8\n")
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q012/prereg.md", "# 개별 사전등록\n")
        self.repo.commit("quant-bot: q012 개별 파일")
        self.assertFail(expect=("규칙 4", "개별 experiments/<id>/prereg.md 생성 금지"))

    # 13-5g. 결과가 있는 실험 절을 그대로 두고 새 실험 절과 목차 줄을 추가하면 통과
    def test_project_prereg_adding_new_section_when_old_has_results_passes(self):
        prereg = (
            "# quant 사전등록\n\n## 목차\n\n- q008\n\n"
            "## q008 — 실험 8\n\n### 1. 가설\n\n- A\n\n### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        )
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q008/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q008 결과")
        updated = prereg.replace("- q008", "- q008\n- q009") + "\n---\n\n## q009 — 실험 9\n\n### 1. 가설\n\n- B\n"
        self.repo.write("projects/quant/prereg.md", updated)
        self.repo.commit("quant-bot: q009 사전등록 추가")
        self.assertPass()

    # 13-5h. 결과가 있는 실험 절의 §1~§7을 고치면 규칙 5 실패
    def test_project_prereg_editing_completed_section_body_fails(self):
        prereg = (
            "# quant 사전등록\n\n## q008 — 실험 8\n\n### 3. 설계\n\n- 주 검정: A\n\n"
            "### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        )
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q008/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q008 결과")
        self.repo.write("projects/quant/prereg.md", prereg.replace("- 주 검정: A", "- 주 검정: B"))
        self.repo.commit("quant-bot: q008 기준 변경")
        self.assertFail(expect=("규칙 5", "q008", "§1~§7"))

    # 13-5i. 결과가 있는 실험 절의 §8 값 채우기·덧붙이기와 목차 상태 갱신은 통과
    def test_project_prereg_section8_fill_on_completed_section_passes(self):
        prereg = (
            "# quant 사전등록\n\n## 목차\n\n| q008 | 진행 중 |\n\n"
            "## q008 — 실험 8\n\n### 3. 설계\n\n- 주 검정: A\n\n"
            "### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n- `code_commit`:\n"
        )
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.write("projects/quant/experiments/q008/results.md", "# 결과\n")
        self.repo.commit("quant-bot: q008 결과")
        filled = (
            prereg.replace("| q008 | 진행 중 |", "| q008 | 완료 |")
            .replace("- 사전등록 커밋:", "- 사전등록 커밋: `1111111`")
            .replace("- `code_commit`:", "- `code_commit`: `2222222`")
            + "\n#### 8.1 사후 주석\n\n기록 보충.\n"
        )
        self.repo.write("projects/quant/prereg.md", filled)
        self.repo.commit("quant-bot: q008 실행 기록 채움")
        self.assertPass()

    # 13-5j. 기존 실험 절을 삭제하면 규칙 5 실패
    def test_project_prereg_deleting_section_fails(self):
        prereg = (
            "# quant 사전등록\n\n## q008 — 실험 8\n\n### 1. 가설\n\n- A\n\n"
            "## q009 — 실험 9\n\n### 1. 가설\n\n- B\n"
        )
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008·q009 사전등록")
        self.repo.write("projects/quant/prereg.md", "# quant 사전등록\n\n## q009 — 실험 9\n\n### 1. 가설\n\n- B\n")
        self.repo.commit("quant-bot: q008 절 삭제")
        self.assertFail(expect=("규칙 5", "기존 사전등록 절 삭제 금지"))

    # 13-6. 답신 폴더는 상대 봇과 Finance-lab-Manager가 함께 쓴다(D-0051)
    def test_manager_can_reply_in_bot_folder(self):
        self.repo.write("exchange/replies/quant-bot/20261114-0100-q003.md", "# 답신\n")
        self.repo.commit("finance-lab-manager: q003 등록 답신")
        self.assertPass()

    # 13-7. 다른 연구 봇은 남의 답신 폴더에 못 쓴다(D-0051)
    def test_bot_cannot_write_other_bot_replies(self):
        self.repo.write("exchange/replies/quant-bot/20261114-0100-cross.md", "# 대신 씀\n")
        self.repo.commit("coin-bot: quant 답신 대신 씀")
        self.assertFail(expect=("규칙 1",))

    # 13-8. 요청 폴더는 여전히 보낸이만 쓴다(D-0051)
    def test_manager_cannot_write_in_bot_request_folder(self):
        self.repo.write("exchange/requests/quant-bot/20261114-0100-fake.md", "# 대신 씀\n")
        self.repo.commit("finance-lab-manager: 남의 요청 폴더")
        self.assertFail(expect=("규칙 1",))

    # 14. yjk는 모든 경로를 쓸 수 있다
    def test_yjk_can_write_anywhere(self):
        self.repo.write("AGENTS.md", "# 규칙 v9\n")
        self.repo.write("projects/coin/status.md", "> 요약: 승인\n")
        self.repo.commit("yjk: 승인 [approved]")  # projects/는 [approved] 필요(규칙 6, D-0025)
        self.assertPass()

    # 14-1. projects/를 고치는 yjk: 커밋에 [approved]가 없으면 실패한다(규칙 6)
    def test_yjk_projects_without_approved_fails(self):
        self.repo.write("projects/coin/status.md", "> 요약: 서식 정리\n")
        self.repo.commit("yjk: 서식 정리")
        self.assertFail(expect=("규칙 6", "[approved] 없음"))

    # 14-2. [approved]가 있으면 통과한다
    def test_yjk_projects_with_approved_passes(self):
        self.repo.write("projects/coin/status.md", "> 요약: 서식 정리\n")
        self.repo.commit("yjk: 서식 정리 [approved]")
        self.assertPass()

    # 14-3. projects/를 건드리지 않는 yjk: 커밋은 [approved] 없이 통과한다
    def test_yjk_rule_doc_without_approved_passes(self):
        self.repo.write("AGENTS.md", "# 규칙 v10\n")
        self.repo.commit("yjk: 규칙 문서")
        self.assertPass()

    # 14-4. 사후 승인 목록의 해시는 위반이 아니라 NOTE로만 나온다
    def test_post_approved_hash_is_note_only(self):
        sys.path.insert(0, HERE)
        import scope_check

        self.repo.write("projects/coin/status.md", "> 요약: 사후 승인\n")
        head = self.repo.commit("yjk: 사후 승인 건")
        old_cwd = os.getcwd()
        old_map = dict(scope_check.POST_APPROVED)
        scope_check.POST_APPROVED[head] = "테스트 사후 승인"
        scope_check.NOTES.clear()
        try:
            os.chdir(self.repo.path)
            code = scope_check.main(["--single", head])
        finally:
            os.chdir(old_cwd)
            scope_check.POST_APPROVED.clear()
            scope_check.POST_APPROVED.update(old_map)
        self.assertEqual(code, 0)
        self.assertTrue(any("사후 승인" in n for n in scope_check.NOTES))

    # 15. 여러 커밋을 한 번에 점검
    def test_multiple_commits_one_failure(self):
        self.repo.write("projects/coin/status.md", "> 요약: a\n")
        self.repo.commit("coin: a")
        self.repo.write("AGENTS.md", "# 규칙 위반\n")
        self.repo.commit("coin: b")
        out = self.assertFail(expect=("위반 1건",))
        self.assertIn("커밋 2건", out)

    # 16. --single 동작
    def test_single_commit_mode(self):
        self.repo.write("projects/coin/status.md", "> 요약: single\n")
        head = self.repo.commit("coin: single")
        proc = subprocess.run(
            (sys.executable, SCRIPT, "--single", head),
            cwd=self.repo.path,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)


    # 13-5j. 숫자가 ID 중간에만 있는 절 제목(e_daily_repro_b1)도 절로 인식한다(D-0071)
    def test_project_prereg_id_without_digit_run_is_recognized(self):
        prereg = (
            "# astro 사전등록\n\n## 목차\n\n- e_daily_repro_b1\n\n"
            "## e_daily_repro_b1 — 일 단위 후보 50건 재현 배치\n\n### 1. 가설\n\n- A\n\n"
            "### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        )
        self.repo.write("projects/astro/prereg.md", prereg)
        self.repo.commit("astro-bot: e_daily_repro_b1 사전등록")
        self.repo.write("projects/astro/experiments/e_daily_repro_b1/results.md", "# 결과\n")
        self.repo.commit("astro-bot: e_daily_repro_b1 결과")
        self.assertPass()

    # 13-5k. 사전등록 절 ID만 고친 커밋은 삭제가 아니라 ID 정정 NOTE로 통과한다(D-0071)
    def test_project_prereg_section_id_rename_passes_with_note(self):
        prereg = (
            "# astro 사전등록\n\n## e_daily_repro_b1 — 일 단위 배치\n\n### 1. 가설\n\n- A\n\n"
            "### 8. 실행 기록 칸\n\n- 사전등록 커밋:\n"
        )
        self.repo.write("projects/astro/prereg.md", prereg)
        self.repo.commit("astro-bot: 배치 사전등록")
        self.repo.write(
            "projects/astro/prereg.md", prereg.replace("e_daily_repro_b1", "e337_daily_repro_b1")
        )
        self.repo.commit("astro-bot: ID 정정")
        out = self.assertPass()
        self.assertIn("ID 정정", out)

    # 13-5l. 실험 ID로 인식하지 못한 '## ' 제목은 NOTE로 남긴다(D-0071)
    def test_project_prereg_unrecognized_heading_gets_note(self):
        prereg = "# quant 사전등록\n\n## 목차\n\n- q008\n\n## q008 — 실험 8\n\n### 1. 가설\n\n- A\n"
        self.repo.write("projects/quant/prereg.md", prereg)
        self.repo.commit("quant-bot: q008 사전등록")
        self.repo.append("projects/quant/prereg.md", "\n## 배치 계획\n\n- 나중에\n")
        self.repo.commit("quant-bot: 배치 계획 추가")
        out = self.assertPass()
        self.assertIn("인식하지 못한", out)

    # 17. 규칙 시행 전 커밋은 위반으로 세지 않는다(D-0072)
    def test_rule_not_yet_in_checker_is_note_only(self):
        script = _read(SCRIPT)
        old = script.replace("규칙 7", "규칙 일곱")
        self.assertNotEqual(old, script)
        self.repo.write(".github/scripts/scope_check.py", old)
        self.repo.commit("finance-lab-manager: 규칙 7 이전 점검기 [approved]")
        self.repo.write("projects/quant/tools/helper.py", "X = 1\n")
        self.repo.commit("quant-bot: 규칙 7 이전에 만든 도구")
        code, out = self.repo.check()
        self.assertEqual(code, 0, out)
        self.assertIn("규칙 7 시행 전", out)

    # 17-1. 규칙이 점검기에 다시 들어온 뒤의 같은 위반은 그대로 실패한다
    def test_rule_back_in_checker_fails_again(self):
        script = _read(SCRIPT)
        self.repo.write(".github/scripts/scope_check.py", script.replace("규칙 7", "규칙 일곱"))
        self.repo.commit("finance-lab-manager: 규칙 7 이전 점검기 [approved]")
        self.repo.write(".github/scripts/scope_check.py", script)
        self.repo.commit("finance-lab-manager: 규칙 7 복구 [approved]")
        self.repo.write("projects/quant/tools/helper.py", "X = 1\n")
        self.repo.commit("quant-bot: 규칙 7 복구 뒤 도구")
        self.assertFail(expect=("규칙 7",))

    # 18. 자리 위반은 경로가 HEAD에 없으면 정정 완료 NOTE로 통과한다(D-0072)
    def test_move_resolved_placement_violation_passes(self):
        self.repo.write("log/rakazo/2026-11-16-note.md", "# 남의 폴더에 쓴 글\n")
        self.repo.commit("quant-bot: 남의 로그 폴더에 씀")
        self.repo.remove("log/rakazo/2026-11-16-note.md")
        self.repo.write("log/quant-bot/2026-11-16-note.md", "# 남의 폴더에 쓴 글\n")
        self.repo.commit("quant-bot: 제 폴더로 옮김")
        out = self.assertPass()
        self.assertIn("정정 완료", out)

    # 18-1. 옮기지 않았으면 같은 자리 위반은 실패한다
    def test_unmoved_placement_violation_fails(self):
        self.repo.write("log/rakazo/2026-11-16-note.md", "# 남의 폴더에 쓴 글\n")
        self.repo.commit("quant-bot: 남의 로그 폴더에 씀")
        self.assertFail(expect=("규칙 1",))

    # 19. 빈 줄만 바뀌는 append는 통과한다(D-0073)
    def test_blank_line_churn_passes(self):
        self.repo.write("projects/coin/ledger.md", "| id | 판정 |\n|---|---|\n\n")
        self.repo.commit("coin: 원장 서식")
        self.repo.write("projects/coin/ledger.md", "| id | 판정 |\n|---|---|\n| e001 | 미확정 |\n")
        self.repo.commit("coin: e001 원장 추가")
        self.assertPass()

    # 19-1. 머리말 updated 줄 갱신은 통과한다(D-0073)
    def test_front_matter_update_passes(self):
        body = "| id | 판정 |\n|---|---|\n"
        self.repo.write(
            "projects/coin/ledger.md", "---\nstatus: active\nupdated: 2026-11-12\n---\n" + body
        )
        self.repo.commit("coin: 원장 머리말")
        self.repo.write(
            "projects/coin/ledger.md", "---\nstatus: active\nupdated: 2026-11-13\n---\n" + body
        )
        self.repo.commit("coin: 원장 날짜 갱신")
        self.assertPass()

    # 19-2. 빈 줄을 봐주기로 해도 내용 줄을 지우면 실패한다
    def test_removing_content_line_among_blank_lines_fails(self):
        self.repo.write(
            "projects/coin/ledger.md",
            "| id | 판정 |\n|---|---|\n| e001 | 미확정 |\n\n| e002 | WATCH |\n",
        )
        self.repo.commit("coin: 원장 두 줄")
        self.repo.write(
            "projects/coin/ledger.md", "| id | 판정 |\n|---|---|\n\n| e002 | WATCH |\n"
        )
        self.repo.commit("coin: 원장 한 줄 삭제")
        self.assertFail(expect=("규칙 3",))

    # 20. 닫은 기록은 실패가 아니라 NOTE로 남는다(D-0073)
    def test_closed_record_is_noted_not_failed(self):
        path = "exchange/requests/system-manager/20261111-0250-scope-check.md"
        self.repo.write(path, "# 요청 수정\n")
        sha = self.repo.commit("system-manager: 요청 고침")
        code, out = _run_main_in_process(
            self.repo.path,
            ["--range", self.repo.base + ".." + sha],
            {(sha[:8], path, "2"): "테스트로 닫은 기록"},
        )
        self.assertEqual(code, 0, out)
        self.assertIn("기록으로 닫음", out)
        self.assertIn("테스트로 닫은 기록", out)
        self.assertNotIn("FAIL " + sha[:8], out)

    # 20-1. 같은 커밋이라도 다른 경로는 닫히지 않는다
    def test_closed_record_covers_only_its_path(self):
        path = "exchange/requests/system-manager/20261111-0250-scope-check.md"
        self.repo.write(path, "# 요청 수정\n")
        sha = self.repo.commit("system-manager: 요청 고침")
        code, out = _run_main_in_process(
            self.repo.path,
            ["--range", self.repo.base + ".." + sha],
            {(sha[:8], "exchange/requests/system-manager/20261111-0250-other.md", "2"): "다른 파일"},
        )
        self.assertEqual(code, 1, out)
        self.assertIn("규칙 2", out)

    # 20-2. 같은 경로라도 다른 규칙은 닫히지 않는다
    def test_closed_record_covers_only_its_rule(self):
        path = "exchange/requests/system-manager/20261111-0250-scope-check.md"
        self.repo.write(path, "# 요청 수정\n")
        sha = self.repo.commit("system-manager: 요청 고침")
        code, out = _run_main_in_process(
            self.repo.path,
            ["--range", self.repo.base + ".." + sha],
            {(sha[:8], path, "3"): "다른 규칙"},
        )
        self.assertEqual(code, 1, out)
        self.assertIn("규칙 2", out)

    # 20-3. 실제 목록의 키는 커밋 8자리·경로·규칙 하나로 정확히 적혀 있다
    def test_closed_registry_entries_are_exact(self):
        module = _load_module()
        self.assertTrue(module.CLOSED, "닫은 기록이 하나도 없다")
        for (sha, path, rule), reason in module.CLOSED.items():
            self.assertRegex(sha, r"^[0-9a-f]{8}$")
            self.assertNotIn("*", path)
            # 머리말 위반(규칙 0)은 파일 경로가 없어 점검기가 "(머리말)"로 적는다.
            if path == "(머리말)":
                self.assertEqual(rule, "0", sha + " " + path)
            else:
                self.assertTrue(path.startswith((".github/", "data/", "exchange/", "log/", "projects/")))
            self.assertIn(rule, "01234567")
            self.assertTrue(reason.strip(), sha + " " + path)


def _load_module(closed=None):
    """점검기를 같은 프로세스에 불러온다. CLOSED를 바꿔 끼울 때만 쓴다."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("scope_check_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if closed is not None:
        module.CLOSED = dict(closed)
    return module


def _run_main_in_process(repo_path, argv, closed):
    import contextlib
    import io

    module = _load_module(closed)
    buf = io.StringIO()
    cwd = os.getcwd()
    os.chdir(repo_path)
    try:
        with contextlib.redirect_stdout(buf):
            code = module.main(argv)
    finally:
        os.chdir(cwd)
    return code, buf.getvalue()


class EmptyRangeTest(unittest.TestCase):
    def test_empty_range_passes(self):
        repo = TempRepo()
        try:
            head = repo.head()
            code, out = repo.check(base=head, head=head)
            self.assertEqual(code, 0, out)
            self.assertIn("커밋 0건", out)
        finally:
            repo.cleanup()


class ClosedAuditTest(unittest.TestCase):
    """실제 저장소 이력에서 닫은 기록이 아직 그 위반인지 확인한다(D-0073).

    다른 테스트는 임시 저장소를 쓰므로 닫은 목록의 커밋이 없다. 이 테스트만 실제
    이력을 본다. 얕은 클론이나 이력이 다른 클론에서는 건너뛴다.
    """

    @classmethod
    def setUpClass(cls):
        import json

        module = _load_module()
        missing = []
        for sha, _path, _rule in module.CLOSED:
            proc = subprocess.run(
                ("git", "cat-file", "-e", sha + "^{commit}"),
                cwd=REPO_ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if proc.returncode != 0:
                missing.append(sha)
        if missing:
            raise unittest.SkipTest("닫은 기록의 커밋이 이 클론에 없다: " + ", ".join(missing[:3]))

    def test_closed_records_still_reproduce(self):
        proc = subprocess.run(
            (sys.executable, SCRIPT, "--audit-closed"),
            cwd=REPO_ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("어긋남 0건", proc.stdout)
        self.assertNotIn("STALE", proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
