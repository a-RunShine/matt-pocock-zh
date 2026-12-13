# 在 Antigravity 中使用 pstack

pstack 的 skill 使用的是 Cursor 的命名方式。本参考文档覆盖 Google Antigravity 的各个端，包括 Antigravity CLI（`agy`）、Antigravity App 和 Antigravity IDE。每次会话读取本文件一次，然后按照下表将 skill 中的每个 Cursor 名称映射为 Antigravity 对应项。`<pstack>` 指包含 `skills/` 和 `docs/` 的目录。如果某个 Cursor 字段在表中没有对应行，则将其舍弃并加以说明。切勿传入工具 schema 不接受的字段或取值。

可以将 pstack 安装为插件，或安装为独立的 skill：

- 插件安装：运行 `agy plugin install https://github.com/backnotprop/pstack`，或将仓库放入工作区的 `.agents/plugins/`，或全局安装到 `~/.gemini/config/plugins/`。Antigravity 会直接加载根目录的 `plugin.json`。它会注册内置的 skill 以及 `comment-sicko` 智能体，并跳过 `agents/poteto-agent.md`（因为其中的 Cursor 模型标识不是合法的 Antigravity 层级）。调用插件 skill 时输入 `/pstack:<name>`。
- 独立 skill 安装：运行 `npx skills add backnotprop/pstack`，将 skill 安装到 `.agents/skills/` 或 `~/.gemini/config/skills/`。调用独立 skill 时输入 `/<name>`。Antigravity 自带内置的 `/swarm` 命令。插件安装通过 `/pstack:swarm` 避免了冲突；在独立安装模式下，如果内置的 `/swarm` 优先触发，请直接读取 `<pstack>/skills/swarm/SKILL.md`。

## 工具映射

| Cursor | Antigravity |
| --- | --- |
| `Task` | `invoke_subagent`，传入 `TypeName`、`Role`、`Prompt`，以及可选的 `Model` 和 `Workspace`。使用 `send_message` 给活跃或空闲的子智能体发消息，用 `manage_subagents` 列出或终止子智能体，用 `define_subagent` 创建临时子智能体。 |
| `AskQuestion` | `ask_question`。在无头模式 `agy -p` 下该工具不可用，因此改为纯文本提问或遵循自主运行规则。 |
| 打开待办列表，或将步骤复制到待办列表工具 | 对于 3 到 12 个祈使句步骤的清单，使用 `update_steps`。如果清单少于 3 项或多于 12 项，则在回复中维护清单并在每个阶段更新。 |
| 运行另一个 pstack skill（`/name` 或“**name** skill”） | 对 `<pstack>/skills/<name>/SKILL.md` 调用 `read_file` 并按其执行。当你让用户输入某个 skill 时，插件安装写 `/pstack:<name>`，独立 skill 安装写 `/<name>`。 |
| `/loop` | 使用 `schedule`（`DurationSeconds` 用于一次性定时器，`CronExpression` 用于周期性 cron），或使用 `/schedule` 斜杠命令。 |
| `control-ui` | 使用内置的 `browser` 子智能体（`/browser`）进行 Web UI 检查、截图以及控制台或网络排查；按需配合 Playwright 或 CDP。 |
| `control-cli` | `run_command`。交互式 TUI 可使用 tmux 或 PTY。 |
| `create-skill` | 使用内置的 `agy-customizations` skill（`/agy-customizations`），或遵循 agentskills.io 的 Agent Skills 规范。 |
| `Grep`、`Glob` | 会话提供内置搜索工具时优先使用，否则通过 `run_command` 运行 `rg`。 |

## 子智能体字段

