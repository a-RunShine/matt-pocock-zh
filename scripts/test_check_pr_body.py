#!/usr/bin/env python3
"""check_pr_body.py 的最小自测，只依赖标准库。"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "check_pr_body.py"
sys.path.insert(0, str(HERE))

from check_pr_body import check_pr_body  # noqa: E402

VALID = """## Summary

给本仓库加 PR 正文模板检查。

## Evidence

- **Before:** PR 正文没有自动检查。
  **After:** `python3 scripts/check_pr_body.py` 通过。

## Merge Danger

**Door:** two-way

**Blast Radius:** single-module
"""


def run_script(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
    )


class CheckPrBodyTest(unittest.TestCase):
    def test_valid_body_passes_cli(self) -> None:
        self.assertEqual(check_pr_body(VALID)[0], [])
        res = run_script(stdin=VALID)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("检查通过", res.stdout)

    def test_valid_body_from_file(self) -> None:
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fh:
            fh.write(VALID)
            path = fh.name
        try:
            res = run_script(path)
            self.assertEqual(res.returncode, 0, res.stderr)
        finally:
            Path(path).unlink(missing_ok=True)

    def test_missing_section_fails_and_names_it(self) -> None:
        body = VALID.replace(
            "## Evidence\n\n- **Before:** PR 正文没有自动检查。\n  **After:** `python3 scripts/check_pr_body.py` 通过。\n\n",
            "",
        )
        issues, _ = check_pr_body(body)
        self.assertTrue(any("缺少标题 ## Evidence" in i for i in issues), issues)
        res = run_script(stdin=body)
        self.assertEqual(res.returncode, 1)
        self.assertIn("缺少标题 ## Evidence", res.stderr)

    def test_wrong_order_fails(self) -> None:
        body = (
            "## Evidence\n\n有证据。\n\n"
            "## Summary\n\n有总结。\n\n"
            "## Merge Danger\n\n**Door:** two-way\n\n**Blast Radius:** single-module\n"
        )
        issues, _ = check_pr_body(body)
        self.assertTrue(any("标题顺序错误" in i for i in issues), issues)
        res = run_script(stdin=body)
        self.assertEqual(res.returncode, 1)
        self.assertIn("标题顺序错误", res.stderr)

    def test_empty_section_fails(self) -> None:
        body = VALID.replace("给本仓库加 PR 正文模板检查。", "<!-- 占位 -->")
        issues, _ = check_pr_body(body)
        self.assertTrue(any("段落 ## Summary 为空" in i for i in issues), issues)
        res = run_script(stdin=body)
        self.assertEqual(res.returncode, 1)

    def test_merge_danger_missing_door_and_blast_radius(self) -> None:
        body = VALID.replace("**Door:** two-way\n\n**Blast Radius:** single-module\n", "影响很小。\n")
        issues, _ = check_pr_body(body)
        self.assertTrue(any("缺少字段 **Door:**" in i for i in issues), issues)
        self.assertTrue(any("缺少字段 **Blast Radius:**" in i for i in issues), issues)

    def test_placeholder_values_fail(self) -> None:
        body = VALID.replace("**Door:** two-way", "**Door:** <one-way or two-way>")
        issues, _ = check_pr_body(body)
        self.assertTrue(any("**Door:** 需要写具体取值" in i for i in issues), issues)

    def test_headings_inside_code_fence_ignored(self) -> None:
        body = VALID.replace("**Blast Radius:** single-module", "```markdown\n## Summary\n```\n\n**Blast Radius:** single-module")
        issues, _ = check_pr_body(body)
        self.assertEqual(issues, [], issues)

    def test_empty_stdin_fails_without_crash(self) -> None:
        issues, _ = check_pr_body("")
        self.assertEqual(len(issues), 3)
        self.assertTrue(all("缺少标题" in i for i in issues), issues)
        res = run_script(stdin="")
        self.assertEqual(res.returncode, 1)
        self.assertIn("缺少标题 ## Summary", res.stderr)

    def test_missing_file_exits_2(self) -> None:
        res = run_script("/nonexistent/pr-body.md")
        self.assertEqual(res.returncode, 2)
        self.assertIn("读取 PR 正文失败", res.stderr)

    def test_help_exits_0(self) -> None:
        res = run_script("--help")
        self.assertEqual(res.returncode, 0)
        self.assertIn("check_pr_body.py", res.stdout)


if __name__ == "__main__":
    unittest.main()
