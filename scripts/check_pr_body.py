#!/usr/bin/env python3
"""只读校验 PR 正文是否符合本仓库的三段模板。

模板见 中文版本/engineering/pr/SKILL.md（与 英文版本/engineering/pr/SKILL.md 对应）：
## Summary、## Evidence、## Merge Danger 按顺序出现且每段非空；
## Merge Danger 里必须有带实质内容的 **Door:** 与 **Blast Radius:**。

用法：python3 scripts/check_pr_body.py [正文文件]
  不带参数时从 stdin 读取；--help 打印帮助并退出 0。

退出码:
  0  符合模板
  1  缺少标题、顺序错误、段落为空或 Merge Danger 缺少字段
  2  用法错误或读取输入失败
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ("Summary", "Evidence", "Merge Danger")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
H2 = re.compile(r"^##\s+(.*?)\s*$")
DOOR = re.compile(r"\*\*Door:\*\*[ \t]*(.*)$", re.M)
BLAST_RADIUS = re.compile(r"\*\*Blast Radius:\*\*[ \t]*(.*)$", re.M)
PLACEHOLDER = re.compile(r"^<[^>]*>$")
TEMPLATE_REF = "中文版本/engineering/pr/SKILL.md"


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--[\s\S]*?-->", "", text)


def has_substantive_value(value: str) -> bool:
    value = value.strip()
    return bool(value) and not PLACEHOLDER.match(value)


def has_substantive_content(lines: list[str]) -> bool:
    return bool(strip_html_comments("\n".join(lines)).strip())


def collect_headings(lines: list[str]) -> list[dict]:
    headings: list[dict] = []
    fence: str | None = None
    for i, line in enumerate(lines):
        f = FENCE.match(line)
        if f:
            marker = f.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        m = H2.match(line)
        if m:
            text = re.sub(r"\s+#+\s*$", "", m.group(1)).strip()
            headings.append({"text": text, "line": i + 1, "index": i})
    return headings


def check_pr_body(body: str) -> tuple[list[str], list[dict]]:
    text = str(body or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    headings = collect_headings(lines)
    issues: list[str] = []

    by_name: dict[str, dict] = {}
    for name in REQUIRED_SECTIONS:
        found = [h for h in headings if h["text"] == name]
        if not found:
            others = [f"## {h['text']}" for h in headings if h["text"] not in REQUIRED_SECTIONS]
            hint = f"（发现非模板标题：{'、'.join(others)}）" if others else ""
            issues.append(f"缺少标题 ## {name}{hint}")
        else:
            by_name[name] = found[0]

    present = [name for name in REQUIRED_SECTIONS if name in by_name]
    actual_order = [h["text"] for h in sorted((by_name[n] for n in present), key=lambda h: h["index"])]
    if actual_order != present:
        expected = " → ".join(f"## {n}" for n in REQUIRED_SECTIONS)
        actual = " → ".join(f"## {n}" for n in actual_order)
        issues.append(f"标题顺序错误：应为 {expected}，实际为 {actual}")

    section_lines: dict[str, list[str]] = {}
    for name in present:
        heading = by_name[name]
        following = [h for h in headings if h["index"] > heading["index"]]
        end = following[0]["index"] if following else len(lines)
        section_lines[name] = lines[heading["index"] + 1 : end]
        if not has_substantive_content(section_lines[name]):
            issues.append(f"段落 ## {name} 为空，需写实质内容")

    if "Merge Danger" in section_lines:
        merge_text = "\n".join(section_lines["Merge Danger"])
        for label, pattern in (("**Door:**", DOOR), ("**Blast Radius:**", BLAST_RADIUS)):
            m = pattern.search(merge_text)
            if not m:
                issues.append(f"段落 ## Merge Danger 缺少字段 {label}")
            elif not has_substantive_value(m.group(1)):
                issues.append(f"段落 ## Merge Danger 的 {label} 需要写具体取值（不能为空或占位符）")

    return issues, headings


def usage() -> str:
    return f"""用法: python3 scripts/check_pr_body.py [正文文件]

校验 PR 正文模板：{'、'.join(f'## {n}' for n in REQUIRED_SECTIONS)} 按顺序出现且非空，
且 ## Merge Danger 含 **Door:** 与 **Blast Radius:** 的具体取值。
模板见 {TEMPLATE_REF}。
不带正文文件时从 stdin 读取；--help 打印本帮助并退出 0。

退出码:
  0  符合模板
  1  缺少标题、顺序错误、段落为空或 Merge Danger 缺少字段
  2  用法错误或读取输入失败
"""


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("--help", "-h"):
        sys.stdout.write(usage())
        return 0

    if len(argv) > 1:
        sys.stderr.write("错误：只接受一个正文文件参数。\n" + usage())
        return 2

    try:
        if len(argv) == 1:
            body = Path(argv[0]).read_text(encoding="utf-8")
        else:
            body = sys.stdin.read()
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write(f"错误：读取 PR 正文失败：{exc}\n")
        return 2

    issues, _ = check_pr_body(body)
    if issues:
        for issue in issues:
            sys.stderr.write(f"错误：{issue}\n")
        sys.stderr.write(f"PR 正文模板检查未通过（共 {len(issues)} 项），模板见 {TEMPLATE_REF}。\n")
        return 1

    sys.stdout.write(
        "PR 正文模板检查通过：## Summary / ## Evidence / ## Merge Danger 齐全、顺序正确、非空，"
        "且 Merge Danger 含 **Door:** 与 **Blast Radius:**。\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
