---
name: arena
description: "针对同一任务并发派生 N 个候选智能体，从中挑选一个基准方案，并将落选方案中最强的部分嫁接进来。用于 /arena、'arena this'、'throw it in the arena'，或当单次尝试一个非平凡产物容易把形态定死时。"
disable-model-invocation: true
---

# Arena

在启动任何任务之前，先建立一个待办列表，每个阶段占一项（Frame、Fan out、Cross-judge、Pick、Graft、Verify）。

## 阶段 A：Frame（界定任务）

每个候选智能体都会收到完全相同的提示词，因此提示词就是契约。

1. 说明每个候选智能体要产出的产物。
2. 制定评分标准（rubric），即 3–6 条针对**当前**任务具体可评分的标准，说明什么才算成功。这是阶段 D 中挑选者使用的工具。候选智能体只能看到任务本身。
3. 从 pstack 设置文件（Cursor 中为 `~/.cursor/rules/pstack-models.mdc`，Claude Code 中为 `~/.claude/rules/pstack-models.md`，其他 harness 中为 `~/.agents/pstack-models.md`）的 `arena runners` 行中挑选参赛模型，默认为 `claude-fable-5-2-high`、`claude-opus-5-5-high-fast` 和 `gemini-4-neon-xhigh`。`auto` 或 `inherit-parent` 条目表示使用父智能体模型，因此请省略 `model` 参数并派生通用子智能体（在 Cursor 中为 `generalPurpose`）。如果子智能体工具拒绝某个模型标识（slug），请根据其报错信息或当前 harness 的模型列表改用同家族中最接近的有效标识，或者删减该席位，至少保留两个参赛模型，并说明情况。家族按前缀划分，采用最长匹配原则：去掉开头的 `cursor-` 后，依次匹配 `claude-fable-*`、`claude-*` 和 `gemini-*`。其他任何标识的家族为其第一个连字符前的文本。当需要多种设计方向时可派生更多候选；当工作受限于生成量而非判断力时，可重复使用同一个模型。请按照 **poteto-mode** skill 中的 Subagents 章节为每个子智能体选择推理级别。
4. 按照 **separate-before-serializing-shared-state** 原则 skill，为每个候选智能体分配各自的输出位置（尽可能使用 git worktree，否则使用 `/tmp/arena-<slug>/candidate-<n>/`）。

## 阶段 B：Fan out（并发分发）

在一条消息中同时派生全部 N 个子智能体，设置 `run_in_background: true`，为每个子智能体提供任务描述、共享基础资料的路径、各自的输出路径，并要求其产出目标产物以及一份简短的说明，列出它考虑过哪些备选方案以及放弃了什么。

如果某个候选智能体没有产出，则继续处理其余 N-1 个，并记录该缺席情况。

## 阶段 C：Cross-judge（交叉评审）

在阶段 B 的所有候选智能体完成后，从 pstack 设置文件（Cursor 中为 `~/.cursor/rules/pstack-models.mdc`，Claude Code 中为 `~/.claude/rules/pstack-models.md`，其他 harness 中为 `~/.agents/pstack-models.md`）的 `arena cross-judge pool` 行中派生一个只读评审子智能体，默认为 `claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh`。评审者绝对不能来自父智能体的同一厂商，且在此项检查中 Fable 算作 Claude，因此请使用列表中的第一个其他厂商条目。`auto` 或 `inherit-parent` 条目表示使用父智能体模型。如果你不知道父智能体使用的模型，请使用第一个真实的模型标识，并说明未执行厂商检查。如果子智能体工具拒绝某个标识，请根据其报错信息或当前 harness 的模型列表改用同家族中最接近的有效标识，然后顺延尝试下一个符合条件的条目，或者跳过评审并说明情况。当你在阶段 D 中阅读产物时，评审者会按路径标签逐项依据评分标准为每个候选打分，并推荐一个基准方案。

## 阶段 D：Pick a base（挑选基准）

在做决定之前，从头到尾完整阅读每个候选方案。逐条对照评分标准为每个方案打分，不要凭整体感觉判断；如果阶段 C 运行了交叉评审，则将自己的评分与之对比。双方在基准方案上达成一致，可以确认选择无误；若出现分歧，说明其中一方存在偏见或评分标准本身存在歧义。在做决定前，请先阅读双方的理由。

选择未来维护者最容易扩展且不会破坏不变量的基准方案。当两个方案难分伯仲时，按照 Laziness Protocol 优先选择边界更清晰或 API 更精简的那个。

## 阶段 E：Graft（嫁接）

再逐一审视每个落选的候选方案，找出值得移植到基准方案中的部分——通常每个候选方案只有一两处，而不是大部分内容。按照 **redesign-from-first-principles** 原则 skill，手动将每处嫁接内容融入基准方案，使最终结果在同一个心智模型下保持一致。不要机械地复制粘贴。

如果各个候选方案收敛到了同一种形态，这就是强一致信号。记录这一点并直接交付该共识形态，无需嫁接。如果它们分歧极大，说明阶段 A 界定得不够充分，请重新界定并重跑，而不是对分歧取折中。

## 阶段 F：Verify（验证）

按照 **prove-it-works** 原则 skill，像对待其他任何产出一样验证合成后的产物。如果验证发现了 arena 遗漏的问题，要么是阶段 A 有误（重新界定并重跑），要么是某个候选方案其实发现了该问题而你漏掉了嫁接（回到阶段 E）。不要掩盖问题。

## 输出

交付一份合成后的最终产物，并附带一段简短的合成说明：写明所选基准方案及原因、交叉评审的结论（或说明阶段 C 跳过了评审）、每一处嫁接及其来源候选、被放弃的内容及原因、任何收敛或中途缺席情况，以及验证结果。
