---
name: poteto-help
description: 引导用户完成 pstack 配置、使用 /poteto-mode，以及为任务挑选合适的 skill、剧本或原则。输入 /poteto-help 加上问题即可使用。
disable-model-invocation: true
---

# Poteto help

回答用户关于 pstack 的问题，给出一句可直接发送的提示词，并附上答案来源文件的链接。对于求助类问题，不要直接动手干活。用户问的是「怎么做」，而运行一次 pstack 会消耗真实 token，因此让他们自己决定何时发送提示词。

如果消息本身是在请求执行任务（例如「用 pstack 修这个 bug」），那它就不是求助问题。请阅读 [`poteto-mode`](../poteto-mode/SKILL.md)，按其流程完成任务，并只提一次开启 Custom Mode 可以让它持续生效。

本文件将问题映射到存放答案的 skill 与指南页面。细节以那些文件为准。在引用某个目标文件前先读取它，当它与本映射表不一致时以目标文件为准。这里的链接指向已安装的插件内部路径，用户可能无法直接打开，因此请同时为用户提供该文件的公开地址：`https://github.com/cursor/plugins/blob/main/pstack/` 加上其路径。

## 弄清用户的需求

从消息和上下文中推断需求。如果问题已经点明了具体场景（例如「哪个 skill 用来审查 PR？」），直接跳到对应章节。如果需求仍不明确，只提一个包含以下选项的多选题，然后仅回答用户选中的那一节：

- 完成初始化配置
- 用 `/poteto-mode` 开始任务
- 为特定场景挑选 skill
- 修复跑偏的任务
- 定制我自己的 pstack

检查会影响回答的当前状态，仅在确实影响时才提及：

- 缺少 pstack 设置文件（Cursor 中为 `~/.cursor/rules/pstack-models.mdc`，Claude Code 中为 `~/.claude/rules/pstack-models.md`，其他 harness 中为 `~/.agents/pstack-models.md`）意味着用户尚未运行 `/setup-pstack`，此时每个角色都会使用默认模型。
- 项目中没有 `verify-*` skill 或其他应用 harness，意味着智能体没有脚本化的方式来驱动应用。当问题涉及证明改动有效时，提及 `/create-verification-skill`。
- 项目中没有形式化验证 skill，意味着测试覆盖不到的属性没有得到检查。当问题涉及竞态条件、不变量或其他测试很少触及的情况时，提及 `/create-formal-verification-skill`。如果项目中已有该 skill 且它覆盖的代码在其记录的最后同步提交之后发生过变更，当问题触及该代码时提及 `/maintain-formal-verification-skill`。

当模型规则缺失且此事相关时，询问用户是否现在就为每个角色挑选模型和推理预算。在用户刚上手、问题涉及配置或成本，或者回答取决于具体运行哪些模型时，这件事才相关。每次对话最多问一次。如果需求也不明确，将两个问题一起提出，并给出两个选项：

- 现在配置：把 `/setup-pstack` 发给他们输入，同时回答他们的问题。
- 稍后再说：回答他们的问题，并补充一句在运行 `/setup-pstack` 之前所有角色都将沿用默认模型。

## 完成初始化配置

1. 在聊天中输入 `/add-plugin pstack`，或从侧边栏的 Customize 安装。在 Cursor 之外，运行 `npx skills add backnotprop/pstack` 并挑选所需的 skill。
2. 运行 [`/setup-pstack`](../setup-pstack/SKILL.md)。它会询问推理预算、为每个角色映射模型并写入一条规则。该规则对新建对话生效。随后，除非项目里已经存在，否则它会分别提议一次为项目生成验证 skill 和形式化验证 skill。
3. 带着 `/poteto-mode`、明确目标以及可判通过或失败的检查条件开始一个真实任务。

仅安装插件不会改变任何行为，直到用户主动调用某个 skill。只有 `/setup-pstack` 会根据用户的自然语言自动加载。细节见 [README](../../README.md) 和[指南第 1 页](../../docs/guide/01-setup.md)。可以主动提出参照 [`references/prompting.md`](references/prompting.md) 帮他们润色第一条提示词。

如果用户担心成本，说明 token 消耗在哪里以及如何省钱。pstack 会在子智能体和评审面板上消耗额外 token。重新运行 `/setup-pstack` 并选择更低的预算或更便宜的模型即可。将角色设为 `auto` 或 `inherit-parent` 会沿用当前对话的模型，当对话本身跑在 Auto 或较便宜的模型上时就能省下 token。缩短评审面板列表也会减少运行的子智能体数量（列表中每项对应一个）。把 `/poteto-mode` 留给真正需要严谨度的工作。

