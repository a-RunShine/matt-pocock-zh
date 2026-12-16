# 校验译本合规

`scripts/verify_zh.py` 让维护者一条命令检查中文译本与英文上游是否逐文件对齐、frontmatter 和协议字符串是否被误译、README 规模数字是否过期、文档是否有死链、三个 shell 模板语法是否通过。全部通过时退出 0；任何一项失败会打印 `FAIL` 行并以非零退出。

## Sub-features

- `verify-pass` 在干净仓库副本上运行并打印九个检查小节（文件树对齐、frontmatter、`agents/openai.yaml`、禁用旧术语、协议字符串、in-progress beta 提示、文档链接、README 规模数字、脚本语法）的 `PASS` 行与 `结果：全部通过`。
- `verify-tree-fail` 中文版本桶多出文件时报告文件树不对齐并退出 1。
- `verify-readonly` 运行前后副本文件路径与内容 SHA-256 摘要均不发生变化。

## How to get to it (user POV)

- 在仓库根目录运行 `python scripts/verify_zh.py`。
- 在 README 的“译文怎么保证没跑偏”一节也有同样命令。
- 提交时由 `.githooks/pre-commit` 自动调用同一脚本（见 [提交前自动校验](./pre-commit-hook.md)）。

## Driving it with verify-zh

Preconditions:

- 已按技能 Launch 完成 `"$CONTROL" python`、`isolate`；新 shell 先执行 `. "${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}/current-run.env"` 加载 `CONTROL`、`PY`、`RUN_DIR`、`EVIDENCE_DIR`，再 `cd "$RUN_DIR/instance"` 进入副本。
- `"$CONTROL" doctor "$RUN_DIR/instance"` 通过（含 `.verify-zh-run` 运行归属检查），`$EVIDENCE_DIR` 已创建。
- 未在副本里留下 `__verify_fault__` 脚手架文件。

- **干净通过。** 运行校验并记录退出码。执行 `{ echo "$ $PY scripts/verify_zh.py"; "$PY" scripts/verify_zh.py; echo "exit=$?"; } > "$EVIDENCE_DIR/verify-pass.txt" 2>&1`。证据里应出现 `PASS  misc: 10 个文件一一对应`、`PASS  规模表一致（99 skill / 778 文件）`、`结果：全部通过` 与 `exit=0`。
- **只读确认。** 记录运行前副本全部文件（除 `.git`）的 SHA-256 摘要清单，再运行一次校验后重新生成并比较。执行 `find . -type f -not -path './.git/*' -print0 | sort -z | xargs -0 shasum -a 256 > "$EVIDENCE_DIR/verify-before-hashes.txt"`；运行一次校验（例如 `{ echo "$ $PY scripts/verify_zh.py # readonly rerun"; "$PY" scripts/verify_zh.py; echo "exit=$?"; } > "$EVIDENCE_DIR/verify-pass-readonly.txt" 2>&1`）；再执行 `find . -type f -not -path './.git/*' -print0 | sort -z | xargs -0 shasum -a 256 > "$EVIDENCE_DIR/verify-after-hashes.txt"` 与 `diff -u "$EVIDENCE_DIR/verify-before-hashes.txt" "$EVIDENCE_DIR/verify-after-hashes.txt" > "$EVIDENCE_DIR/verify-readonly-diff.txt"`。`verify-readonly-diff.txt` 应无输出且 `diff` 退出 0。
- **文件树失败。** 在副本的中文版本桶注入多余的脚手架文件。执行 `: > "中文版本/misc/__verify_fault__.md"` 后再跑 `{ echo "$ $PY scripts/verify_zh.py # after fault"; "$PY" scripts/verify_zh.py; echo "exit=$?"; } > "$EVIDENCE_DIR/verify-fail.txt" 2>&1`。证据应包含 `FAIL  misc: en=10 zh=11 missing=0 extra=1`、`extra:   misc/__verify_fault__.md`、`结果：1 项失败` 与 `exit=1`。
- **删除脚手架。** 执行 `rm "中文版本/misc/__verify_fault__.md"`，确认失败输出留在 `$EVIDENCE_DIR/verify-fail.txt` 且不再影响后续功能。

## Gotchas

- 若默认 `python` / `python3` 缺 PyYAML，直接跑会报 `ModuleNotFoundError: No module named 'yaml'` 并退出 1；必须先按 Launch 用 `"$CONTROL" python` 准备环境，不要把它误判成译本缺陷。
- 文件树失败样例用 `: >` 创建空文件即可；不要改 `中文版本` 里已有译文来制造失败，删除不干净会污染后续校验。
- 死链检查跳过 `docs/reports/` 中带日期的历史报告；不要把这些历史引述当成需要修的链接，也不要因此放宽脚本。
- README 规模数字来自 `find`/`rglob` 统计；如果在副本里新增或删除任何桶内文件后忘记删除，后续规模检查会跟着失败。
- 校验脚本是只读的，但副本里的临时文件是脚手架，必须在清理运行目录前自行删除或在证据里注明。
