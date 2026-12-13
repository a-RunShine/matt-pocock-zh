# 配置 pstack

本页将带你安装插件、选择 pstack 使用的模型，并运行你的第一个任务。整个配置过程只需一条命令加一次简短对话。

## 安装插件

在 Cursor 对话框中运行：

```text
/add-plugin pstack
```

Cursor 会确认插件已安装完成。

在 Claude Code 中，先运行 `/plugin marketplace add cursor/plugins`，再运行 `/plugin install pstack@cursor-plugins`。Claude Code 会为插件命令加上前缀，因此本指南中的每条命令在那里都需要带上 `pstack:` 前缀，例如 `/pstack:setup-pstack`，它会将模型规则写入 `~/.claude/rules/pstack-models.md`。其他差异请参阅 [Claude Code 适配器](../harness/claude-code.md)。

## 选择模型

运行：

```text
/setup-pstack
```

[`/setup-pstack`](../../../pstack/setup-pstack/SKILL.md) 会检测你可用的模型、询问你的推理预算，向你展示各个角色（代码委派、判断、评审小组），并询问你的偏好。按提示回答即可。它会写入 `~/.cursor/rules/pstack-models.mdc`，这是一份所有 pstack skill 都会读取的精简规则文件。

默认配置与 `large` 预算一致。代码、成段文字与判断均使用 `xhigh` 推理强度的 Opus 5.5，评审小组与 swarm worker 使用 `high` 推理强度。没有任何角色会运行在 `xhigh` 之上。在评审小组之外，只有当你为某项任务显式点名 Fable 5.2，或 Opus 5.5 针对同一份任务简报连续两次未通过检查时，才会启用 Fable 5.2。`medium` 会将每个角色下调一档，`small` 会下调两档，两者消耗的 token 都更少。

你只需覆盖自己在意的配置。规则文件中未列出的角色会沿用 skill 的默认设置。若想恢复默认值，删掉该角色对应的那一行即可。重新运行 `/setup-pstack` 时，凡是与默认值不同的角色配置都会保留。当默认值发生变更时，变更前写入的规则文件仍会锁定旧默认值，直到你再次运行 `/setup-pstack`。重新运行时，它会替换能识别的旧默认值、告知你替换了哪些，并保留你的其他选择。如果想取消它无法识别的锁定，先删除该角色的那一行或删掉整个规则文件即可。

你可能想知道使用 Auto 时会发生什么。将某个角色设为 `inherit-parent` 或 `auto` 后，pstack 会省略子智能体的 `model` 字段，从而让子智能体继承父对话的模型。这两个值含义相同，都不是模型 slug。对于评审小组角色，其取值是一个列表，每个条目会运行一个子智能体，因此列表长度决定了评审小组的规模。配置流程同时会设置 `swarm workers`，它是每个 `/swarm` worker 的默认模型，除非某场竞速为每个分支单独指定了模型。

## 接受验证建议，或先跳过

在配置末尾，`/setup-pstack` 会在你的项目中查找能验证应用行为的手段，例如 `verify-*` skill 或现有的 harness。如果两者都没找到，它会提出一次建议，询问是否用 [`/create-verification-skill`](../../../pstack/create-verification-skill/SKILL.md) 生成一个。

如果你同意，它会创建 `.cursor/skills/verify-<app>/`，这是一个项目级 skill，用来教智能体像真实用户一样操作你的应用。交付前它会先验证一次，确保该 skill 能正常工作。如果你拒绝，配置流程会直接继续。你随时可以自己运行 `/create-verification-skill`。详见[验证与交付](./06-verify-and-ship.md#create-a-project-verification-skill)。

如果你刚接触 pstack，建议选择同意。能自行检查工作成果的智能体会一直推进到检查通过为止；做不到这一点的智能体则会把每次结果都交回给你手动验收。在本指南的所有内容中，验证 skill 的回报最高。

接着，如果项目中还没有形式化验证 skill，配置流程会再提出一次建议，询问是否用 [`/create-formal-verification-skill`](../../../pstack/create-formal-verification-skill/SKILL.md) 生成一个。测试只检查别人想到要写的用例，而形式化验证 skill 会在给定范围内对所有情况验证代码的某项核心性质（例如「同一个任务绝不会同时运行两次」）。当你的代码涉及并发、重试、状态机或解析器——这类一旦出错代价高昂、且普通测试很难触及故障场景的逻辑时，建议选择同意。否则可以先拒绝，以后有需要再运行。详见[验证与交付](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill)。

配置完成后，请新开一个对话。模型规则仅对新会话生效。

## 控制成本

pstack 会在子智能体和评审小组上消耗额外的 token，这是换取严谨性的代价。如果想减少开销：

- 重新运行 `/setup-pstack`，选择更小的推理预算或更便宜的模型。主对话用强模型、代码角色用更便宜快速的模型，是一种不错的搭配。
- 将角色设为 `auto` 或 `inherit-parent`，使其沿用当前对话自身的模型。
- 缩短评审小组列表。每个条目都会运行一个子智能体。
- 把 `/poteto-mode` 留给真正需要严谨把关的工作。细小且一目了然的改动不需要它。

## 运行你的第一个任务

挑一件真实但小巧的事，像向同事描述那样把它写出来：

```text
/poteto-mode add a --json flag to this command. text output stays byte-identical. verify both.
```

留意待办列表。最前面几项是从匹配到的作战手册复制进来的步骤——针对上面这条提示词，匹配到的是 Feature 作战手册。

接下来你可以像平常一样继续追问。如果想让 `/poteto-mode` 在整个对话期间保持开启，在 `/` 菜单中选中它时按 Option+Enter（Mac）或 Alt+Enter（Windows），而不是直接按 Enter。这样会将其设为[自定义模式（Custom Mode）](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode)，在退出前每轮对话都会保留在上下文中。自定义模式可在 Agents Window 和 CLI 中使用。直接按 Enter 只会将该 skill 附加到单条消息上，随着对话推进它会逐渐淡出。

下一篇：[通过 `/poteto-mode` 路由工作](./02-poteto-mode.md)。
