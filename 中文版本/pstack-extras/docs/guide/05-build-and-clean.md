# 构建改动并清理 diff

所有构建类剧本都遵循同一条纪律：说出你观察到的现象，让剧本自己去要求证据。本页说明每种常见构建任务该在提示词里写什么，以及保持 diff 易于评审的清理习惯。

## 把已知信息写进构建剧本的提示词

缺陷修复的提示词要说明症状，并要求先复现：

```text
/poteto-mode 这个命令在重试后会输出两条记录。先复现，再修复并验证。
```

新功能的提示词要说明目标行为，以及哪些部分绝对不能变：

```text
/poteto-mode 添加一个 --json 标志。纯文本输出必须逐字节保持一致。两种格式都要验证。
```

重构的提示词要先锁定行为，再调整结构：

```text
/poteto-mode 把解析逻辑合并到一个模块中，行为零变化。先记录当前输出，改完后证明输出未变。
```

性能问题的提示词要给出实测数据，而不是主观印象：

```text
/poteto-mode 在这个夹具上启动耗时 1.8 秒。做一次追踪，修复实测出来的根因，给我看前后对比。
```

这些提示词会分别路由到对应的剧本（[缺陷修复](../../../pstack/poteto-mode/playbooks/bug-fix.md)、[新功能](../../../pstack/poteto-mode/playbooks/feature.md)、[重构](../../../pstack/poteto-mode/playbooks/refactoring.md)、[性能问题](../../../pstack/poteto-mode/playbooks/perf-issue.md)），剧本会自动补齐你没写出来的步骤：修复前先复现、实现前先明确数据结构、重构前先锁定行为、优化前先做性能剖析。

如果要持续优化某一个指标，可以使用 [Hillclimb 剧本](../../../pstack/poteto-mode/playbooks/hillclimb.md)。给它指标、目标值和最少尝试次数，它就会用冻结的测量 harness 每次只验证一个假设，循环推进：有提升就保留，其余全部回退。

两个性能剧本都会对数据运行 [`/benchmark-checklist`](../../../pstack/benchmark-checklist/SKILL.md)。性能问题剧本会核查基线及之后的每一个数字，Hillclimb 剧本会在冻结 harness 前先核查它。[验证与交付](./06-verify-and-ship.md#vet-a-measured-number-with-benchmark-checklist) 会说明什么时候需要你自己手动输入该命令。

有时你想在动任何修复之前先查清根因。对于正在发生的实时症状（如内存泄漏、空闲时 CPU 空转或界面显示异常），[运行时取证剧本](../../../pstack/poteto-mode/playbooks/runtime-forensics.md) 会对运行中的进程插桩排查；对于已经采集好的性能剖析文件，[追踪取证剧本](../../../pstack/poteto-mode/playbooks/trace-forensics.md) 会读取该产物并将热点帧映射回源码。两者都只输出诊断结论，不做修复：

```text
/poteto-mode 这是启动缓慢时采集的 cpuprofile。告诉我时间花在哪里、对应哪些源码行。先不要修复。
```

## 用 `/tdd` 先写失败的测试

当一个缺陷有低成本的本地测试路径时，整条提示词可以只需要两个词：

```text
/tdd 实现
```

在已有上下文中这就够了。[`/tdd`](../../../pstack/tdd/SKILL.md) 会写出能按预期原因失败的最小测试，然后编写修复代码，再重跑测试。如果写测试需要搭建庞大的 harness 或脆弱的 mock，该 skill 会直接说明，并改用最接近的可执行检查。当直接跑真实命令能提供更强证据时，不要强行写测试。

## 按名称加载 TypeScript 规则

[`typescript-best-practices`](../../../pstack/typescript-best-practices/SKILL.md) 将类型系统原则转化为具体规则：可辨识联合、边界处使用 `unknown`、穷尽分支处理、从 schema 推导类型。它不会自动加载，因此当任务涉及 `.ts` 或 `.tsx` 文件时，需要显式输入 `/typescript-best-practices`。

## 提交前先做清理

[提 PR 剧本](../../../pstack/poteto-mode/playbooks/opening-a-pr.md) 会在每次提交前对 diff 运行 `/deslop`，而 `poteto-mode` 会对 PR 描述和提交正文应用 [`/unslop`](../../../pstack/unslop/SKILL.md)。`/deslop` 位于 `cursor-team-kit` 插件中，不在 pstack 里。如果你没有安装它，用大白话要求同样效果即可：删掉复述代码逻辑的注释、无依据的防御性判断、死掉的兼容路径以及无关改动。

对于成段文字，`/unslop` 接受一个目标对象以及你附带的额外规则：

```text
/unslop 处理 README 的改动，不要用破折号
```

用久了你会形成自己的简写习惯。即便是像 `unslop 一下，写紧凑点` 这样简短的提示词，这个 skill 也能准确理解意图。

## 用 `/no-comments` 剥离多余注释

注释需要单独过一遍，而且不能交给写下它们的那个智能体。作者总会像你维护自己的注释一样为注释辩护。因此在送审之前，把它们交给一双全新的眼睛：

```text
/no-comments 检查这个 diff
```

[`/no-comments`](../../../pstack/no-comments/SKILL.md) 会派出 [comment-sicko](../../agents/comment-sicko.md)——一个只读评审员，它的保留清单很短：许可证头、公共 API 的文档注释、解释代码本身无法表达内容的外部链接，以及由无法改造的外部依赖强加的特殊行为。其余注释一律删除。你自己代码里的反直觉之处拿不到豁免权：这类注释会被标成重构标记，`/no-comments` 会对认可的标记从根因上做重构修复。当某条注释声称存在某种约束（例如“不要删除”）时，该 skill 会提议把这个约束编码成类型、测试或 lint 规则。无论哪种情况，注释都会被移除。

三者的分工值得理清：`/deslop` 清理代码里的废料，`/unslop` 清理成段文字里的废料，`/no-comments` 则把注释交给没写过这段代码的评审员来审。

**常见误区：** 清理不是可有可无的润色。夹杂着流水账注释和无用防御代码的 diff 在评审者眼里就是半成品，而多余的代码往往藏着下一个缺陷。只要觉得 diff 有点注水，就在提交前说一句 `deslop 一下`，别等评审指出来再改。

下一篇：[验证与交付](./06-verify-and-ship.md)。
