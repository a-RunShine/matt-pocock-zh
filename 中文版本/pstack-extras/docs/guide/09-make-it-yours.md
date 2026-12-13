# 定制你自己的工作流

poteto-mode 只是某一个人的工作风格。它底层的操作手册、路由机制和模型角色分工，换成你的风格也一样好用。本页介绍如何生成个人模式、沉淀单次会话的经验、修补仓库让智能体不再重犯老错、精简面向智能体的成段文字、编写专注的 skill，以及在信任一项 skill 改动之前先做好测试。

起步要比你想象的更轻。第一天不需要一堆 skill，甚至不需要整个插件。先直白地提需求，观察智能体在哪里掉链子，等同一个错误出现两次，再补一个 skill 或检查项。

## 用 `/automate-me` 生成你自己的模式

```text
/automate-me
```

你不用自己总结个人风格，因为 [`/automate-me`](../../../pstack/automate-me/SKILL.md) 会直接从你的历史记录里读出来。它会挖掘当前工作区里最近的对话记录，找出你在回复方式、委派习惯、验证标准、代码、成段文字和流程上的重复偏好，然后向你确认哪些模式真的代表你。接着它会通过 Cursor 内置的 `create-skill` 流程起草 `.cursor/skills/<your-name>-mode/SKILL.md`，把草稿过一遍 [`/unslop`](../../../pstack/unslop/SKILL.md)，并从一个 worktree 提一个 PR，让你像评审其他改动一样评审它。

只要你的习惯变了，随时可以再跑一次：

```text
/automate-me 用上次编辑以来的所有记录更新我的 mode skill
```

更新模式只挖掘这个 skill 上次改动之后的历史记录。你没有推翻的规则会原样保留，有新证据的规则会被修订，只有出现新模式时才会新增章节。

## 用 `/reflect` 沉淀单次会话的经验

刚完成一个让你有所收获的任务后，立即运行：

```text
/reflect 这次花的时间太长了。把我们学到的东西沉淀下来，下次别再重蹈覆辙。
```

[`/reflect`](../../../pstack/reflect/SKILL.md) 会阅读对话记录，只保留能改变未来智能体做法的教训，并把提议分成 `Accepted`、`Rejected` 和 `Backlog` 三类。在修改任何 skill 之前，它会等你批准。只有能真正改变未来决策的提议才值得批。某一次古怪的会话只是个例，不算规则。

## 用 `/correct` 修补仓库环境

当你一遍又一遍纠正智能体的同一个错误时，修复应该落进仓库里，而不是写进下一次提示词。按约束力从强到弱排序：

1. 用架构或更好的数据结构，让这个错误根本不可能发生。
2. 用类型系统拦住它，或者加一条 lint / CI 检查，并在报错信息里直接写明怎么修。
3. 用测试抓住它。
4. 写成文档或智能体规则。智能体跳过规则时什么都不会报错，所以这一档排最后。

人工评审不在清单里。让评审人在每个 PR 上反复揪同一个错，本身就是这里要解决的问题。[`/correct`](../../../pstack/correct/SKILL.md) 专门干这事：

```text
/correct 智能体老是直接调用数据库客户端，不走 repository 层
```

它会翻看最近的提交、回滚记录、评审意见以及解释变通方案的注释，然后把错误归成类别。一个错误出现两次才算成类。它会挑出最高频的几类，每类单独做一次提交，在能落地的最高层级把它堵死，并证明每条新加的检查都能抓出历史上真实犯过的错。它还会在智能体指令文件里维护一张对照表，把每条规则和对应的强制手段配对，这样没有任何强制手段兜底的规则一旦重复出现就会暴露出来。回复里会列出每个错误类别的证据、选定的层级，以及为什么更高层级行不通。

