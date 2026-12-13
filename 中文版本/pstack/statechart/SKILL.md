---
name: statechart
description: "用 TLC 检查 TLA+ 模型或检查 Lean 4 证明，并将其绘制为 Mermaid 图表。针对 TLA+ 报告最短缺陷路径；针对 Lean 4 报告大白话引理依赖图、证明树、缺口、失败步骤、原生代码与自定义公理。用于 /statechart。"
disable-model-invocation: true
---

# Statechart

用操作者自己的语言，画出 TLA+ 系统如何在状态之间流转，或 Lean 4 证明是如何展开的。

## 运行方式

`scripts/statechart` 会使用 Node 22.18 至 22.x、Node 23.6 及以上版本、Bun 1.1.5 及以上版本，或 Deno 2.0 及以上版本来运行 `scripts/statechart.ts`。在原生 Windows 上，请使用 Node 22.18 至 22.x 或 Node 23.6 及以上版本运行 `node --disable-warning=ExperimentalWarning <skill dir>/scripts/statechart.ts`。第一个位置参数用于选择 TLA+ 模式或 Lean 4 模式。在两种模式下，`--out DIR` 都必须是新目录或空目录。

### TLA+ 模型

在仓库之外的临时文件夹中工作，编写 TLA+ 规约及其配置，然后运行：

```sh
<skill dir>/scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

首次运行 TLA+ 会通过 mise 安装 TLC 和 Java，需要联网。`--tactics` 仅适用于 `.lean` 文件，传给 `.tla` 输入时会以退出码 2 退出。

### Lean 4 证明

针对固定在 Lean `v4.34.1` 的 `.lean` 文件，或没有 `lean-toolchain` 的独立 `.lean` 文件运行：

```sh
<skill dir>/scripts/statechart FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

- `THEOREM` 接受完整的声明名称，或 `FILE.lean` 中唯一的带点后缀名称。不安全（unsafe）的声明和非定理（non-theorem）定义会以退出码 2 退出。
- 将 `--out` 指向仓库之外的临时文件夹，以免图表留在你的工作区中。若不指定 `--out`，输出会写入 `FILE.lean` 同级目录下的 `<short-theorem>-proof`。
- `--view FILE` 会将大白话视图模块应用到 `lemmas.mmd` 和 `proof.mmd`。
- `--tactics` 会在 `proof.mmd` 的方框内显示原始 Lean 策略（tactic）行。
- `--config` 仅适用于 TLA+ 规约，传给 `.lean` 输入时会以退出码 2 退出。
- 工具链查找顺序：先检查 `LEAN_SYSROOT`，再从包根目录检查 `PATH` 中的 `lean` 和 `lake`，最后检查固定版本为 `v4.34.1` 的 `mise` `http:lean` 安装。解析出的每个二进制文件都必须报告 `v4.34.1`。其他任何版本固定或版本号都会以退出码 2 退出。
- 在 Lake 包上运行时会就地调用 `lake setup-file`。`lake setup-file` 会写入已被 git 忽略的 `.lake/` 文件夹，且在包没有 `lake-manifest.json` 时可能会创建该文件。请先将 Lake 包复制到临时文件夹中，以免 `.lake/` 留在你的工作区中。

## TLA+ 工作流

### 编写规约

- 将操作者认同的每条规则写成一个 `INVARIANT`。规则可以检查屏幕显示、结果、存储的值或消息。按需添加规则所需的变量，绝不要为了使规则成立而削弱规则。
- 将 `Next` 写成多个动作的析取，例如 `YouPressPlay \/ YouPressStop`。否则 TLC 会把每一步都命名为 `Next`。
- 没有任何后续步骤的状态会违反 `NoDeadlock`，即使它是合法的终止状态。如果某个 `INVARIANT` 或 `PROPERTY` 已经使用了 `NoDeadlock`，则规则名为 `CHECK_DEADLOCK`。请在 `Next` 中添加一个空操作的终止状态动作，例如 `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`，并在 `step()` 中为其标注标签。

### 选择 TLA+ 图表

将操作者的状态标签、箭头标签、阶段、颜色和标题放入 `--view FILE` 模块中。其导出的 `state(vars)` 决定了图表形态：