pstack 是为 Cursor 构建的，但也支持在 Claude Code 中通过 `/plugin marketplace add cursor/plugins` 再 `/plugin install pstack@cursor-plugins` 安装。在 Claude Code 中，每个命令都会带上 `pstack:` 前缀，例如 `/pstack:poteto-mode`。详见 [Claude Code 适配器](../../docs/harness/claude-code.md)，它会映射 Cursor 的命名，而依赖 Cursor 专属功能（如 Bugbot 或 Automations）的步骤会带一行说明跳过。

本镜像中的 skill 也可通过 `npx skills add backnotprop/pstack` 在其他 harness（Claude Code、Codex、Pi、OpenCode 等）中运行。[`poteto-mode`](../poteto-mode/SKILL.md) 的 Harness 章节将 Cursor 的子智能体、提问、转录和设置路径映射到了各 harness 自身的路径。Custom Modes 和 `/loop` 是 Cursor 专属功能。

## 用 `/poteto-mode` 开始任务

`/poteto-mode` 会将任务匹配到对应的剧本，把剧本步骤复制到待办列表中，并在步骤需要时调用其他 skill。一条好的提示词只需说明目标和完成判据，不要罗列 skill 列表，因为手写顺序往往会漏掉或打乱剧本原本保留的步骤。帮用户措辞前先阅读 [`references/prompting.md`](references/prompting.md)。[指南第 2 页](../../docs/guide/02-poteto-mode.md)中有具体示例。

`/poteto-mode` 是否持续生效取决于用户的启动方式：

- 在 `/poteto-mode` 上按 Enter 只会将该 skill 附着到当前这一条消息上，随着对话推进它会逐渐淡出。
- 在 Mac 上按 Option+Enter、在 Windows 上按 Alt+Enter，或在 skill 条目上选择 Use as Mode，会将其设为 Custom Mode。它会持续留在每一轮的上下文中直到用户退出该模式，且不会干扰日常闲聊轮次。
- Cursor 文档列出了 Agents 窗口和 CLI 中的 Custom Modes。在其他环境下，每次新任务都用 `/poteto-mode` 开头。