不带参数直接运行，它会自动从历史记录里找出错误类别。`/reflect` 和 `/correct` 各司其职：`/reflect` 从单次会话里提炼改进 skill；`/correct` 改造仓库，让一类错误再也回不来。当修复需要划定新边界时，可以配合 `/architect` 一起用。[并行推进多个项目](./07-overnight.md#run-many-projects-in-parallel) 里有一条提示词，可以在整个仓库里同时跑这两者。

## 用 `/no-prose` 精简面向智能体的成段文字

```text
/no-prose
```

[`/no-prose`](../../../pstack/no-prose/SKILL.md) 会审计范围内的非结构化面向智能体 Markdown 文件（`AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**` 以及架构文档），把能靠机械手段强制执行的要求编码成代码、类型、lint 或测试，并删掉那些代码或现有检查已经兜住的说明。如果还有成段文字留下来，它会按照 [Eval 操作手册](../../../pstack/poteto-mode/playbooks/eval.md) 跑一轮三组盲测消融实验，把没达到预设留存门槛的文字全部删掉。

`/correct` 和 `/no-prose` 各管一头：`/correct` 从智能体反复犯的错出发，把修复写进结构；`/no-prose` 自顶向下审计现有文档、规则和 skill，删掉过不了盲测消融的成段文字。

## 编写专注的 skill

当你已经明确知道要沉淀哪套工作流时：

```text
/poteto-mode 写一个用于验证本仓库数据库迁移的 skill
```

编写 skill 会命中 [编写或修改 skill 操作手册](../../../pstack/poteto-mode/playbooks/authoring-a-skill.md)，它会走 Cursor 内置的 `create-skill` 流程、校验 frontmatter 和链接，再通过「提 PR 操作手册」把结果发出去。面向智能体的成段文字比给人看的成段文字门槛更高，因为一句没用的话可能会变成将来某个智能体死板照搬的指令。让操作手册帮你把关，不要徒手写 `SKILL.md`。

有两种特殊情况各自有专用的生成器。如果一个 skill 需要实际驱动你的应用来证明行为，它属于验证型 skill，应改用 [`/create-verification-skill`](../../../pstack/create-verification-skill/SKILL.md) 和 [`/maintain-verification-skill`](../../../pstack/maintain-verification-skill/SKILL.md)。如果一个 skill 用模型检测器、形式化证明或其他验证器来检查代码的某项性质，它属于形式化验证 skill，应改用 [`/create-formal-verification-skill`](../../../pstack/create-formal-verification-skill/SKILL.md) 和 [`/maintain-formal-verification-skill`](../../../pstack/maintain-formal-verification-skill/SKILL.md)。[验证并交付](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) 对这两种都有详细介绍。

## 用 `/technical-writing` 按标准写文档

你要交付的成段文字不止有 skill。写文档、RFC、README、PR 描述和提交信息时：

```text
/technical-writing 评审一下这次 readme 的改动
```

[`/technical-writing`](../../../pstack/technical-writing/SKILL.md) 套用一套分层的写作标准，目标是让一个疲惫的工程师第一遍读下来就能看懂。它会先确定文档类型（教程、操作指南、参考手册或原理解释），再逐句打磨：谁在做什么、一句只讲一个意思、不留歧义。可以用它来评审你或智能体刚写完的文字，也可以在让智能体写文档前直接点名启用它。

## 盲测 skill 的改动

改一次 skill 会影响之后的每一场会话，所以要把它当成一次实验来测。采纳别人的 skill 也是同理：先确认它在你的实际工作上真的让智能体变强了，再留下来。

```text
/poteto-mode 对这次 skill 改动跑一遍 eval 操作手册。两个版本跑同一个任务，候选方保持盲测。
```

当一个 skill 总是漏掉某件事、而你已经知道它该怎么做时，把修改和评估放在同一个任务里：

```text
/poteto-mode 更新 review skill，让它能标出漏掉的数据库迁移，并对这次改动做评估。
```

一开始就要求做评估，能逼着改动保持诚实。顺着某一次糟糕会话写出来的修补，往往会过度拟合那一次场景；改得多了，skill 就会跑偏。评估能在改动合并前就把跑偏抓出来。

[Eval 操作手册](../../../pstack/poteto-mode/playbooks/eval.md) 是围绕一种失效模式设计的：观察者效应。一旦智能体知道自己在接受评测，表现就会失真。所以候选智能体拿到的都是经过清理的目录和看起来完全自然的任务，字眼里绝不出现「eval」或「candidate」，彼此也不知道对方的存在。由一名裁判在中性标签下给所有输出打分，而对指令链的遵循程度则根据候选智能体实际读取过哪些文件来评判，不听它自己怎么宣称。

在采纳裁决之前，自己把每一份输出都读一遍。如果你和裁判意见不一致，先怀疑评分标准，再怀疑自己的判断。

## 用 `/make-bot-ui` 搭建机器人界面

有一个场景专属 skill 是给 Grok Bot 用户准备的。[`/make-bot-ui`](../../../pstack/make-bot-ui/SKILL.md) 会搭一个小页面，点上面的按钮就能通过 webhook 触发机器人干活。比如，你可以像刷卡片一样刷过一条条评审队列，每次滑动都让机器人去处理那一项。你本机跑的一个服务保管着 webhook 的发送密钥，所以密钥永远不会暴露到浏览器或聊天记录里。这个 skill 也涵盖如何把页面通过 Tailscale 暴露出去。

**避坑提示：** 别因为某个 skill 正在闹脾气，就在任务做到一半时顺手改它。单独开一个 PR 修它，让手头的任务继续往前走。混在业务功能改动里的 skill 修改，评审时看不清楚，也没法做评估。

下一篇：[常用配方与避坑清单](./10-recipes-and-pitfalls.md)。
