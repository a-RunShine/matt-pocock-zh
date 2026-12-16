# 提交前自动校验

这个仓库自带 `.githooks/pre-commit` 提交前守卫：启用后每次 `git commit` 都会在仓库根目录运行 `python scripts/verify_zh.py`，译本有任何机械合规失败时拒绝提交，全部通过时放行。它把“先跑校验再提交”的维护约定落到 git 钩子上。

## Sub-features

- `hook-block-bad-commit` 存在译本缺陷时 `git commit` 失败，提交数不增加。
- `hook-allow-good-commit` 删除缺陷后同一个 `git commit` 成功，提交数加一。
- `hook-config-local` 只在当前仓库通过 `git config core.hooksPath .githooks` 启用，不改全局配置。

## How to get to it (user POV)

- 克隆仓库后在本机执行一次 `git config core.hooksPath .githooks`。
- 之后在仓库里正常运行 `git commit`，钩子自动执行校验。
- 也可以直接查看 `.githooks/pre-commit` 内容，或在排查时手动运行 `sh .githooks/pre-commit`。

## Driving it with verify-zh

Preconditions:

- 已按技能 Launch 完成 `"$CONTROL" python`、`isolate`；新 shell 先执行 `. "${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}/current-run.env"` 加载 `CONTROL`、`PY`、`RUN_DIR`、`EVIDENCE_DIR`，再 `cd "$RUN_DIR/instance"` 进入副本（副本不含 `.git`）。
- `"$CONTROL" doctor "$RUN_DIR/instance"` 通过（含 `.verify-zh-run` 运行归属检查），`$EVIDENCE_DIR` 已创建。
- 钩子内部固定调用 `python scripts/verify_zh.py`，因此要先把带 PyYAML 的 `$PY` 暴露成 `python`：执行 `mkdir -p "$RUN_DIR/bin"`、`printf '#!/usr/bin/env bash\nexec "%s" "$@"\n' "$PY" > "$RUN_DIR/bin/python"`、`chmod +x "$RUN_DIR/bin/python"` 与 `export PATH="$RUN_DIR/bin:$PATH"`，然后确认 `python -c 'import yaml'` 退出 0。必须用包装脚本，直接用 `ln -sf "$PY"` 软链会丢掉 venv 的 PyYAML 路径。

- **初始化临时仓库并启用钩子。** 在副本里执行 `git init -q && git config user.name verify-zh && git config user.email verify-zh@example.invalid && git config core.hooksPath .githooks && git add README.md`。确认 `git config core.hooksPath` 输出 `.githooks`，且没有全局配置被改动。
- **缺陷提交被拦截。** 注入脚手架缺陷 `: > "中文版本/misc/__verify_fault__.md"`，再执行 `git commit -m "verify: should be blocked" > "$EVIDENCE_DIR/hook-blocked.txt" 2>&1; echo "exit=$?" >> "$EVIDENCE_DIR/hook-blocked.txt"`。证据应含校验输出的 `FAIL  misc: en=10 zh=11 missing=0 extra=1`、`结果：1 项失败` 与 `exit=1`；同时执行 `{ git rev-list --count HEAD 2>/dev/null || echo 0; } > "$EVIDENCE_DIR/hook-count-before.txt"` 确认仍无提交（计数应为 0）。
- **删除缺陷后放行。** 执行 `rm "中文版本/misc/__verify_fault__.md"`，再执行 `git commit -m "verify: clean baseline" > "$EVIDENCE_DIR/hook-allowed.txt" 2>&1; echo "exit=$?" >> "$EVIDENCE_DIR/hook-allowed.txt"`。证据应含 `结果：全部通过` 与 `exit=0`；执行 `git log --oneline -1 > "$EVIDENCE_DIR/hook-last-commit.txt"` 与 `git rev-list --count HEAD > "$EVIDENCE_DIR/hook-count-after.txt"`，确认新提交存在且提交数从拦截后的 0 变为 1。
- **证明钩子真的在跑。** 对比拦截和放行两份输出都来自 `scripts/verify_zh.py` 的 `== 文件树对齐 ==` 节；仅凭提交成功不足以证明钩子生效。

## Gotchas

- `.githooks/pre-commit` 必须是可执行文件（仓库里应为 `100755`）；如果 checkout 后变成 `100644`，git 会提示 `hint: The '.githooks/pre-commit' hook was ignored because it's not set as executable.` 并直接放行提交。先运行 `"$CONTROL" doctor "$RUN_DIR/instance"` 看这一项，必要时在仓库或副本执行 `chmod +x .githooks/pre-commit` 并重新 `isolate`。
- 若默认 `python` 缺 PyYAML，不把带 PyYAML 的解释器放到 `PATH` 最前，钩子里的 `python scripts/verify_zh.py` 会以 `ModuleNotFoundError` 失败，看起来像拦截缺陷，实际是环境问题。
- `isolate` 出来的副本特意去掉了 `.git`；不先 `git init` 直接 `git commit` 会报“not a git repository”，这不是钩子的行为。
- 第一次提交如果不先 `git add README.md`，`git commit` 会因没有暂存内容而不触发最终提交失败，不能证明钩子生效；先暂存一个干净文件。
- 不要为了驱动钩子在真实工作区或主工作区执行 `git config core.hooksPath` 或提交；本机 git 配置 `core.hooksPath` 是每台机器单独设置的，验证只应改副本内的仓库配置。
- 先用 `git config core.hooksPath` 检查当前仓库是否已启用钩子；若未设置，直接在当前仓库提交不会自动触发钩子。无论真实仓库是否已启用，验证都只在一次性副本里显式设置并保持副本内配置，不改真实工作区的 git 配置。
