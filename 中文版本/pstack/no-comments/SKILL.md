---
name: no-comments
description: "启动 Comment Sicko，修复被采纳的发现，并为声称的约束提供代码化编码方案。"
disable-model-invocation: true
---

# 禁止注释

启动 Comment Sicko，并针对被采纳的发现采取行动。

尊重 Comment Sicko 的全新独立视角。

## 范围

使用调用方指定的文件或 diff。否则使用当前相对于基准分支（默认为 `main`）的 diff，包括工作区中的改动。

## 步骤

1. 启动 `Task`，设置 `subagent_type: "comment-sicko"` 并传入范围。按照 **poteto-mode** skill 的 Subagents 章节为该任务选择子智能体的推理级别，不要重复陈述其规则。如果你的 harness 没有注册 `comment-sicko` 子智能体（即除了带 pstack 插件的 Cursor 之外的任何 harness），则改用通用子智能体：在 Claude Code 中用 `Agent`（`subagent_type: general-purpose`），在 OpenCode 中用 `task`（`subagent_type: general`），在 Codex 中用 `spawn_agent`。其提示词为原封不动附上 [`references/comment-sicko.md`](references/comment-sicko.md)，随后附上范围。如果你的 harness 没有子智能体工具（例如未装扩展的 Pi），则由你自己在全新一轮中按该提示词对范围进行检查。
2. 审查它的报告与 diff。拒绝以下内容：对应用代码的编辑、超出范围的改动、受例外条款保护却被删除的注释、写错理由的 `MUST KILL`，以及把受保留的刻意代码当成有罪代码的标记。对我们自己代码中「令人意外之处」提出重构的标记依然有效，不要恢复这些注释。保留一条注释必须有证据证明它针对的是我们无法改变的外部限制。审计被遗漏的作用域内 lint 和 TypeScript 抑制注释；涉及正确性或安全性的抑制注释依然是有效的 `MUST KILL`。只有具备精确例外条款和作用域内证据时，才恢复被删除的注释。在采纳依据单薄的 `IMPORTANT` 或 `do not remove` 删改或保留建议前，先追踪其符号或对其运行 `/why`。如果一条删除建议存在歧义，不要恢复。如果一条保留建议被证伪或仍存歧义，则删除它——但针对外部规则的 `REVIEW` 保留项除外，该项应保留直至有人核查该外部规则，并在报告中将其列为未决项。对于被拒绝的报告，回退更改并指明失败原因后重跑一次；如果重跑的结果仍被拒绝，则仅回退其中被拒绝的发现、将其列为未决项，并继续处理被采纳的部分。
3. 直接修复简单的已采纳标记：删除死路径、去掉多余参数或改用真实 API。如果任何修复需要重新设计结构，针对已采纳集合及相关周边代码运行一次 `/architect`，拿到结构草图即可停下。`architect` 负责定形状，第 4 步负责实现。
4. 在范围内实施最小的根因修复，移除每一处指出的变通方案。如果根因在范围之外，则落地最小的范围内修复，并将剩余部分列为未决项。**principle-fix-root-causes** 和 **principle-redesign-from-first-principles** skill 仅用于指导思路，两者都不授权扩大边界或修复范围之外的实例。绝不打补丁式的症状守卫。
5. 约束型注释会写着 `do not remove`、`do not change wording` 或 `talk to X before changing`。对于针对我们无法改变之外部限制的保留项保持不动。对于其他约束，提供成本最低的范围内类型检查、运行时检查、测试或 CI lint 方案，并等待交互式批准。无人值守模式和 eval 模式需要调用方事先批准。若获批准，先将约束编码进代码或检查中，再删除注释；否则直接删除注释、将约束列为未决项，并简述范围外所需的工作。
6. 汇报删除数量、恢复的注释、`REVIEW` 保留项、重跑情况、architect 草图、修复内容、编码提议、已完成编码、未强制执行的约束以及其他未决工作。
