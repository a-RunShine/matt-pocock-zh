---
name: principle-guard-the-context-window
description: "当上下文即将填满时适用：大段输出、长文件、重复读取、扇出式规划。把大块工作路由给子智能体；主线程只保留摘要，不留原始载荷。"
disable-model-invocation: true
---

# 守卫上下文窗口（Guard the Context Window）

**原因：** 上下文溢出会降低推理质量、产生压缩伪影，并让进展停滞。

**模式：**
- **控制阶段体量并限制范围。** 限制每个阶段处理的文件数，设定轮次预算，把机制本身消耗的成本算进去。
