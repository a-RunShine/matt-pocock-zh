# 在 Claude Code 中使用 pstack

pstack 的 skill 使用的是 Cursor 的命名方式。在 Claude Code 中，每次会话读取本文件一次，然后按照下表将 skill 中的每个 Cursor 名称映射为 Claude Code 对应项。`<pstack>` 指包含 `skills/` 和 `docs/` 的目录。如果某个 Cursor 字段在表中没有对应行，则将其舍弃并加以说明。切勿传入工具 schema 不接受的字段或取值。

## 工具映射

| Cursor | Claude Code |
| --- | --- |
| `Task` | `Agent` |
| `AskQuestion` | `AskUserQuestion`。在 `-p` 模式下该工具不可用，因此改为纯文本提问。 |
| 打开待办列表，或将步骤复制到待办列表工具 | 若当前会话提供 `TodoWrite` 则使用它；否则在回复中维护清单并在每个阶段更新。 |
| 运行另一个 pstack skill（`/name` 或“**name** skill”） | 使用 `Read` 读取 `<pstack>/skills/<name>/SKILL.md` 并按其执行。`Skill` 工具会拒绝大多数 pstack skill。当你让用户输入某个 skill 时，请写作 `/pstack:<name>`。 |
| `Grep`、`Glob` | 当会话没有 `Grep` 或 `Glob` 时，通过 `Bash` 运行 `rg`。 |

## 子智能体字段

| Cursor | Claude Code |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`、`comment-sicko` | `pstack:poteto-agent`、`pstack:comment-sicko` |
| `poteto-agent` 文件中的 `model:` 行 | 其中存放的是 Cursor 模型标识。每次通过 `Agent` 调用启动 `pstack:poteto-agent` 时，都应按“模型”表映射并传入 `model` 和 `effort`，确保该 Cursor 标识永远不会传给 API。 |
| `readonly: true` | `subagent_type: "Explore"`。由于它保留了 `Bash`，因此还需在简报中注明“不要编辑文件”，并在事后检查 `git status`。 |
| `readonly: false` | `general-purpose`。保留当前会话的 MCP 服务器。 |
| `environment: "cloud"` | `isolation: "worktree"`。指定工作智能体要检出的分支或提交。 |
| `environment: "local"` | 省略。 |
| `cloud_base_branch: <b>` | 告知工作智能体先检出 `<b>`。 |
| `run_in_background: true` | 省略。子智能体默认在后台运行，完成后会自动通知你。 |
| `resume` | 启动一个新的智能体，并将先前的结果粘贴到其简报中。 |
| `file_attachments` | 在简报中列出文件路径。 |

## 模型

| Cursor | Claude Code |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`，例如 `claude-opus-5-5-xhigh` | `model: "opus"` 和 `effort: "xhigh"`。`model` 仅接受 `opus`、`sonnet`、`haiku`、`fable`。去掉 `-fast`。 |
| `gemini-*` 或其他非 Claude 标识 | 省略 `model`，让智能体使用当前会话模型，并加以说明。 |
| `auto` 或 `inherit-parent` | 省略 `model`。 |
| `pstack-models.mdc` 规则（`~/.cursor/rules/pstack-models.mdc`） | `~/.claude/rules/pstack-models.md`。Claude Code 会在每次新会话时自动加载该文件，因此其角色配置行已在上下文中。如果不在上下文中，请读取该文件；如果文件或对应角色行缺失，则使用 skill 的默认标识。 |
| 角色取值 `<model> <effort>`，例如 `opus high` | `model: "opus"` 和 `effort: "high"`。 |

## setup-pstack

Claude Code 会在每次新会话时加载 `~/.claude/rules/` 下的所有 `.md` 文件，因此 `setup-pstack` 会将规则写入该目录。按以下步骤调整执行：

- 检测（Detect）：检测到的模型为 `Agent` 工具 schema 中列出的 `model` 取值，每个都搭配其 `effort` 取值中的一个。实际模型写作 `<model> <effort>`，例如 `opus xhigh`。由于 effort 位于最后一个词元，预算步骤可以按原样工作。
- 默认值（Defaults）：按上表映射每个默认标识：`claude-opus-5-5-xhigh-fast` 为 `opus xhigh`，`claude-opus-5-5-high-fast` 为 `opus high`，`claude-fable-5-2-high` 为 `fable high`，`gemini-4-neon-xhigh` 为 `inherit-parent`。
- 写入（Write）：写入 `~/.claude/rules/pstack-models.md`，不带 frontmatter，依次写入注释行、`# budget` 行，以及第 5 步中每个角色一行。覆盖整个文件。切勿将角色行写入 `CLAUDE.md` 或 `AGENTS.md`。

## 路径

| Cursor | Claude Code |
| --- | --- |
| `.cursor/skills/`、`~/.cursor/skills/` | `.claude/skills/`、`~/.claude/skills/` |
| `~/.cursor/plugins/`、`.cursor-plugin/plugin.json` | `~/.claude/plugins/`、`.claude-plugin/plugin.json` |
| `.cursor/rules/*.mdc`、始终生效的规则 | `CLAUDE.md`，当不存在 `CLAUDE.md` 时使用 `AGENTS.md`。Claude Code 从不读取 `.mdc` 文件。模型规则是例外，见“模型”一节。 |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | 当该文件存在时使用 `<pstack>/<path>`。插件随附了所有 skill、`docs/guide/` 和 `README.md`。直接读取本地副本，不要联网拉取。仅在用户需要链接时提供该 URL。 |
| `~/.cursor/projects/<slug>/agent-transcripts/` 下的会话记录 | `~/.claude/projects/<slug>/<session>.jsonl`。其中的 slug 是将工作区路径中的每个 `/` 和 `.` 替换为 `-` 所得，例如 `/Users/you/proj` 对应 `-Users-you-proj`。该目录下直接存放的最新 `.jsonl` 即为当前会话。其 `<session>/subagents/` 目录存放子智能体会话记录。仅读取当前工作区的目录。 |

## 仅限 Cursor 的功能

Claude Code 没有 Cursor Automations、Bugbot、Cursor 云端智能体或内置 PR 工具。当某个步骤需要其中之一时，在回复中单写一行 `Skipped in Claude Code: <step>. <reason>.`，然后继续下一步。不要停下、不要询问、不要重试。如果后续步骤需要被跳过步骤产生的输出（例如 URL 或密钥），请留一个占位符并在该行中说明名称。

| Cursor | Claude Code |
| --- | --- |
| Cursor Automations：例程（routines）、`update_state` 例程调用、`api2.cursor.sh/automations` webhook、例程唤醒，以及 `SendToUser` 密钥请求 | 用上述说明行跳过。 |
| Bugbot | GitHub PR 上的 Bugbot 评论本质上是普通评审讨论串，因此使用步骤中给出的代码托管平台命令进行分诊处理。当 PR 没有 Bugbot 检查或评论时，跳过启动、等待或配置 Bugbot 的步骤。 |
| Cursor 云端智能体 | 如“子智能体字段”所述，`environment: "cloud"` 映射为一个 worktree。跳过依赖云端智能体本身的步骤，例如其仪表盘状态或云端专属机器。 |
| 内置 PR 工具 | 使用步骤中给出的代码托管平台命令，例如 `gh pr create`。这不算跳过，因此不需要写跳过说明行。 |