- 返回字符串会绘制扁平图表：`export const state = (v) => (v.paid ? "Paid" : "Paying");`
- 返回数组会绘制父状态：`export const state = (v) => v.main.split(".");`
- 返回对象会为每个键绘制一个并行区域：`export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

用操作者能看到或关心的表述来标注状态，例如「Paying」或「Lease held, write pending」，不要带变量名。在 `vars` 中，TLA+ 序列是从 1 开始索引的对象，因此 `v.pc[1]` 即为 `pc[1]`。集合则是数组。

导出 `step(action, from, to)`，根据 TLC 动作名以及步前和步后的 `vars` 为箭头标注标签。写出操作者看到发生了什么，例如「you press play」或「the connect fails」，不要包含代码或 TLA+ 动作名。当两个动作产生相同的图表转换时，给它们相同的标签，使它们共用一条箭头。

当某一步需要条件时，用操作者的语言将其附加在方括号中，例如 `you press play [while the file loads]`。在并行区域图表中，省略针对其他区域的括号条件——命令会自动添加其他区域条件（如 `[when Offline]`），而自定义方括号会覆盖它们。当一个未标注的值决定目标状态时，在标签中写明结果，例如「the roster read fails」。

视图还可以导出三个可选属性：

- `group(vars)` 返回阶段名称。当某个图表状态背后的模型状态属于不同分组时，该图表状态不着色。
- `colors` 将每个分组名映射到 `blue`、`orange`、`purple`、`yellow`、`teal`、`tan` 或 `pink`。
- `title` 设置图表标题。

让 `state()`、`group()` 和 `step()` 仅依赖于它们的参数。命令对每个模型状态最多调用一次 `state()` 和 `group()`，对每一步最多调用一次 `step()`，并将这些结果同时复用于图表和 `report.md`。

图表会省略停留在同一个状态标签内部的步骤。当操作者必须看到此类步骤时，请拆分状态标签。

尽量将箭头数控制在 20 条或更少。首先合并 `state()` 标签：合并行为相似的值，去掉操作者不需要的细节（例如返回值不改变任何东西的进行中调用）。保留每一个缺陷路径状态和每一个标记。绝不要把 `breaks` 状态变成 `mayBreak`，也不要合并违反不同规则的状态。如果图表仍然过于拥挤，可从 `step()` 返回 `null` 以隐藏不需要的步骤，例如全局重置或重复箭头。隐藏步骤时请遵守四条规则：

- 保持每个图表状态都能从起始状态通过箭头到达。
- 为每个在模型中可以迈出一步的图表状态保留至少一条出向箭头。
- 对一条箭头背后的所有步骤，要么全部隐藏，要么全不隐藏，以免缩小其条件范围。
- 在交接说明中列出被隐藏的步骤。

### 阅读 TLA+ 报告

- 当某个图表状态背后的所有模型状态都违反某条规则时，该状态标记为 `breaks`；当只有部分模型状态违反时，标记为 `mayBreak`。图例（Legend）会列出每个标记所违反的规则，并将多条规则合并到同一个标记上，因此在交接说明中要写明哪个状态违反了哪条规则。在并行区域图表中，当包含某个状态的所有区域状态组合都能违反规则时，该状态会获得标记。当某个组合能违反规则且其中没有任何状态带有标记时，该组合中的每个状态都会获得标记。
- TLC 会在已违反规则的状态之后继续探索，因此图表会包含缺陷发生后的状态，且无界模型可能会一直运行下去。请保持常量较小或添加 `CONSTRAINT`。
- 使用 `VIEW` 或 `SYMMETRY` 时，TLC 会将等价状态折叠为一个代表状态。箭头可能会指向该代表状态，而非该步实际到达的状态，这种情况会在 `report.md` 中注明。
- TLC 会检查超出 `CONSTRAINT` 或 `ACTION_CONSTRAINT` 边界的状态上的规则，但不会继续探索它们，也不会检查它们是否死锁。仅当最短缺陷路径终止于某个越界状态时，图表才会绘制该状态，且 `report.md` 会给出该路径。TLC 也会在被 `ACTION_CONSTRAINT` 排除的步骤之后检查规则，即使存在另一条路径也能到达下一状态。仅当最短缺陷路径以被排除的步骤结尾时，图表才会绘制该步骤。
- 命令会以单 worker 模式按原样配置运行 TLC。当某条规则被违反时，它会去掉该规则并重新运行 TLC，直到没有规则被违反为止。首次违反之后的重跑会在达到 100,000 个不同状态时停止。如果某次重跑触发该上限或因错误停止，`report.md` 会在「Rules not checked」下清单列出被跳过的规则，图表则不对其作标记。这些规则可能成立也可能被违反。要检查它们，请从配置中移除已违反的规则或缩小模型规模。由于上限模块会改变 TLC 的变量顺序，`PROPERTY` 重跑可能会返回不同的反例。
- `tlc.out` 保存了按原样配置运行 TLC 的输出。当图表省略了某条被违反规则的缺陷路径时，`tlc-RULE.out` 保存了找到该路径的那次运行的输出。当 Java 使用 `-XX:+UseParallelGC` 运行且 TLC 重复其第一条警告时，`tlc.out` 只会记录该警告一次，因为 TLC 在 `-tool` 输出中省略了重复项。

## Lean 4 工作流

单次运行会详细化（elaborate）一次 `FILE.lean`，并将最多四个文件写入 `--out`：

- `lemmas.mmd` 绘制定理依赖 `flowchart TD`，上限为 60 个节点。每个引理以其文档字符串摘要开头（按词或子句边界截断），下方是其短名称，图例注明 `Arrows mean uses`。实线边仅跨越编译器辅助项。带 `via def` 的虚线边跨越用户定义、opaque 项或归纳类型（inductive）。粗边追踪最短未证明路径。
- `proof.mmd` 在定理包含策略步骤时绘制证明树 `flowchart TD`，上限为 40 个块。方框省略类型和绑定器前导，并去除嵌套分支中重复的父级前缀（如 `mp.`）。它们会将标准 Lean 情况标签 `mp`、`mpr`、`inl`、`inr`、`zero`、`succ`、`nil`、`cons`、`true` 和 `false` 译为大白话。不带 `--tactics` 时，方框省略原始策略脚本，只显示结论、新增局部假设、调用的引理和结果：`Proven`、`Unproven gap (sorry)`、`Failing step`、`Open goal` 或 `Depends on unproven gap`。
- `report.md` 列出审计结论、最短未证明路径、完整公理列表、未截断的假设、各块的目标与策略脚本、引理陈述以及限定在目标定理范围内的 Lean 诊断信息。
- `facts.json` 存储来自 `scripts/lean/Extract.lean` 的 `format: 1` JSON。

### 编写 Lean 4 视图

在 `--view FILE` 模块中放入大白话标题、结论摘要、分组名称和分支描述：

- `title` 为字符串或 `{ lemmas?: string, proof?: string }`。
- `lemma(info)` 返回大白话字符串、`{ label, group?, hide? }`、`null`（用于隐藏干净的辅助引理）或 `undefined`。
- `group(info)` 返回用于替换原始模块名的大白话子图标题、`null` 或 `undefined`。
- `branch(info)` 为证明树节点返回大白话字符串或 `{ label, detail? }`。`info` 携带稳定的 `id` 值（如 `"root"` 和 `"root.0"`），以及 `goal`、`newHyps`、`tactics`、`lemmas`、`status`、`caseTag`、`rawCaseTag`、`depth`、`isRoot`、`isLeaf` 和 `times`。当 `times > 1` 折叠了具有不同目标的分支时，`info.goal` 为 `""` 且 `info.newHyps` 为空。
- `caseLabel(tag, info)` 为拆分分支返回大白话边标签，或返回 `undefined`。

编译器强制执行三条可靠性（soundness）规则：

- 视图绝不能隐藏目标定理、任何包含 `sorry` 或失败步骤的节点、任何自定义公理、任何原生计算节点，或任何依赖于未证明缺口或公理的引理。如果视图试图隐藏其中之一，命令会以退出码 2 退出。
- 视图绝不能更改信任类别，或把未证明分支变成绿色。状态类别、红色或琥珀色图形、粗边以及信任徽章始终来自 Lean 事实。
- 当视图隐藏干净的辅助引理时，编译器会跨过它桥接传递依赖边，保留所有公理以使 `checkAxioms` 仍与 `Lean.collectAxioms` 一致，并在图表图例和 `report.md` 中记录隐藏数量。

### 退出码与信任边界

- 退出码 `0` 表示已闭合的证明，且最多使用了 `propext`、`Classical.choice` 和 `Quot.sound`。
- 退出码 `1` 表示审计发现问题：`sorry`、目标定理中的失败步骤、未解决的目标、未受检查的原生代码（如 `native_decide` 或 `Lean.ofReduceBool`），或自定义公理。
- 退出码 `2` 表示参数无效、`--view` 导出错误或违反可靠性规则、不支持的 Lean 版本固定、带有 `module` 标头的文件、缺失或有歧义的定理，或 `checkAxioms` / `checkTree` 不变量检查失败。
- 退出码 `130` 或 `143` 表示 `SIGINT` 或 `SIGTERM` 终止了运行、杀死了 worker 进程组，且未写入任何文件。

策略提取会详细化包代码，因此 Lean 图表用于解释证明，不能替代独立构建或公理验证关卡。

## 展示图表

对于 TLA+，以 `mermaid` 代码块形式展示 `chart.mmd`；对于 Lean 4，先展示 `lemmas.mmd`，并将 `proof.mmd` 作为可选的下钻详情。

对于 TLA+，图表预算为按原样配置由 TLC 计数的 500 个状态。超过 500 个状态时，命令只绘制缺陷路径；若没有规则被违反，则不写入 `chart.mmd`。但它仍会检查每条规则，且 `report.md` 会给出状态数和每条缺陷路径。缩小模型即可绘制完整状态图。

当操作者要求提供图片，或图表过大不适合以文本阅读时，按 `references/render.md` 使用 Pele 渲染图表。除非操作者要求，否则不要使用其他渲染器。

## 交接

将每张图表、其 Mermaid 文本以及重新生成文件到新 `--out` 文件夹的命令交给操作者。

- 对于 TLA+，每条缺陷附带一行说明，写明规则、操作者对该规则的陈述句，以及来自 `report.md` 的编号路径。说明模型遗漏了什么，以及 `--view` 隐藏了哪些步骤。
- 对于 Lean 4，先给出大白话引理图表 `lemmas.mmd`，并将 `proof.mmd` 作为可选的下钻详情。列出 `report.md` 中的每条未证明路径和退出结论，并注明 `--view` 隐藏的任何辅助引理。

当 TLA+ 模型描述真实代码时，将每条缺陷路径作为测试或现场复现针对真实代码逐一重放，每个动作对应一步。如果缺陷并未发生，在你能证明相反结论之前，应将模型视为有误。
