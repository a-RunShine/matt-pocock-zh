---
name: principle-laziness-protocol
description: "在重构、评估 diff 大小，或忍不住想添加抽象、分层或信号透传时适用。优先考虑删除代码，以及能解决问题的最小改动。"
disable-model-invocation: true
---

# 懒惰协议（Laziness Protocol）

- **合并决策点。** 不要在多个地方重复做相同的判断。把它收拢到单一事实来源背后，并将结果作为简单的标志位传递。
- **最小化 diff。** 做能解决问题的最小改动。更少的代码行数胜过“优雅”的样板代码。
