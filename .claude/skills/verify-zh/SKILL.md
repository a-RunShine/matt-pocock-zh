---
name: verify-zh
description: "验证 matt-pocock-zh（中文译本快照仓库）的命令行维护脚本：用真实命令校验译本合规、检查/同步技能安装目录、演练提交前守卫。当需要证明 scripts/verify_zh.py 或 scripts/deploy_zh.py 的实际行为、复现维护脚本问题，或按功能地图做冒烟验证时使用；本仓库没有网页界面或常驻服务，可操作面是 Python 命令行脚本和 git 钩子。"
---

# 验证 matt-pocock-zh 的维护命令行

本仓库是 Matt Pocock skills 的中文译本快照，没有网页界面、桌面程序或常驻服务。用户能实际运行的程序只有两处：`scripts/verify_zh.py`（只读校验译本）和 `scripts/deploy_zh.py`（检查/同步 `~/.cc-switch/skills` 安装目录），外加 `.githooks/pre-commit` 提交前守卫。验证时不要修改仓库里的译文或脚本；所有会制造缺陷或写入安装目录的动作都放在一次性仓库副本和自定义 `--target` 里做。

功能地图在 [`features/README.md`](features/README.md)，先读它再选功能。

## Launch

这里的“启动”是准备带 PyYAML 的 Python 环境和一份一次性仓库副本，没有进程需要常驻。在本机全局 `python` / `python3` 上实测 `import yaml` 会失败（缺 PyYAML），所以先让 helper 准备一次性的 Python 环境（没有 `uv` 时会退回 `python3 -m venv` + `pip install pyyaml`）：

```bash
export RUN_ID="$(date +%Y%m%d-%H%M%S)-$$"
export VERIFY_ZH_CACHE="${VERIFY_ZH_CACHE:-$HOME/.cache/verify-zh}"
export REPO_ROOT="$(git rev-parse --show-toplevel)"
CONTROL="$REPO_ROOT/.claude/skills/verify-zh/helpers/verify-zh-control.sh"
export RUN_DIR="$VERIFY_ZH_CACHE/runs/$RUN_ID"
export EVIDENCE_DIR="$VERIFY_ZH_CACHE/evidence/$RUN_ID"

PY="$("$CONTROL" python)"          # 标准输出是解释器路径；建环境日志在 stderr
mkdir -p "$EVIDENCE_DIR"
"$CONTROL" isolate "$RUN_DIR" "$REPO_ROOT"
cd "$RUN_DIR/instance"
```

就绪标准：`"$CONTROL" doctor "$RUN_DIR/instance"` 通过（见下一节），且 `$PY scripts/verify_zh.py` 在副本里退出码为 0。副本由 `tar --exclude .git` 复制而来，不含 `.git`；会用到 git 的钩子验证在副本里按功能文件自行 `git init`。`$RUN_ID` 不要复用；不要把 `deploy_zh.py --target` 指向真实的 `~/.cc-switch/skills`，验证一律用 `$RUN_DIR` 下的目标目录。

## Doctor

只读检查解释器、脚本与实例结构，不写任何文件：

```bash
"$CONTROL" doctor "$RUN_DIR/instance"
```

它检查：能找到带 PyYAML 的 Python（先查 `$VERIFY_ZH_CACHE/venv/bin/python`，再查 `python3`/`python`）；实例里有 `scripts/verify_zh.py`、`scripts/deploy_zh.py`、`中文版本/`、`英文版本/`、`README.md`，`.githooks/pre-commit` 存在且有可执行权限（无可执行位时 git 会忽略钩子）；并打印中文版本 `SKILL.md` 数量与英文版本顶层桶数量。若报“未找到带 PyYAML 的 Python”，回到 Launch 先运行 `"$CONTROL" python`。只驱动本次 `isolate` 出来的实例；遇到别人或上次留下的实例不要接着用，重新 `isolate`。

## Drive

所有命令在 `$RUN_DIR/instance` 里执行，用 `$PY` 调脚本。默认只读动作可以直接在副本里跑；会触发写入或故意制造失败的步骤只允许落在副本和 `$RUN_DIR` 下的临时目标中。