涉及此问题时可附上 [Cursor 的 skills 文档](https://cursor.com/docs/skills)。在对话中途说「new task」会让该模式重新匹配一个新剧本。`/poteto-mode` 自身剧本步骤启动的子智能体已经使用了 `poteto-agent`。如果想让你自己启动的子智能体也保持同样风格，请用 `subagent_type: "poteto-agent"` 启动它。

## 挑选 skill

默认答案始终是 `/poteto-mode`，它会在步骤需要时自动运行大多数其他 skill。只有当用户明确想要比剧本更多或更少的能力时，才直接点名单个 skill。推荐前先阅读该 skill，并给出一条示例提示词。

| 用户想要 | Skill |
|---|---|
| 严谨地完成任何非琐碎任务 | [`/poteto-mode`](../poteto-mode/SKILL.md) |
| 在动手前确认智能体已经理解了目标和问题 | [`/in-your-own-words`](../in-your-own-words/SKILL.md) |
| 在发送前把提示词改写得更有深度而非更冗长：加入顶尖专家会补充的内容、原始素材与方法以及外部校验；只返回提示词而不执行任务 | [`/sharpen`](../sharpen/SKILL.md) |
| 学习所构建事物的专业术语（包括跨领域借用的术语，且每条引用来源均经核验），并用这些术语重写自己的描述 | [`/reframe`](../reframe/SKILL.md) |
| 了解现有代码如何运作，或新代码应放在哪里 | [`/how`](../how/SKILL.md) |
| 了解代码为何如此设计，或某个数字的由来 | [`/why`](../why/SKILL.md) |
| 用通俗语言理解某次改动或某个子系统 | [`/teach`](../teach/SKILL.md) |
| 回溯自己在某个主题上的近期工作 | [`/recall`](../recall/SKILL.md) |
| 用通俗文字和小型可视化图表总结自用户上次发言以来本对话的变化，列出所有等待用户拍板的事项且仅凭回复即可决策 | [`/ketchup`](../ketchup/SKILL.md) |
| 像 `/ketchup` 一样总结，但输出为带字幕的幻灯片短视频，并在下方附上等待决策的文字清单 | [`/ketchup-video`](../ketchup-video/SKILL.md) |
| 了解一个小 diff 可能在自身之外破坏什么 | [`/blast-radius`](../blast-radius/SKILL.md) |
| 在编写跨函数边界的代码前确定类型与模块形状 | [`/architect`](../architect/SKILL.md) |
| 对同一份简报发起多次尝试，并将最佳方案合并为一 | [`/arena`](../arena/SKILL.md) |
| 作为云端智能体分片并行运行检查，或让多个工作器竞速 | [`/swarm`](../swarm/SKILL.md) |
| 让不同模型审阅 diff 并试图找出漏洞 | [`/interrogate`](../interrogate/SKILL.md) |
| 在存在低成本本地测试时以测试驱动方式修复 bug | [`/tdd`](../tdd/SKILL.md) |
| 将 TypeScript 规则应用于 `.ts` 或 `.tsx` 工作 | [`/typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| 在评审前由未编写注释的审阅者剥离多余注释 | [`/no-comments`](../no-comments/SKILL.md) |
| 清除成段文字中的 AI 腔调 | [`/unslop`](../unslop/SKILL.md) |
| 按规范撰写文档、RFC、README、PR 描述或提交信息 | [`/technical-writing`](../technical-writing/SKILL.md) |
| 用大白话把上一条回复再讲一遍 | [`/bro`](../bro/SKILL.md) |
| 为智能体提供脚本化的方式驱动应用并证明行为 | [`/create-verification-skill`](../create-verification-skill/SKILL.md) |
| 让验证 skill 及其功能地图重新与当前应用对齐 | [`/maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| 对测试难以触及的竞态、不变量或其他属性进行形式化验证 | [`/create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| 在被覆盖的代码变更后让形式化验证重新对齐，并判断失败是漂移还是 bug | [`/maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| 将 TLA+ 模型或 Lean 4 证明展示为 Mermaid 图表，并标出到达每处规则破坏或未证缺口的最短路径 | [`/statechart`](../statechart/SKILL.md) |
| 在汇报或采纳性能数字前对其做把关核验 | [`/benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| 运行大型或跨模块改动，或离开电脑后回来再审阅的改动 | [`/figure-it-out`](../figure-it-out/SKILL.md) |
| 在运行期间维护决策日志，并在事后复盘审阅 | [`/show-me-your-work`](../show-me-your-work/SKILL.md) |
| 为每个角色挑选模型和推理预算 | [`/setup-pstack`](../setup-pstack/SKILL.md) |
| 将用户自己的工作习惯草拟为个人模式 skill | [`/automate-me`](../automate-me/SKILL.md) |
| 将已结束任务的经验教训转化为 skill 的修订 | [`/reflect`](../reflect/SKILL.md) |
| 阻止智能体在此仓库中重复犯同样的错误 | [`/correct`](../correct/SKILL.md) |
| 审计面向智能体的成段文字，将可强制执行的规则替换为代码与检查，并通过盲测消融裁剪其余文本 | [`/no-prose`](../no-prose/SKILL.md) |
| 构建通过 webhook 唤醒 Grok Bot 的按钮页面 | [`/make-bot-ui`](../make-bot-ui/SKILL.md) |
| 熟悉 pstack 的整体用法 | `/poteto-help` |

如果同级中某个 skill 目录未列在表中，读取其 frontmatter 并根据 `description` 进行路由。`principle-*` 目录见下方「剧本与原则」一节。

容易混淆的对比：

- `/how` 解释代码在做什么；`/why` 解释原因；`/teach` 运行其中之一或两者并用通俗语言讲清结果。
- `/arena` 给每个工作器相同的简报并合并各自最佳部分；`/swarm` 把工作拆分成多个分片或竞速，最后汇总成一份报告。
- `/interrogate` 审查 diff 本身；`/blast-radius` 寻找 diff 之外的破坏点，并证明使该改动安全的那一个核心事实。
- `/recall` 跨近期对话重建上下文；`/ketchup` 仅涵盖本对话自用户上次发言以来的变化。恢复某一个特定对话或分支属于 Session pickup 剧本。
- `/figure-it-out` 设计单次严谨运行；Autonomous run 剧本则持续驱动单个任务直到满足完成条件。
- `/correct` 从反复出现的智能体错误出发并将修复编码化；`/no-prose` 自顶向下审计现有文档、规则与 skill，并删除未通过盲测消融的成段文字。

不属于 pstack 的内容：

- `/deslop`、`control-cli` 和 `control-ui` 来自 `cursor-team-kit` 插件。
- `/loop` 和 `/create-skill` 是 Cursor 内置功能。
- pstack 没有 `/orchestrate` skill。如果斜杠菜单里出现了 `/orchestrate`，说明是其他插件提供的。

## 剧本与原则

剧本是 `/poteto-mode` 内部的步骤清单，而不是独立 skill，因此没有斜杠命令。在 `/poteto-mode` 中描述任务就会自动匹配一个剧本，而以下短语会直接点名对应剧本：

- 「babysit this pr」或「check on pr 123」运行 Babysit。它会把 PR 推到可合并状态并停在那里；除非用户要求 merge、land 或 ship，否则不会执行合并。
- 「land the stack」运行 Shipping。
- 「take over this branch」运行 Session pickup。
- 「pause safely」运行 Pause safely。
- 「full autopilot on this queue」运行 Autopilot-full；「autopilot, don't merge」运行 Autopilot-stack。
- 「run the eval playbook」运行 Eval。

如果未开启 `/poteto-mode`，诸如「babysit this pr」这样的短语可能会转而触发 Cursor 自带的同类 skill。[`poteto-mode`](../poteto-mode/SKILL.md) 的 Playbooks 章节列出了全部剧本。[指南第 6 页](../../docs/guide/06-verify-and-ship.md)涵盖发起、看护与合并 PR。

pstack 没有专门的规划 skill，Cursor 的 Plan Mode 可以与它配合使用。对于跨阶段或堆叠 PR 的工作，向 `/poteto-mode` 请求计划会运行[多阶段计划剧本](../poteto-mode/playbooks/multi-phase-plan.md)，该剧本只写计划不直接实现。对于设计类问题，Prototype 剧本或 `/architect` 会先用代码把问题定下来。

原则是单条规则的 skill，`/poteto-mode` 会读取并在回复中引用它们。用户很少直接调用某条原则，而是直接用原则名称来纠偏，例如「apply prove it works. show me the real output.」。输入 `/principle-<name>` 仍可按需加载。[指南第 8 页](../../docs/guide/08-principles.md)列出了所有原则。

## 修复跑偏的任务

| 现象 | 修复方式 |
|---|---|
| 几轮之后模式就不再起作用了 | 当时是用 Enter 启动的。改为以 Custom Mode 启动，或每次新任务都用 `/poteto-mode` 开头。 |
| 提了一个问题却被当成上一个任务的下一步 | 开头说「new task」，或说明这一轮不需要该模式。 |
| 新选的模型没有生效 | `/setup-pstack` 生成的规则只对新对话生效。请开一个新对话。 |
| 运行花费比预期高 | 见「完成初始化配置」一节关于成本的段落。 |
| 某个 skill 没有自动加载 | 只有 `/setup-pstack` 会根据用户的自然语言自动加载。其余 skill 只有在用户输入它们或 `/poteto-mode` 运行它们时才会加载，而且它不会运行所有 skill。 |
| 并行智能体互相覆盖了改动 | 给每个智能体分配独立的 worktree，或把它们作为云端智能体运行，每个云端智能体各自拥有一台机器。 |
| 过夜任务一直在跑但什么都没完成 | `/loop` 需要一个可判通过或失败的检查条件，而不是持续时长。见[指南第 7 页](../../docs/guide/07-overnight.md)。 |
| 回复仅凭构建通过就声称成功 | 要求展示真实命令、操作流程、存储值或性能剖析结果。这就是 prove-it-works 原则。 |

对于跑偏的任务，[`references/prompting.md`](references/prompting.md) 中有一句话纠偏技巧。[指南第 10 页](../../docs/guide/10-recipes-and-pitfalls.md)列出了更多常见陷阱与值得复制的配方。

## 定制我自己的 pstack

- [`/automate-me`](../automate-me/SKILL.md) 根据用户自己的历史记录草拟个人模式 skill，与 `/poteto-mode` 配合使用。
- [`/reflect`](../reflect/SKILL.md) 在会话结束后把经验教训转化为需要用户批准的 skill 修订。
- `/poteto-mode write a skill for <workflow>` 会运行 skill 编写剧本；eval 剧本可以对 skill 改动做盲测。
- 修复表现异常的 skill 时应单开一个 PR，不要混在它出错的那个功能开发 PR 里。

[指南第 9 页](../../docs/guide/09-make-it-yours.md)涵盖了以上每一项。

## 回复格式

首句直接给出答案。最多在代码块中给出一条示例提示词——如有合适条目，从 [`references/recipes.md`](references/recipes.md) 改编——然后附上该文件的链接。除非用户要求查看完整映射表，否则保持回复简短。
