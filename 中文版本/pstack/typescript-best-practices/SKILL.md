---
name: typescript-best-practices
description: "TypeScript 最佳实践。在读取或编辑任何 .ts 或 .tsx 文件时使用。"
paths: ["**/*.ts", "**/*.tsx"]
disable-model-invocation: true
---

# TypeScript 最佳实践

先应用 **type-system-discipline** 原则 skill。

| 规则 | 摘要 |
|------|------|
| 可辨识联合（Discriminated unions） | 用 `kind` 字面量判别字段为变体建模，使不可能的状态无法被表示。不要用一堆可选字段拼成大杂烩对象。 |
| 品牌类型（Branded types） | 用 `& { readonly __brand: "X" }` 为原始类型打上品牌标签，防止混用。在边界处校验一次。品牌只能来自执行校验的类型守卫（`input is AgentId`），绝不能来自 `as`。 |
| 构造式建模（Constructive modeling） | 把类型结构设计成非法值根本无法构造出来的样子。非空用 `[T, ...T[]]`，偶数长度用 `[T, T][]`，时间范围用 `start` 加 `duration`。既不是靠运行时守卫，也不是空想细化类型（refinement types）。 |
| 最简全函数类型（Simplest total type） | 只要对 `T[]` 的所有操作都是全函数，就保留 `T[]`。只有当宽松类型迫使调用处写出 `!`、强制类型转换或“绝不应该发生”的异常抛出时，才收紧为 `NonEmpty<T>`。 |
| 用 `unknown` 代替 `any` | 外部数据一律视为 `unknown`。 |
| Schema 优先于手写守卫 | 在手写逐属性检查的类型守卫之前，优先使用仓库已有的运行时 schema 库，并从 schema 推导类型（例如 `z.infer`）。 |
| 禁止 `as` 强制转换 | 每一个 `as` 都是潜伏的运行时崩溃。只有在校验之后才可做类型收窄或断言转换。 |
| 类型收窄优先级 | 判别字段 switch > `in` 运算符 > `typeof`/`instanceof` > 用户自定义类型守卫 > `as`。 |
| 类型守卫 | 必须真正校验所声称的条件。一个说谎的守卫比 `as` 更糟糕，因为它把 bug 藏在“看起来很安全”的名字后面。守卫命名采用 `isX` 或 `hasX`。 |
| 穷尽性检查 | 在默认分支中内联 `const _exhaustive: never = x;`，这样新增变体时编译器会报错。 |
| 用 `satisfies` 代替 `as` | 校验值是否符合类型，同时不放宽字面量类型。 |
| 边界校验 | 在数据进入的边界处解析为具名领域类型。`Record<string, unknown>`（无论怎么拼写）只停留在那次解析处。内部代码直接信任类型。参见 **boundary-discipline** 原则 skill。 |
| 从 schema 派生类型 | 在声明新接口之前，先考虑 `Pick`/`Omit`/`Parameters`/`ReturnType`/`Awaited`/`typeof`。 |
| 对象参数 | 传对象而不是位置参数，让参数顺序自成文档。热路径（每帧渲染、分词器、解析器）除外。 |
| 真实测试 | 能直接跑的就不要 mock。优先使用框架真实的测试原语并配合泄漏/可释放资源检查，并在运行中的构建产物里验证 UI。只 mock 本地无法运行的部分。 |
| 结构化遥测 | 优先使用结构化日志诊断，带上足够通过 id 排查问题的上下文。发布代码中不要留 `console.log`。 |

示例见 `references/patterns.md`。
