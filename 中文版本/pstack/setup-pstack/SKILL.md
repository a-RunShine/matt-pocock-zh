---
name: setup-pstack
description: 配置 pstack 在各角色上使用的模型及推理预算。检测可用模型并写入一条始终生效的规则以覆盖 skill 默认值。用于 /setup-pstack、「configure pstack models」、「pstack budget」或更改 pstack 的模型选择。
---

# Setup pstack

写入 pstack 的模型配置，每个角色一个模型：

- **Cursor:** `~/.cursor/rules/pstack-models.mdc`，一条始终生效的规则。
- **Claude Code:** `~/.claude/rules/pstack-models.md`。Claude Code 会在每次新会话中加载 `~/.claude/rules/` 下的每个文件。
- **其他所有 harness**（Codex、Pi、OpenCode 等）：`~/.agents/pstack-models.md`。这些 harness 不会自动加载该文件，因此 pstack 的 skill 在选择模型时会主动读取它。

下文中的「配置文件」即指当前 harness 对应的那个文件。在 Claude Code 中，如果该文件缺失，则改为读取 `~/.agents/pstack-models.md`（旧版 skill 曾写在该位置）。

## 步骤

### 1. 检测可用模型

枚举当前会话中可传给子智能体的模型 slug（Cursor 为 `Task`，Claude Code 为 `Agent`，OpenCode 为 `task`，Codex 为 `spawn_agent`）。这是最可靠的来源。如果你的 harness 还提供了列出用户可用模型的命令，优先用它来补全信息（例如 `opencode models` 或 `pi --list-models`）。如果检测不到任何模型，请用户粘贴他们有权限使用的 slug。切勿写入未经确认可用的真实 slug。别名 `inherit-parent` 和 `auto` 虽然不是检测出的 slug，但始终有效。

### 2. 加载当前状态

默认的角色到模型映射见下方第 5 步所示的规则格式。如果配置文件已存在，读取它并将其中的 `# budget` 行与各角色值视为当前选择；否则从默认值开始。如果某行的角色不在第 5 步中（例如 `hardest tasks`、`architect runners`、`reflect tooling` 或 `why investigators`），说明它来自已退役的角色，直接删掉。

较早的默认值曾在评审席位中放入其他 Gemini 模型，后来是 `gemini-4-neon-high`。因此，在任何配置文件中，评审席位角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）里出现的 `gemini-4-neon-high` 条目，或除 `gemini-4-neon-*` 之外的 `gemini-4-*` 条目，都属于旧默认值。将它们逐一替换为 `gemini-4-neon-xhigh`。其他任何推理档位的 Gemini 4 Neon 条目则属于用户自选，予以保留。告知用户你替换了哪些条目。

没有 `# defaults: 3` 行的配置文件来自更早的安装。那时为每个角色都写入了一行，因此其中的部分值是旧默认值而非用户自选。在进入第 3 步前，替换以下值：

- 如果 `arena cross-judge pool` 列表恰好包含一个 `claude-fable-*` 条目、一个 `claude-opus-*` 条目和一个 `gemini-*` 条目（顺序不限），则采用该角色在第 5 步中的默认列表。Fable 和 Opus 属于同一厂商，因此 Fable 条目只能评审 Opus 条目也能评审的对象。
- `# budget: unlimited` 行改为 `large`，因为没有任何角色会在高于 `xhigh` 的档位运行。
- 如果配置文件中也没有 `# defaults: 2` 行，则匹配 `grok-*` 的条目属于旧 slug。出现在 `feature, refactoring`、`bug-fix`、`perf-issue`、`hillclimb` 或 `swarm workers` 中的旧 slug 改为对应角色在第 5 步中的默认值。出现在评审席位角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）中的列表，若恰好包含一个 `claude-opus-*` 条目和一个旧 slug（顺序不限），则改为该角色在第 5 步中的列表。出现在其他任何列表中的每个旧 slug 都改为 `claude-opus-5-5-high-fast`。

其余所有值均视为用户自选并保留，包括其他任何角色中的旧 slug 以及所有 `inherit-parent` 或 `auto` 值。告知用户你替换了哪些值。

### 3. 预算、映射与确认