| Cursor | Antigravity |
| --- | --- |
| `subagent_type: generalPurpose` | `TypeName: "self"`。它会继承父智能体的工具集和系统提示词。 |
| `poteto-agent` | Antigravity 的插件加载器会跳过 `agents/poteto-agent.md`，因为 `model: claude-opus-5-5-xhigh-fast` 不是合法的 Antigravity 模型层级（`inherit`、`flash_lite`、`flash`、`pro`）。请使用 `TypeName: "self"` 调用 `invoke_subagent`，并在 `Prompt` 开头先写 `"Read <pstack>/skills/poteto-mode/worker.md before anything else."`，紧接着写 `"Read <pstack>/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work."` |
| `comment-sicko` | 在插件安装下，`comment-sicko` 会作为内置智能体加载（`TypeName: "comment-sicko"`）。否则以 `TypeName: "self"` 启动，原样附上 `<pstack>/skills/no-comments/references/comment-sicko.md` 的内容，再附上作用范围。 |
| `readonly: true` | `TypeName: "research"`。它运行在无网络访问的只读沙箱中。当任务需要 MCP 工具或网络访问但不能修改文件时，改用 `TypeName: "self"`，告知它不要编辑文件，并在事后检查 `git status`。 |
| `readonly: false` | `TypeName: "self"`。保留写入工具、shell 访问权限和 MCP 服务器。 |
| `environment: "cloud"` | `Workspace: "branch"`（独立克隆），或 `Workspace: "share"`（共享仓库存储的独立工作副本）。指定工作智能体要检出的分支或提交。 |
| `environment: "local"` | `Workspace: "inherit"`（默认值）。 |
| `cloud_base_branch: <b>` | 将 `Workspace` 设为 `"branch"` 或 `"share"`，并告知子智能体先检出 `<b>`。 |
| `run_in_background: true` | 省略。`invoke_subagent` 默认始终在后台运行，完成后会自动通知你，不要轮询。 |
| `resume` | 遵循 poteto-mode 默认启动全新子智能体的原则。当任务必须复用活跃或空闲的子智能体时，用 `send_message` 向其 `conversationId` 发消息，而不是再次调用 `invoke_subagent`。 |
| `file_attachments` | 在 `Prompt` 中列出文件路径。 |

## 模型

`invoke_subagent` 仅接受四种 `Model` 层级：`"inherit"`、`"flash_lite"`、`"flash"` 和 `"pro"`。切勿向 `invoke_subagent` 传入 Cursor 模型标识或 `agy models` 标识。

| Cursor | Antigravity |
| --- | --- |
| `auto` 或 `inherit-parent` | `Model: "inherit"`，或省略 `Model`。 |
| 前沿代码、判断与成段文字（`claude-opus-*`、`claude-fable-*`、`gemini-4-neon-xhigh`） | 当父智能体运行在前沿模型上时用 `Model: "inherit"`，否则用 `Model: "pro"`。 |
| 快速或轻量级扫描（如会话记录切片） | `Model: "flash"` 或 `Model: "flash_lite"`。 |
| `pstack-models.mdc` 规则（`~/.cursor/rules/pstack-models.mdc`） | `~/.agents/pstack-models.md`。若该文件存在，在任务开始时读取它，并按上表将其中列出的每个模型映射为 Antigravity 层级。 |

对于评审小组（`arena` 和 `interrogate`），`invoke_subagent` 选择的是模型层级而非特定厂商标识。小组运行能提供独立视角，但无法保证来自不同模型厂商或具备跨厂商裁判。请如实说明这一限制，除非确实运行了不同模型，否则跳过依赖厂商差异的交叉评判。运行 `agy models` 可列出账号下确切的模型标识。在无头 CLI 运行中，可通过 `agy -p --model <slug> --effort <level>` 传入模型标识。显式启动的 `/swarm` 会话支持通过 `swarm` 工具为每个工作智能体单独指定 `model`。仅当用户调用了 `/swarm` 或当前已有活跃 swarm 时才调用 `swarm`。

## setup-pstack

`invoke_subagent` 选择的是层级（`inherit`、`flash_lite`、`flash` 或 `pro`），而不是 `agy models` 标识。按以下步骤调整执行 `setup-pstack`：

