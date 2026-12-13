---
name: automate-me
description: "用于 \"automate me\"、\"create/update/refresh my -mode skill\"、\"turn/capture my preferences or working style into a skill\"，或希望智能体遵循用户的工作方式时。通过 create-skill + unslop 起草或修订个人 -mode skill，并按需从近期对话记录中提取新证据。"
disable-model-invocation: true
---

# Automate me

一套引导流程，用于将用户的工作习惯转化为智能体会遵循的 skill。产出物是一个为其量身定制的 `-mode` skill（例如 `jay-mode`、`priya-mode`）。

本 skill 编排了另外三项流程：一轮内联挖掘（见步骤 1）、你所用 harness 自带的 skill 编写 skill（负责编写），以及 **unslop** skill（负责成段文字纪律）。它负责串联这些步骤，而不是替代它们。

skill 编写 skill 在 Cursor 中是内置的 `create-skill`，在 Anthropic 中是 `skill-creator`。如果你两者都没有，请遵循 agentskills.io 上的 Agent Skills 格式。下文的 "`create-skill`" 均指代你所用的对应工具。

## 流程

### 0. 检查是否已有现成 skill

在你所用 harness 的 skill 目录中递归查找与用户代号匹配的 `*-mode/SKILL.md`。项目级目录为：`.cursor/skills/`（Cursor）、`.claude/skills/`（Claude Code）、`.pi/skills/`（Pi）或 `.agents/skills/`（Codex、OpenCode 及其他）。用户级目录为：`~/.cursor/skills/`、`~/.claude/skills/`、`~/.pi/agent/skills/`、`~/.codex/skills/`、`~/.config/opencode/skills/` 或 `~/.agents/skills/`。mode skill 也可以放在个人分类目录（`<skills>/<handle>/`）下，而不一定在顶层目录。如果已存在匹配文件，除非用户已经明确说过「更新我的 skill」或类似的话，否则请用结构化提问工具（Cursor 中为 `AskQuestion`，Claude Code 中为 `AskUserQuestion`，OpenCode 中为 `question`）确认意图：

- 更新现有 skill（重复运行时的默认选项）
- 从头创建（较少见，执行前先询问原因）

选择更新模式会改变后续流程：
- 步骤 1 仅挖掘该 skill 上次编辑之后的历史记录（`git log -1 --format=%cI <path>`）。
- 步骤 2 询问有哪些变化或遗漏，而不是从零开始收集需求。
- 步骤 4 原地编辑现有文件。保留用户尚未推翻的章节；根据新证据修订已有章节；仅在出现真正的新规则时才新增章节。

### 1. 挖掘用户的历史记录

在并发分发任务之前，先定位当前活跃工作区的对话记录。只能使用该工作区的目录。不要用通配符扫描所有项目的目录——那样会跨越工作区边界，读取到无关项目的私密对话。具体存放位置取决于你所用的 harness：

- **Cursor：** 系统提示词中会指明 `~/.cursor/projects/` 下对应工作区的 `agent-transcripts/` 目录。
- **Claude Code：** `~/.claude/projects/<slug>/*.jsonl`，其中 `<slug>` 是将工作区路径中所有非字母、非数字字符替换为 "-" 后的结果。
- **Pi：** `~/.pi/agent/sessions/--<slug>--/*.jsonl`，其中 `<slug>` 是去掉开头斜杠、并将每个 "/" 替换为 "-" 后的工作区路径。
- **Codex：** `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`。仅保留首行 `payload.cwd` 等于当前工作区路径的文件。
- **其他 harness：** 该 harness 针对当前工作区的会话目录。

在该范围内调查近期的智能体对话，寻找反复出现的模式。将历史记录切分为多个片段（例如最近 2–4 周分成 3 个片段，确保每片都有足够素材），并发运行多个子智能体。按照 **poteto-mode** skill 中 Subagents 章节的原则，为各子智能体选择胜任该任务的推理级别。每个负责片段挖掘的子智能体读取父智能体提供的、限定在工作区范围内的路径下的对话记录，寻找以下信号，并返回一份简短的结构化模式列表及证据指针。默认值得重点搜寻的信号包括：

- 回复偏好（长度、语气、格式、「说人话」类的纠正）
- 委派习惯（子智能体、模型选择、专项工作流、并发度）
- 验证姿态（什么算「完成」、单元测试还是实景复现、评审者要求）
- 代码与成段文字纪律（风格、常引用的原则、lint/格式化工具）
- 流程惯例（worktree、提交、PR、评审/合并工具）
- 元偏好（在任务中途顺手修正 skill、提议新建 skill）

在将某条信号提升为规则之前，跨片段交叉印证。在 2 个及以上片段中出现的模式属于高置信度；孤立信号较弱，通常会舍弃。