1. **校验译本（`verify_zh`）**：跑 `"$PY" scripts/verify_zh.py`，应退出 0 并打印 `结果：全部通过`，覆盖文件树对齐、frontmatter、`openai.yaml`、旧术语、协议字符串、beta 提示、文档死链、README 规模数字、3 个脚本的 `bash -n`。失败路径在副本里放一个脚手架文件 `中文版本/misc/__verify_fault__.md`，再跑应打印 `FAIL` 且退出 1，然后删除该文件。
2. **检查/同步安装目录（`deploy_zh`）**：永远带 `--target "$RUN_DIR/deploy-target"`。空目标下默认模式应报告缺 `pstack-tdd`、`pstack-teach` 两个 skill 并退出 1；`--apply` 后这两个目录被新建且 `SKILL.md` 的 `name:` 改成 `pstack-tdd` / `pstack-teach`；再跑默认检查应退出 0；手动改脏安装副本后检查应报告 `diff` 并退出 1，`--apply` 应把改动备份到 `$RUN_DIR/skills-backup-*/` 并恢复一致。默认模式不处理其他 skill，`--all` 才覆盖全部 99 个。
3. **提交前守卫（`.githooks/pre-commit`）**：在副本里 `git init -q`、`git config core.hooksPath .githooks`，在 `$RUN_DIR/bin/python` 写一个 `exec "$PY" "$@"` 包装脚本并放到 `PATH` 最前（钩子内固定调用 `python`；不要用软链，软链会丢掉 venv 的 PyYAML）。存在译本缺陷时 `git commit` 应被拒绝且提交数不变；删掉缺陷后同一个 `git commit` 应成功。

每个功能的完整前提、精确命令和可观察结果见 `features/` 下对应文件；动作与结果都要保存到证据目录。

## Evidence

证据固定写到 `$EVIDENCE_DIR`，即默认 `~/.cache/verify-zh/evidence/$RUN_ID/`；它和 `$RUN_DIR`（默认 `~/.cache/verify-zh/runs/$RUN_ID/`）分开，清理只删 `$RUN_DIR`，证据必须保留。每条命令都同时留命令、标准输出/标准错误和退出码，例如：

```bash
{
  echo "$ $PY scripts/verify_zh.py"
  "$PY" scripts/verify_zh.py
  echo "exit=$?"
} > "$EVIDENCE_DIR/verify-pass.txt" 2>&1
```

证据标准：

- 走真实 CLI 入口 `scripts/verify_zh.py` 或 `scripts/deploy_zh.py --target ...`，不直接 import 内部函数，不改脚本行为。
- 失败路径证据必须同时包含故意注入的脚手架/缺陷、`FAIL` 行和非零退出码，且只在一次性副本里做。
- 改状态的证据要包含动作和二次只读确认：同步后读回安装副本的 `SKILL.md` 首部看 `name:`，漂移覆盖后确认备份目录存在且内容为被覆盖版本；钩子证据同时记录失败提交前后的 `git rev-list --count HEAD`。
- 发布/同步类证据里保留命令行中的 `--target` 路径，证明操作对象在 `$RUN_DIR` 而非真实 `~/.cc-switch/skills`。
- 在证据文件名或首行记下功能 ID 与入口；不要只留最终一张成功输出。

## Cleanup

每次迭代结束后（包括失败迭代）清理本次运行目录，再确认证据还在：

```bash
"$CONTROL" cleanup "$RUN_DIR"
test -d "$EVIDENCE_DIR" && echo "evidence kept: $EVIDENCE_DIR"
```

`cleanup` 只删除带 `.verify-zh-run` 标记的 `$RUN_DIR`，拒绝删除未标记目录和根目录，也不会删 `$EVIDENCE_DIR`。不要按进程名或通配符删其他缓存；若想删一次性 venv，只能显式删除 `$VERIFY_ZH_CACHE/venv` 并确认没有其他验证在用它。不要动仓库工作区、真实安装目录 `~/.cc-switch/skills` 和主工作区。

## Helpers

随技能分发的可执行脚本：[`helpers/verify-zh-control.sh`](helpers/verify-zh-control.sh)（已 `chmod +x`）。

| 调用 | 作用 |
| --- | --- |
| `"$CONTROL" python` | 找到带 PyYAML 的 Python；都没有时在 `$VERIFY_ZH_CACHE/venv` 建一次性 venv 并装 PyYAML，标准输出打印解释器路径 |
| `"$CONTROL" isolate "$RUN_DIR" "$REPO_ROOT"` | 把当前仓库复制到 `$RUN_DIR/instance`（不含 `.git`），写 `.verify-zh-run` 标记；拒绝覆盖已有目录 |
| `"$CONTROL" doctor "$RUN_DIR/instance"` | 只读检查解释器与实例结构 |
| `"$CONTROL" cleanup "$RUN_DIR"` | 只删除带运行标记的运行目录，不碰证据目录 |

`$CONTROL` 按 Launch 里的定义指向仓库内的绝对路径。
