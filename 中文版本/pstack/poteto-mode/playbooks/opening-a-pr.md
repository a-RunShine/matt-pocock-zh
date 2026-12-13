### 发起 PR

在所有其他 playbook 的末尾调用。

在从主干拉出的 git worktree 中工作，不要把无关改动混入其中。变基整理成小巧、可落地的提交。提交前对 diff 运行 `cursor-team-kit` 中的 `/deslop`。

标题：`type(scope): subject`，当某一个真实符号承载了本次改动时，在标题中点名该符号。正文：40 行以内的一分钟简报，按顺序包含以下 `##` 标题，略去内容为空的标题：`## Why`、`## What changed`、`## Scope`、`## Tradeoffs`（仅列出审查者否则会追问的被否决替代方案）、`## Blast Radius`、`## Verification`。

后续 PR 按基础分支堆叠。通过本次运行的 PR 工具以 `draft: false` 直接以就绪状态打开 PR。如果没有该工具，使用不带 `--draft` 的 `gh pr create`，或者当 Origin 的 CLI 能解析该仓库时使用 `origin pr create --status open`。发起 PR 并不意味着开始看护（babysit）。
