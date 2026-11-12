#!/usr/bin/env python3
"""check_pass_watch.py 테스트. 임시 폴더·임시 git 저장소에 만든 사본으로 통과·실패를 확인한다.

    python3 -m unittest discover -s protocol -p 'test_*.py' -v
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_pass_watch.py")
REPO = os.path.dirname(HERE)
SHA = "25fcbdfdbf5f5869034da7e771353450f403cd1f"
LINK = "[실험 폴더](https://github.com/zzeroJJ/ai-memory/tree/%s/projects/astro/experiments/%%s/)" % SHA

GOOD = """# PASS·WATCH 후보 — astro

> 요약: 후보 3건 = 현재 후보 2건(PASS 1, WATCH(강) 1) + 기록용 구엔진 1건(구엔진 WATCH 1). 전부 `이관(재검증 전)`.
> 등급 기준: [protocol/grading.md](../../protocol/grading.md)
> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관.
> 갱신: 2026-11-12

살아남은 PASS·WATCH 후보만 적는다. 철회·강등은 줄을 지우지 않고 이유를 남긴다.

## 목차

1. [현재 후보](#1-현재-후보)
2. [철회와 강등](#2-철회와-강등)
3. [기록용 후보](#3-기록용-후보)
4. [판단이 갈린 항목](#4-판단이-갈린-항목)
5. [범위 밖](#5-범위-밖)

## 1. 현재 후보

한 단락.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e61 | WATCH(강) · 이관(재검증 전) | 월중 날짜 수익 | __L61__ |
| e334 | PASS · 이관(재검증 전) | 교차자산 휴장 전일 | __L334__ |

합계 2 = PASS 1(e334) + WATCH(강) 1.

## 2. 철회와 강등

한 단락.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e114 | 무효 · 이관(재검증 전) | 각도 계산 오류 | __L114__ |

합계 1 = 무효 1.

## 3. 기록용 후보

한 단락.

| id | 등급 | 한 줄 요지 | 근거 |
|---|---|---|---|
| e53 | 구엔진 WATCH · 이관(재검증 전) | 해외 지역 | __L53__ |

합계 1 = 구엔진 WATCH 1.

## 4. 판단이 갈린 항목

없음.

## 5. 범위 밖

없음.
"""


def good_text():
    out = GOOD
    for key in ("61", "334", "114", "53"):
        out = out.replace("__L%s__" % key, LINK % ("e%s_x" % key))
    return out


def run(cwd, *args):
    proc = subprocess.run(
        (sys.executable, SCRIPT) + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    return proc.returncode, proc.stdout


class FileCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "projects/astro"))
        self.path = "projects/astro/pass-watch.md"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text):
        with open(os.path.join(self.root, self.path), "w", encoding="utf-8") as handle:
            handle.write(text)

    def verdict(self, text):
        self.write(text)
        return run(self.root, self.path)

    def assertBad(self, text, needle):
        code, out = self.verdict(text)
        self.assertEqual(code, 1, "통과하면 안 된다:\n" + out)
        self.assertIn(needle, out)

    def test_good_fixture_passes(self):
        code, out = self.verdict(good_text())
        self.assertEqual(code, 0, out)

    # 구조 점검(기존)
    def test_toc_line_removed(self):
        self.assertBad(good_text().replace("2. [철회와 강등](#2-철회와-강등)\n", ""), "목차")

    def test_section_renamed(self):
        self.assertBad(good_text().replace("## 3. 기록용 후보", "## 3. 기록"), "절 제목")

    def test_sum_line_removed(self):
        self.assertBad(good_text().replace("합계 1 = 무효 1.\n", ""), "합계")

    def test_evidence_cell_empty(self):
        self.assertBad(good_text().replace(LINK % "e61_x", ""), "빈 칸")

    # 내용 점검(D-0025)
    def test_grade_not_in_whitelist(self):
        self.assertBad(good_text().replace("| WATCH(강) · 이관", "| GOLD · 이관"), "등급 용어")

    def test_pass_row_without_mark(self):
        text = good_text().replace("| PASS · 이관(재검증 전) | 교차자산", "| PASS | 교차자산")
        self.assertBad(text, "PASS 행에")

    def test_pass_row_with_oos_mark_passes(self):
        text = good_text().replace("| PASS · 이관(재검증 전) | 교차자산", "| PASS · OOS 확인 | 교차자산")
        code, out = self.verdict(text)
        self.assertEqual(code, 0, out)

    def test_sum_number_differs_from_rows(self):
        self.assertBad(good_text().replace("합계 2 = ", "합계 99 = "), "표 행 수")

    def test_row_deleted_but_sum_kept(self):
        row = "| e61 | WATCH(강) · 이관(재검증 전) | 월중 날짜 수익 | %s |\n" % (LINK % "e61_x")
        self.assertBad(good_text().replace(row, ""), "표 행 수")

    def test_sum_category_differs(self):
        self.assertBad(good_text().replace("PASS 1(e334)", "PASS 2(e334)"), "PASS 2")

    def test_summary_count_differs(self):
        self.assertBad(good_text().replace("후보 3건", "후보 7건"), "요약 '후보 7건'")

    def test_summary_distribution_differs(self):
        self.assertBad(good_text().replace("(PASS 1, WATCH(강) 1)", "(PASS 4, WATCH(강) 1)"), "요약의 PASS")

    def test_summary_without_count(self):
        self.assertBad(good_text().replace("후보 3건 =", "여러 후보 ="), "후보 N건")

    def test_summary_none_but_rows_exist(self):
        self.assertBad(good_text().replace("후보 3건 = ", "후보 없음. "), "후보 없음")

    def test_link_not_pinned_commit(self):
        self.assertBad(good_text().replace(LINK % "e61_x", "[x](https://example.com/e61)"), "고정 커밋")

    def test_link_unpinned_branch(self):
        link = "[x](https://github.com/zzeroJJ/ai-memory/blob/main/projects/astro/PASS_WATCH.md)"
        self.assertBad(good_text().replace(LINK % "e61_x", link), "고정 커밋")

    def test_evidence_text_without_link(self):
        self.assertBad(good_text().replace(LINK % "e61_x", "원문 색인 참고"), "링크가 없다")

    def test_relative_link_to_missing_file(self):
        self.assertBad(good_text().replace(LINK % "e61_x", "[x](nofile.md)"), "파일이 없다")

    def test_relative_link_to_existing_file_passes(self):
        with open(os.path.join(self.root, "projects/astro/ok.md"), "w", encoding="utf-8") as handle:
            handle.write("x\n")
        code, out = self.verdict(good_text().replace(LINK % "e61_x", "[x](ok.md#L1)"))
        self.assertEqual(code, 0, out)

    def test_future_update_date(self):
        self.assertBad(good_text().replace("> 갱신: 2026-11-12", "> 갱신: 2099-01-01"), "미래")

    def test_origin_blank(self):
        self.assertBad(good_text().replace("> 원천: ai-memory `25fcbdf`(2026-11-11 스냅숏) 이관.", "> 원천:"), "원천")

    def test_duplicate_id_across_sections(self):
        self.assertBad(good_text().replace("| e114 |", "| e61 |"), "여러 절")

    def test_table_row_in_scope_out_section(self):
        extra = "\n| id | 등급 | 한 줄 요지 | 근거 |\n|---|---|---|---|\n| e999 | PASS · OOS | 몰래 | %s |\n" % (LINK % "e999")
        self.assertBad(good_text().replace("## 5. 범위 밖\n\n없음.\n", "## 5. 범위 밖\n" + extra), "표 행")

    def test_demotion_section_grade_without_mark(self):
        self.assertBad(good_text().replace("| 무효 · 이관", "| WATCH · 이관"), "철회·강등·무효·FAIL")

    def test_real_project_files_pass(self):
        code, out = run(REPO)
        self.assertEqual(code, 0, out)


class DiffCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.com")
        self.write(good_text())
        self.commit("astro: 기준선")
        self.base = self.git("rev-parse", "HEAD").strip()

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        proc = subprocess.run(("git",) + args, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def write(self, text):
        path = os.path.join(self.root, "projects/astro/pass-watch.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def diff(self):
        return run(self.root, "--diff", self.base + "..HEAD")

    def change(self, old, new, message):
        self.write(good_text().replace(old, new))
        self.commit(message)

    def test_research_bot_may_change_and_is_reported(self):
        self.change("월중 날짜 수익", "다른 요지", "astro: 요지 고침")
        code, out = self.diff()
        self.assertEqual(code, 0, out)
        self.assertIn("REPORT", out)
        self.assertIn("요지 변경", out)

    def test_yjk_summary_change_fails(self):
        self.change("월중 날짜 수익", "다른 요지", "yjk: 서식 정리 [approved]")
        code, out = self.diff()
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL", out)

    def test_manager_grade_change_fails(self):
        self.change("| e61 | WATCH(강) ·", "| e61 | WATCH ·", "finance-lab-manager: 등급 조정")
        code, out = self.diff()
        self.assertEqual(code, 1, out)
        self.assertIn("등급 변경", out)

    def test_row_deletion_by_non_research_fails(self):
        row = "| e53 | 구엔진 WATCH · 이관(재검증 전) | 해외 지역 | %s |\n" % (LINK % "e53_x")
        self.change(row, "", "grok-bot: 정리")
        code, out = self.diff()
        self.assertEqual(code, 1, out)
        self.assertIn("행 삭제", out)

    def test_format_only_change_passes_for_yjk(self):
        self.write(good_text().replace("## 5. 범위 밖\n\n없음.\n", "## 5. 범위 밖\n\n없음.\n\n"))
        self.commit("yjk: 줄 바꿈 정리 [approved]")
        code, out = self.diff()
        self.assertEqual(code, 0, out)
        self.assertIn("내용 변경 0건", out)

    def test_row_moved_between_sections_not_reported(self):
        # 같은 id의 등급·요지가 그대로면 절 이동은 내용 변경이 아니다
        text = good_text()
        row = "| e53 | 구엔진 WATCH · 이관(재검증 전) | 해외 지역 | %s |\n" % (LINK % "e53_x")
        moved = text.replace(row, "").replace("합계 1 = 구엔진 WATCH 1.", "없음.")
        moved = moved.replace("| id | 등급 | 한 줄 요지 | 근거 |\n|---|---|---|---|\n\n없음.", "없음.")
        self.write(moved.replace("| e114 |", row + "| e114 |", 1))
        self.commit("yjk: 절 이동 [approved]")
        code, out = self.diff()
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
