#!/usr/bin/env python3
"""只读校验独立扩展技能，不改变上游镜像校验范围。"""
from pathlib import Path
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "扩展技能"
NAMES = {"design-principles", "project-goals", "empirical-research"}
SOURCE = "https://x.com/poteto/status/2137630422595231887"


def verify() -> int:
    errors = []
    expected = {f"{name}/SKILL.md" for name in NAMES}
    upstream_names = {p.parent.name for p in (ROOT / "中文版本").rglob("SKILL.md")}
    for name in sorted(NAMES & upstream_names):
        errors.append(f"{name}: 与上游 skill 重名")
    for language in ("英文版本", "中文版本"):
        folder = EXT / language
        actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
        if actual != expected:
            errors.append(f"{language}: missing={expected-actual}, extra={actual-expected}")
        for name in sorted(NAMES):
            skill = folder / name / "SKILL.md"
            if not skill.is_file():
                continue
            content = skill.read_text(encoding="utf-8")
            frontmatter = re.match(r"^---\n(.*?)\n---\n", content, re.S)
            try:
                data = yaml.safe_load(frontmatter.group(1)) if frontmatter else None
            except yaml.YAMLError:
                data = None
            if not isinstance(data, dict) or set(data) != {"name", "description"} or data["name"] != name or not isinstance(data["description"], str) or not data["description"].strip():
                errors.append(f"{skill.relative_to(ROOT)}: frontmatter 无效")
            marker = "not the author's original skill" if language == "英文版本" else "并非作者原版 skill"
            if SOURCE not in content or marker not in content:
                errors.append(f"{skill.relative_to(ROOT)}: 缺少独立实现来源声明")
            if not errors:
                print(f"PASS  {language}/{name}")
    readme = (EXT / "README.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", readme):
        if not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) and not (EXT / target).exists():
            errors.append(f"README 死链: {target}")
    for error in errors:
        print(f"FAIL  {error}")
    if not errors:
        print("结果：3 项扩展、6 份 SKILL.md 全部通过")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(verify())