### 2. 直接向用户提问

历史挖掘会漏掉尚未在对话中体现的意图。请使用你的结构化提问工具（多选题形式：Cursor 中为 `AskQuestion`，Claude Code 中为 `AskUserQuestion`，OpenCode 中为 `question`），不要让用户从头打字。如果你的 harness 没有这类工具，就在聊天中列出带编号的选项来提问。

提问形式：一到两个问题，每个问题提供 4–6 个选项，分类问题启用多选（在 Cursor 中为 `allow_multiple: true`）。先宽泛起手（「哪些方面最关键？」），再针对选中的领域追问具体选项。结构化问答结束后，在聊天中补一个自由问答，兜住选项未能覆盖的内容。

不要一次性甩出 20 个问题。

### 3. 归类发现的规律

将综合收集到的信号归入不同章节。常见章节如下（仅使用真正适用的部分）：

- **回复风格**：长度、语气、格式。
- **自主权**：无需请示即可推进多少、MCP 工具的使用习惯。
- **先理解**：在界定范围或排查改动时优先调用哪些 skill。
- **子智能体**：默认用法、并发度、模型与任务的匹配、专项工作流。
- **成段文字 / 代码纪律**：原则、lint 工具、风格指南。
- **评审与验证**：复现姿态、验证类 skill、实机测试工具。
- **流程**：git worktree、提交、PR、评审/合并工具。
- **Skill 习惯**：编写 skill 的习惯、先修 skill 再干活、提议新建 skill。

**poteto-mode** skill 展示了这种形态。可以读它来把握颗粒度，但不要照搬内容。用户的规则与 poteto-mode 并不相同。

### 4. 起草 skill

使用你的 skill 编写 skill（`create-skill`）来编写该 skill。存放与格式规范如下：

- 路径：如果已有 mode skill，保留其所在分类目录。对于新的 mode，当仓库中已有该用户代号对应的个人分类目录时，使用 `<skills>/<handle>/<handle>-mode/SKILL.md`；否则默认放到项目内的 `<skills>/<handle>-mode/SKILL.md`，若用户更偏好个人级 skill，则放到用户级 skill 目录。`<skills>` 即步骤 0 中对应 harness 的 skill 目录。
- 代号（Handle）：用户的名字（first name）或选定的标识符。
- Frontmatter 的 `description`：按用户名字 + `/<handle>-mode` +「按其风格工作」来触发，不要使用诸如「写代码」或「评审 PR」这类泛化关键词。
- Frontmatter 格式：遵循 `create-skill` 的 YAML 规则。保持 `description` 为单个 YAML 标量。当标点符号或换行需要时，用引号括起或使用带缩进续行符的 `description: >-`。
- Frontmatter 默认设置 `disable-model-invocation: true`。只有当用户明确希望自己的模式在每一轮对话中都自动生效时，才取消该设置。

### 5. 打磨成段文字

对每一行都应用 **unslop** skill 和 `create-skill` 的写作指南。

将草稿展示给用户并收集反馈。做好多轮迭代的准备。大刀阔斧地删减——mode skill 不是操作手册。

### 6. 落地交付

在基于 main 分出的 worktree 中完成修改。提交并发起 PR，不要直接向 main 推送。

## 护栏

- **不要对单次对话过拟合。** 某次提过一次、另一次又自相矛盾的偏好只是噪声。在固化为规则之前，必须要求有多次实例支撑。
- **不要自作聪明。** 对着智能体读者复述其他 skill 的内容、发明比喻，或写「富有诗意」的成段文字，只有成本没有收益。保持可操作性。
- **引用，不要内联。** 用户依赖的其他 skill 应以路径引用的形式出现，不要把片段粘贴进来。用户在别处维护的原则文档也同理。
- **保持章节精简。** 只有当用户在某个方面有具体、非默认的规则时才加该章节。「沟通清晰」不算一节；「短段落。对比选项时用表格。仅在条目真正平行时使用项目符号。」才算。
- **使用通用称谓。** 在祈使句中使用「用户」或「人类」，不要写作者的名字。
- **不要强求对称。** 如果用户在流程方面没有值得写下的规则，直接跳过「流程」一节。

## 评估

`-mode` skill 属于主观产出。`create-skill` 那套测试/迭代基准循环在这里并不适用。与用户一起做体感核查（vibe-check）：读起来像不像他本人的风格？有没有遗漏什么？确认后即可交付。

只有在实践中发现该 skill 的触发准确率确实成了问题时，才需要运行 description 优化循环。

## 何时不要使用

- 用户想要一个面向特定任务的 skill（而非工作习惯）：单独使用 `create-skill` 即可，无需挖掘历史。
- 用户想固化某一个窄工作流（例如「我如何写提交信息」）：那是一个常规 skill，而不是 mode skill。
