---
name: swarm
description: "并行扇出 N 个工作单元，等待全部完成并返回一份汇总报告。用于 /swarm、“swarm this”，或并行覆盖、竞速、轮番测试与探索。"
disable-model-invocation: true
---

# Swarm

## 开始

在启动任何任务前，先打开一个待办列表，为每个阶段建立一条记录。

1. 框定
2. 扇出
3. 聚合
4. 汇报

## 阶段 A：框定

1. 明确完成判定条件，以及 swarm 必须返回的产物或报告。
2. 选择形态：切分任务片、让 N 个工作单元针对相同任务简报展开竞速，或两者结合。对于竞速或混合形态，在派生前先声明采用 `first pass`（首个通过）、`rank all`（全部排序）还是 `best-of`（择优）。
3. 从 pstack 设置文件（Cursor 中为 `~/.cursor/rules/pstack-models.mdc`，Claude Code 中为 `~/.claude/rules/pstack-models.md`，其他 harness 中为 `~/.agents/pstack-models.md`）的 `swarm workers` 行中选取工作单元模型。如果该文件或该行缺失，则使用 `claude-opus-5-5-high-fast`。对于 `auto` 或 `inherit-parent`，省略 `model`，让工作单元沿用父级模型。如果你的子智能体工具拒绝某个模型标识（slug），则使用默认模型并加以说明；如果它连默认模型也拒绝，则从错误信息或你所在 harness 的模型列表中选取同系列最接近的有效标识。对于模型竞速，提前写明每个分支使用的模型。按照 **poteto-mode** skill 的 Subagents 一节，为每项任务选择对应子智能体的推理强度。
4. 当工作单元需要写入时，为每个工作单元提供各自独立的可写输出路径。当工作单元用于验证或测量提交时，每份任务简报都必须写明精确的 SHA。测量类简报还应写明方法（样本数、单次样本的定义、顺序），工作单元需在结果中同时记录这两项。

## 阶段 B：扇出

在一条消息中同时派生全部 N 个工作单元，设置 `subagent_type: generalPurpose`、`environment: "cloud"`、`run_in_background: true` 以及步骤 3 选定的模型（若为 `auto` 或 `inherit-parent` 则不设）。仅当工作单元需要访问用户电脑上的内容时，才使用 `environment: "local"`。

当工作单元必须从非默认的已推送分支启动时，传入 `cloud_base_branch`。

**其他 harness。** 上述参数属于 Cursor 的 `Task` 工具，其中 `environment: "cloud"` 会运行一个 Cursor 云端智能体。在其他 harness 中，请使用其对应的子智能体工具：Claude Code 中为 `Agent`（`subagent_type: general-purpose`），OpenCode 中为 `task`（`subagent_type: general`），Codex 中为 `spawn_agent`。在这些环境中工作单元在本地运行，因此请为每个工作单元分配各自的 worktree 或输出路径。保留任务简报与模型设置，去掉你所用工具不支持的参数。如果你的 harness 没有子智能体工具（例如未装扩展的 Pi），则由你依次逐个执行这些工作单元。

每份任务简报都必须独立完整。需包含目标、范围、精确的分片或竞速分支、验证方式以及汇报格式。报告使用 `PASS`、`ISSUES` 或 `BLOCKED`，并附带证据。若工作单元能证明存在缺陷，应报告 `ISSUES` 并列出其能证明的所有问题，而非只列第一个。

如果某个工作单元中途退出，则以 N-1 继续推进并记录该情况。

## 阶段 C：聚合

读取各终止结果。若某条结果未记录其简报中指定的 SHA 与方法，则舍弃该结果并重新派生该工作单元一次。若第二次仍遗漏，则记录为一处缺口。缺口不计为通过。对于覆盖类任务，每个必需的分片都要有结果；对于竞速类任务，套用预先声明的选择规则（first pass、rank all 或 best-of）。不要直接粘贴原始工作单元的整段输出。

## 阶段 D：汇报

在对话中返回一份整合报告，包含结果表、问题单行摘要、缺口或退出情况，以及所用的竞速规则（如有）。
