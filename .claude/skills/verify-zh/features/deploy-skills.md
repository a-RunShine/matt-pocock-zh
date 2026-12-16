# 检查并同步技能安装目录

`scripts/deploy_zh.py` 让维护者看到仓库里的 `中文版本/` 与本地安装目录之间的差异，并可选把有差异的文件同步过去。默认只读，只处理 `pstack/tdd` 与 `pstack/teach` 这两个重名特例（安装名 `pstack-tdd`、`pstack-teach`）；加 `--all` 才覆盖全部 99 个 skill；加 `--apply` 才复制文件，覆盖前先备份到安装目录旁的 `skills-backup-<时间戳>/`。

## Sub-features

- `deploy-check-empty` 空目标目录下默认检查报告缺 `pstack-tdd`、`pstack-teach` 并退出 1。
- `deploy-apply-create` `--apply` 在空目标下新建这两个 skill，并把 `SKILL.md` 的 `name:` 改成安装名。
- `deploy-check-clean` 同步完成后默认检查报告 0 需要同步、0 缺失并退出 0。
- `deploy-apply-drift` 安装副本被改脏后检查报告 `diff` 并退出 1，`--apply` 备份被覆盖文件并恢复一致。

## How to get to it (user POV)

- 运行 `python scripts/deploy_zh.py` 做只读检查。
- 运行 `python scripts/deploy_zh.py --apply` 同步重名特例（仅维护者真实使用；验证禁止直接运行，必须加 `--target "$RUN_DIR/..."` 并先通过 `"$CONTROL" check-target`）。
- 运行 `python scripts/deploy_zh.py --apply --all` 同步全部 99 个 skill（仅维护者真实使用；验证禁止直接运行，必须加 `--target "$RUN_DIR/..."` 并先通过 `"$CONTROL" check-target`）。
- 用 `--target <目录>` 指定安装目录；默认目标是 `~/.cc-switch/skills`，验证时必须改用 `$RUN_DIR` 下的临时目录并通过 `"$CONTROL" check-target "$TARGET" "$RUN_DIR"`。

## Driving it with verify-zh

Preconditions:

- 已按技能 Launch 完成 `"$CONTROL" python`、`isolate`；新 shell 先执行 `. "${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}/current-run.env"` 加载 `CONTROL`、`PY`、`RUN_DIR`、`EVIDENCE_DIR`、`TARGET`，再 `cd "$RUN_DIR/instance"` 进入副本。
- `"$CONTROL" doctor "$RUN_DIR/instance"` 通过（含 `.verify-zh-run` 运行归属检查），`$EVIDENCE_DIR` 已创建。
- Launch 已把 `TARGET` 设为 `$RUN_DIR/deploy-target`；不要把它改成真实 `~/.cc-switch/skills`，任何 `--apply` 前都必须先运行 `"$CONTROL" check-target "$TARGET" "$RUN_DIR"` 并把输出留在证据里。