- 检测（Detect）：`invoke_subagent` 的检测值为四个层级（`inherit`、`flash_lite`、`flash`、`pro`），外加 `inherit-parent` 和 `auto`。切勿将 Cursor 标识或 `agy models` 标识写入配置文件。
- 默认值（Defaults）：将各角色保留为 `inherit-parent`，让子智能体继承当前会话模型；或者在用户希望按层级覆盖时将角色映射到对应层级。切勿声称 `~/.agents/pstack-models.md` 能在 `invoke_subagent` 上绑定特定厂商。
- 写入（Write）：写入 `~/.agents/pstack-models.md`，不带 frontmatter，依次写入注释行、`# defaults: 3` 行、`# budget` 行，以及第 5 步中每个角色一行。覆盖整个文件。

## 路径

| Cursor | Antigravity |
| --- | --- |
| `.cursor/skills/` | 工作区根目录及向上直至仓库根目录的 `.agents/skills/`（`.agent/skills/` 为旧版路径）。 |
| `~/.cursor/skills/` | `~/.gemini/config/skills/`，由 Antigravity App 和 Antigravity CLI 共享。Antigravity CLI 还会读取 `~/.gemini/antigravity-cli/skills/` 和 `~/.gemini/skills/`。 |
| `~/.cursor/plugins/`、`.cursor-plugin/plugin.json` | 全局安装位于 `~/.gemini/config/plugins/`，工作区安装位于 `.agents/plugins/`。插件清单使用 `plugin.json` 或 `.antigravity-plugin/plugin.json`。 |
| `.cursor/rules/*.mdc`、始终生效的规则 | 始终生效且无 frontmatter 的规则使用 `AGENTS.md` 或 `GEMINI.md`，全局则用 `~/.gemini/AGENTS.md` 和 `~/.gemini/config/AGENTS.md`。规则文件也可以放在 `.agents/rules/*.md`（工作区）和 `~/.gemini/config/rules/*.md`（全局），带 YAML frontmatter（`trigger` 设为 `always_on`、`model_decision`、`glob` 或 `manual`）。Antigravity 会忽略 `.mdc` 文件。 |
| 自定义子智能体（`agents/*.md`） | 工作区智能体位于 `.agents/agents/<name>.md`，全局智能体位于 `~/.gemini/config/agents/<name>.md`，插件智能体位于 `<plugin>/agents/<name>.md`。 |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | 当本地存在该文件时使用 `<pstack>/<path>`。直接读取本地副本，不要联网拉取。仅在用户需要链接时提供该 URL。 |
| `~/.cursor/projects/<slug>/agent-transcripts/` 下的会话记录 | `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`（精简版）和 `transcript_full.jsonl`（完整版）。Antigravity CLI 的 `<appDataDir>` 为 `~/.gemini/antigravity-cli`，Antigravity App 与 Antigravity IDE 为 `~/.gemini/antigravity`。运行 `agy conversations list` 可列出已保存的会话。仅读取当前工作区的会话。 |

## 仅限 Cursor 的功能

Antigravity 没有 Cursor Automations、Bugbot、Cursor 云端智能体或内置 PR 工具。当某个步骤需要其中之一时，在回复中单写一行 `Skipped in Antigravity: <step>. <reason>.`，然后继续下一步。不要停下、不要询问、不要重试。如果后续步骤需要被跳过步骤产生的输出（例如 URL 或密钥），请留一个占位符并在该行中说明名称。

| Cursor | Antigravity |
| --- | --- |
| Cursor Automations：例程（routines）、`update_state` 例程调用、`api2.cursor.sh/automations` webhook、例程唤醒，以及 `SendToUser` 密钥请求 | 用上述说明行跳过。 |
| Bugbot | GitHub PR 上的 Bugbot 评论本质上是普通评审讨论串，因此使用 `gh` 进行分诊处理。跳过启动、等待或配置 Bugbot 的步骤。 |
| Cursor 云端智能体 | 如“子智能体字段”所述，`environment: "cloud"` 映射为 `Workspace: "branch"` 或 `"share"`。跳过需要 Cursor 云端仪表盘或云端机器的步骤。 |
| 内置 PR 工具 | 使用步骤中给出的代码托管平台命令，例如 `gh pr create`。这不算跳过，因此不需要写跳过说明行。 |
