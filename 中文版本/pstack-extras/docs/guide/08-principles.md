# 用原则名引导方向

pstack 内置了 24 条原则，每条都是一个独立的 skill。`/poteto-mode` 在每次多步骤任务开始前都会读取这些原则的索引，套用任务触发的条目，并在回复中点名用到了哪条原则、它改变了哪个决策。

原则不是用来直接调用的，而是用来报出名字、引导方向的。每个名字都指向一条智能体已经读过的完整规则，所以一句话就能比一整段指示更精准地把工作拉回正轨。

## 实战中怎么引导

比如智能体正准备在三个现有适配器之上再硬套一个新的：

```text
遵循 subtract before you add。先把过时的适配器删掉，再针对剩下的部分做设计。
```

比如它只因为构建通过了就宣称成功：

```text
遵循 prove it works。跑一遍真实的导入流程，把写入的记录给我看。
```

比如两次并行尝试正准备往同一个分支里写代码：

```text
遵循 separate before serializing shared state。每次尝试各自用独立的 worktree，不要加锁。
```

每句话都能生效，是因为名字背后的规则足够具体。智能体仍然必须在回复里说明这条规则改变了哪个决策。如果只引了原则名，却说不出背后改了什么决策，就说明它只是嘴上提了规则，并没有真照着做。

## 24 条原则速览

核心原则决定该做多少、什么时候该推倒重想：

- [Laziness Protocol](../../../pstack/principle-laziness-protocol/SKILL.md)：优先删除代码，只做能解决问题的最小改动。
- [Foundational Thinking](../../../pstack/principle-foundational-thinking/SKILL.md)：先定好核心数据结构，再写逻辑。
- [Redesign from First Principles](../../../pstack/principle-redesign-from-first-principles/SKILL.md)：把新需求当成从第一天起就存在那样融入设计。
- [Attack the Premise](../../../pstack/principle-attack-the-premise/SKILL.md)：当两次或以上修复都失败时，写下它们共同依赖的前提，在下一次修复前先直接验证这个前提。
- [Subtract Before You Add](../../../pstack/principle-subtract-before-you-add/SKILL.md)：先清掉冗余包袱，再往上叠加新东西。
- [Minimize Reader Load](../../../pstack/principle-minimize-reader-load/SKILL.md)：压平层级，减少读者需要在脑子里记住的隐含状态。
- [Outcome-Oriented Execution](../../../pstack/principle-outcome-oriented-execution/SKILL.md)：重写时直接向目标设计收敛，不要保留一次性的兼容过渡态。
- [Experience First](../../../pstack/principle-experience-first/SKILL.md)：优先保证用户拿到的结果，而不是迁就实现方便。
- [Exhaust the Design Space](../../../pstack/principle-exhaust-the-design-space/SKILL.md)：没有先例可循时，做出两三个互相竞争的原型来对比。
- [Build the Lever](../../../pstack/principle-build-the-lever/SKILL.md)：写出能干活或能举证的脚本，让评审人可以随时复跑。当智能体反复手工做同一件事时，让它把心里想要的工具或 skill 写出来。只要一个步骤每次都能用脚本按同样方式完成，就用脚本去做，把智能体留给需要做判断的环节。

架构原则决定状态、校验和兼容性该放在哪：

- [Model the Domain](../../../pstack/principle-model-the-domain/SKILL.md)：把反复出现的规则收拢进一个结构里，而不是散落在各处条件分支中。
- [Boundary Discipline](../../../pstack/principle-boundary-discipline/SKILL.md)：在边界处做校验，内部直接信任类型。
- [Type System Discipline](../../../pstack/principle-type-system-discipline/SKILL.md)：让非法状态在类型层面根本无法表达。
- [Make Operations Idempotent](../../../pstack/principle-make-operations-idempotent/SKILL.md)：让重试始终收敛到相同的最终状态。
- [Migrate Callers Then Delete Legacy APIs](../../../pstack/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)：在同一波改动里把调用方迁完并删掉旧 API。
- [Separate Before Serializing Shared State](../../../pstack/principle-separate-before-serializing-shared-state/SKILL.md)：先消除共享，再考虑加协调机制。

验证原则界定什么才算有效证据：

- [Prove It Works](../../../pstack/principle-prove-it-works/SKILL.md)：验证真实的产出物，而不是拿替代指标凑数。
- [Fix Root Causes](../../../pstack/principle-fix-root-causes/SKILL.md)：先复现并追到根因，再改代码。
- [Sequence Work into Verifiable Units](../../../pstack/principle-sequence-verifiable-units/SKILL.md)：把工作拆成小单元，每个单元都以一次验证收尾，再开始下一个。
- [Test Behavior, Not Implementation](../../../pstack/principle-test-behavior-not-implementation/SKILL.md)：只断言代码使用者能观察到的行为，这样行为坏了测试就挂，而内部实现改了测试依然能过。
- [Explain the Number](../../../pstack/principle-explain-the-number/SKILL.md)：在任何人相信或汇报一个测量数字前，先说清它的瓶颈在哪里，并排除测偏了的可能。[`/benchmark-checklist`](../../../pstack/benchmark-checklist/SKILL.md) 把这条原则拆成了七个问题，要求用真实运行结果来回答。

委派原则让并行工作不至于失控：

- [Guard the Context Window](../../../pstack/principle-guard-the-context-window/SKILL.md)：把大批量阅读交给子智能体，主对话里只留结论。
- [Never Block on the Human](../../../pstack/principle-never-block-on-the-human/SKILL.md)：可逆的工作直接往前推进，做完再呈现结果。

还有一条元原则：

- [Encode Lessons in Structure](../../../pstack/principle-encode-lessons-in-structure/SKILL.md)：同一条建议重复提醒过两次，就把它变成 lint、检查项或脚本。[`/correct`](../../../pstack/correct/SKILL.md) 会把这条原则应用到整个仓库，具体见[定制你自己的工作流](./09-make-it-yours.md#fix-the-environment-with-correct)。

不用死记这份清单。现在先扫一眼，等哪天撞见智能体干了这里某个名字本可以拦住的事，再回头翻。这套词表就是这么用熟的。

下一篇：[定制你自己的工作流](./09-make-it-yours.md)。
