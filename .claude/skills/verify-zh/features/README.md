# matt-pocock-zh 验证功能地图

本目录是验证 matt-pocock-zh 可运行行为的维护入口。这个仓库是中文译本快照，没有网页界面或常驻服务；用户能实际运行的是维护命令行和 git 钩子。驱动前先读本索引，再按对应功能文件操作。

## 基线前提

- Python 3.9+ 与 PyYAML 可用；若默认 `python` / `python3` 缺 PyYAML，用 helper 的 `"$CONTROL" python` 得到带 PyYAML 的 `$PY`。
- 每次运行先按技能 Launch 执行 `"$CONTROL" isolate "$RUN_DIR" "$REPO_ROOT"`，它在 `$RUN_DIR/instance` 建一次性仓库副本，命令都在副本根目录执行；Launch 会把 `CONTROL`、`PY`、`RUN_DIR`、`EVIDENCE_DIR`、`TARGET` 写入 `${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}/current-run.env`，之后每个新 shell 先执行 `. "${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}/current-run.env"` 再按功能文件操作。
- `"$CONTROL" doctor "$RUN_DIR/instance"` 通过后才算可驱动；Doctor 会检查 `.verify-zh-run` 运行归属标记，并拒绝真实仓库或默认仓库目录。
- 证据写到 `$EVIDENCE_DIR`（默认 `~/.cache/verify-zh/evidence/$RUN_ID/`），不要写进 `$RUN_DIR`。
- `deploy_zh.py` 一律传 `--target "$TARGET"` 指向 `$RUN_DIR` 下的目录，禁止指向真实 `~/.cc-switch/skills`；任何 `--apply` 前先运行 `"$CONTROL" check-target "$TARGET" "$RUN_DIR"` 并把 `PASS` 输出留在证据里。
- 只驱动本次 `isolate` 出来的副本；不要驱动真实工作区。

## 驱动约定

- 每个配方从基线状态开始，除非前提里另有说明。
- 命令按字面执行，保留引号、中文路径和参数。
- 只改副本和 `$RUN_DIR`，不改仓库译文、脚本或真实安装目录。
- 故意注入的缺陷用明显的脚手架文件名，完成后删除；清理时不删证据。
- 跑完功能后执行 `"$CONTROL" cleanup "$RUN_DIR"`，并确认 `$EVIDENCE_DIR` 仍在。

## 证明与跳过汇报

- 采集动作命令行、stdout/stderr、退出码，以及需要时的二次只读结果（文件内容、备份目录、git 提交数）。
- 失败路径证据必须显示注入的缺陷、`FAIL` 行与非零退出码。
- 同步类证据必须显示 `--target` 位于 `$RUN_DIR`，并读回安装副本确认改写或备份。
- 遇到不可达入口时记录尝试的命令和未满足的前提，不要拿别的入口冒充已验证。
- 不要报告未经实际执行的路径。

## 功能入口约定

每个功能文件以 H1 标题和一段用户可见行为说明开头，随后恰好四个 H2 小节，顺序为 `Sub-features`、`How to get to it (user POV)`、`Driving it with verify-zh`、`Gotchas`。

## 功能

- [校验译本合规](./verify-translation.md) 覆盖 `scripts/verify_zh.py` 的通过路径、失败报告和只读特征。
- [检查并同步技能安装目录](./deploy-skills.md) 覆盖 `scripts/deploy_zh.py` 的只读检查、缺失新建、漂移覆盖与备份。
- [提交前自动校验](./pre-commit-hook.md) 覆盖 `.githooks/pre-commit` 配合 `core.hooksPath` 拦截缺陷提交、放行干净提交。