**(a) 询问预算。** 优先使用结构化提问工具（Cursor 为 `AskQuestion`，Claude Code 为 `AskUserQuestion`，OpenCode 为 `question`），而非纯文本。提供以下三个精确标签的选项，并在规则中已有记录时指明当前预算；若无规则，说明 `large` 对应 skill 默认值。

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) 应用预算。** 基于 skill 默认值构建工作表，在重新运行时保留你按模型家族、列表或别名（`inherit-parent`、`auto`）修改过的任何角色。模型家族以 **arena** skill 阶段 A 定义的为准，因此 Fable 自成一族。每个角色都有一个目标推理强度，即其默认强度按预算下调后的结果。在 `xhigh` > `high` > `medium` > `low` 阶梯上，`large` 保持不变，`medium` 下调一档，`small` 下调两档。没有任何角色运行在 `xhigh` 之上，已处于阶梯底部的目标强度保持不变。大多数默认值都在 `xhigh`，而每个预算标签都标明了它们的落点。将角色中每个真实 slug（包括评审席位条目）的强度标记设为该角色的目标强度。强度标记是最后一个词元，或末尾 `fast` 之前的那个词元。如果结果不是已检测到的 slug，则使用同一家族中不超过目标强度的最高可用强度 slug；若仍无可用，则将该角色标记为需要选择。`inherit-parent` 和 `auto` 不做修改。因此，`medium` 会把 `claude-opus-5-5-xhigh-fast` 变为 `claude-opus-5-5-high-fast`，把 `claude-opus-5-5-high-fast` 变为 `claude-opus-5-5-medium-fast`；而 `small` 会把它们分别变为 `claude-opus-5-5-medium-fast` 和 `claude-opus-5-5-low-fast`。Opus 5.5 始终运行其 `-fast` slug，因此每个 Opus 5.5 的值都以 `-fast` 结尾。Fable 5.2 和 Gemini 没有 fast slug，因此绝不要写入 `-fast`。Gemini 4 Neon slug 涵盖 `low` 到 `xhigh`，没有 `max` 或 `fast` slug，因此其席位运行在最高档 `gemini-4-neon-xhigh`。评审席位角色中的 Gemini 4 Neon 条目采用其自身目标强度，即从 `xhigh` 按预算调整：`large` 保持 `gemini-4-neon-xhigh`，`medium` 写入 `gemini-4-neon-high`，`small` 写入 `gemini-4-neon-medium`。

**(c) 展示角色并确认。** 展示每个角色及其模型，将不在已检测集合中的真实 slug 标记为需要选择。同时列出第 2 步中删除的每一行。询问用户是原样接受还是修改特定角色，并提供 `xhigh` 及以下档位的已检测模型，外加 `inherit-parent` 和 `auto`（两者含义相同：该角色使用父对话模型，这也是 Auto 用户保持 Auto 模式的方式）作为可选项。优先使用结构化提问工具而非纯文本。对于评审席位角色（`arena runners`、`interrogate reviewers`），其值是一个列表，每个条目（包括别名条目）都会运行一个子智能体，因此列表长度决定了并发数。`arena cross-judge pool` 同样是列表，但 Arena 只运行一个裁判：它会按列表顺序尝试与父对话不同厂商的值，因此请按偏好排序。Fable 与其他 Claude 模型属于同一厂商。`inherit-parent` 或 `auto` 值绝不担任裁判。`swarm workers` 是每个 worker 的默认模型，除非竞速或对比实验为各分支单独指定了其他模型。

### 4. 校验

写入的每个真实 slug 都必须位于已检测集合中，且档位在 `xhigh` 或以下。`inherit-parent` 和 `auto` 始终通过校验。如果所选的真实 slug 不可用，停下来重新询问。

### 5. 写入规则

写入配置文件，包含 `# defaults: 3` 行、带有选定标签及该标签对应强度的 `# budget` 行，以及每个角色一行（使用与 poteto-mode 相同的标签）。在 Cursor 中，包含下方带有 `alwaysApply: true` 的 frontmatter。在其他 harness 中，写入不含 frontmatter 的配置文件（从第一个 `#` 行开始）。覆写整个文件，以保证重复运行具有幂等性。格式如下：

```
---
description: pstack per-role model choices (overrides skill defaults)
alwaysApply: true
---
# pstack 模型配置。每行一个角色。删除某一行即可回退到 skill 默认值。
# 值为 `inherit-parent` 或 `auto` 时：该角色使用父对话模型（省略子智能体的 `model` 参数并派生通用子智能体）。评审席位列表中的别名条目仍计入其并发扇出数。
# defaults: 3
# budget: large (xhigh)
feature, refactoring: claude-opus-5-5-xhigh-fast
bug-fix: claude-opus-5-5-xhigh-fast
perf-issue: claude-opus-5-5-xhigh-fast
hillclimb: claude-opus-5-5-xhigh-fast
judgment and prose: claude-opus-5-5-xhigh-fast
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
```

### 6. 确认

告知用户已写入哪个文件。在 Cursor 和 Claude Code 中，它会在新会话中生效。在其他 harness 中，pstack skill 会在选择模型时读取 `~/.agents/pstack-models.md`。重新运行此 skill 即可更新配置。

### 7. 提供验证 skill（可选）

检查项目是否已有能够驱动真实应用进行验证的方式（`verify-*` skill，或现有的测试 harness）。如果没有，询问一次：「需要一个项目本地的验证 skill 吗？这样智能体就能像用户一样驱动应用并证明改动有效。我可以用 /create-verification-skill 生成一个。」如果回答是，调用 `/create-verification-skill`（无论 pstack 安装在工作区、用户目录还是插件中都能解析）；如果回答否，直接继续，不要强推。

### 8. 提供形式化验证 skill（可选）

检查项目是否已有形式化验证 skill（用于在代码上运行模型检查器、证明器或其他验证器的项目 skill）。如果没有，询问一次：「需要一个形式化验证 skill 吗？这样智能体就能证明代码的关键属性在范围内的所有情况下都成立，而不仅仅是测试覆盖到的情况。我可以用 /create-formal-verification-skill 生成一个。」如果回答是，调用 `/create-formal-verification-skill`（无论 pstack 安装在工作区、用户目录还是插件中都能解析）；如果回答否，直接继续，不要强推。