- **校验目标隔离（首次 `--apply` 前）。** 执行 `{ echo "$ $CONTROL check-target \"$TARGET\" \"$RUN_DIR\""; "$CONTROL" check-target "$TARGET" "$RUN_DIR"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-target-guard.txt" 2>&1`。证据应含 `PASS  目标位于本次运行目录内：$RUN_DIR/deploy-target` 与 `exit=0`；若出现 `FAIL` 立即停止，不要执行任何 `--apply`。
- **空目标只读检查。** 不创建目标目录直接运行默认检查。执行 `{ echo "$ $PY scripts/deploy_zh.py --target $TARGET"; "$PY" scripts/deploy_zh.py --target "$TARGET"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-check-empty.txt" 2>&1`。证据含 `仓库 skill：2`、`安装目录缺失 skill：2`、两行 `missing-skill        pstack-tdd` / `pstack-teach` 与 `exit=1`；确认 `$TARGET` 仍不存在。
- **首次同步新建。** 执行 `{ echo "$ $PY scripts/deploy_zh.py --apply --target $TARGET"; "$PY" scripts/deploy_zh.py --apply --target "$TARGET"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-apply-create.txt" 2>&1`。证据含 `新建 2 个缺失 skill`、`无覆盖，未生成备份` 与 `exit=0`。
- **读回安装结果。** 查看安装副本的 `SKILL.md` 首部与文件对应关系。执行 `head -5 "$TARGET/pstack-tdd/SKILL.md" "$TARGET/pstack-teach/SKILL.md" > "$EVIDENCE_DIR/deploy-installed-names.txt"` 与 `{ diff -rq "$RUN_DIR/instance/中文版本/pstack/tdd" "$TARGET/pstack-tdd"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-installed-diff.txt" 2>&1`。首部应分别出现 `name: pstack-tdd` 与 `name: pstack-teach`；注意除 `SKILL.md` 的 `name:` 一行外，安装内容应与仓库副本一致（`diff -rq` 仅应报 `SKILL.md` 不同）。
- **同步后检查归零。** 再跑默认检查。执行 `{ echo "$ $PY scripts/deploy_zh.py --target $TARGET"; "$PY" scripts/deploy_zh.py --target "$TARGET"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-check-clean.txt" 2>&1`。证据含 `需要同步：0 个文件；安装目录缺失 skill：0` 与 `exit=0`。
- **制造漂移并检查。** 只改安装副本，追加一行脚手架标记。执行 `printf '\nverification drift\n' >> "$TARGET/pstack-tdd/SKILL.md"` 后运行 `{ echo "$ $PY scripts/deploy_zh.py --target $TARGET # after drift"; "$PY" scripts/deploy_zh.py --target "$TARGET"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-check-drift.txt" 2>&1`。证据含 `diff                 pstack-tdd/SKILL.md` 与 `exit=1`。
- **覆盖并验证备份。** 先再次执行 `{ echo "$ $CONTROL check-target \"$TARGET\" \"$RUN_DIR\""; "$CONTROL" check-target "$TARGET" "$RUN_DIR"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-target-guard-drift.txt" 2>&1`，确认仍为 `PASS` 与 `exit=0`；再执行 `{ echo "$ $PY scripts/deploy_zh.py --apply --target $TARGET # drift"; "$PY" scripts/deploy_zh.py --apply --target "$TARGET"; echo "exit=$?"; } > "$EVIDENCE_DIR/deploy-apply-drift.txt" 2>&1`。证据含 `已同步 1 个文件` 与 `备份目录：$RUN_DIR/skills-backup-`。选取本次最新备份目录并确认备份内容：执行 `BACKUP_DIR="$(ls -td "$RUN_DIR"/skills-backup-* | head -1)"`、`printf '%s\n' "$BACKUP_DIR/pstack-tdd/SKILL.md" > "$EVIDENCE_DIR/deploy-backup-path.txt"`、`test -f "$BACKUP_DIR/pstack-tdd/SKILL.md" && echo "backup exists" >> "$EVIDENCE_DIR/deploy-backup-path.txt"`，再执行 `{ grep -c 'verification drift' "$BACKUP_DIR/pstack-tdd/SKILL.md" || true; } > "$EVIDENCE_DIR/deploy-backup-content.txt"` 确认备份保存的是被覆盖的漂移内容（计数应为 1）；最后执行 `{ grep -c 'verification drift' "$TARGET/pstack-tdd/SKILL.md" || true; } > "$EVIDENCE_DIR/deploy-target-drift-count.txt"` 确认安装副本已无 `verification drift`（计数应为 0）。

## Gotchas

- 默认目标 `~/.cc-switch/skills` 是用户真实安装目录，可能包含真实 `pstack-tdd`、`pstack-teach` 等用户数据；验证绝对不能省略 `--target` 或把它指向真实目录，且任何 `--apply` 前都要先通过 `"$CONTROL" check-target "$TARGET" "$RUN_DIR"`。
- `deploy_zh.py` 默认只扫 `pstack/tdd` 和 `pstack/teach` 两个重名特例，目标里放其他 skill 不会被默认模式处理；要验证全部 99 个需额外加 `--all`，且不要在日常验证里随便跑全量 `--all --apply`。
- 同步后的 `SKILL.md` 与仓库原件只差 `name:` 一行（`pstack-tdd` / `pstack-teach`），直接整目录 `diff -r` 会报差异，这是预期行为。
- 漂移检查看安装副本字节是否等于脚本按上述规则算出的期望字节；改仓库副本也会造成同一方向的漂移，验证时应改安装副本或明确记录。
- `--apply` 遇到安装目录多出的文件只打印 `extra-in-installed` 和“未处理安装目录多出的文件，请人工确认”，不会删除；不要把它当成同步失败。
