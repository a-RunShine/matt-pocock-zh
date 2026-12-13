---
name: how
description: "用于解答「X 是如何工作的」、修改前的代码走查，以及归属/放置/分层问题（「这段代码该放哪」「哪个包拥有它」「这一层对不对」）。解释子系统架构、运行时流程和上手心智模型。问动机时请用 why。"
disable-model-invocation: true
---

# How

探索代码库以回答「X 是如何工作的？」这类问题。

如果范围存在歧义，先说明你的理解并开始探索。用户可以随时纠正方向。

## 1. 解释

生成一个只读的通用子智能体，在一次遍历中完成探索与解释：在 Cursor 中使用 `Task` 配合 `subagent_type: generalPurpose` 和 `readonly: true`，在 Claude Code 中使用 `Agent`（`subagent_type: general-purpose`），在 OpenCode 中使用 `task`（`subagent_type: general`），在 Codex 中使用 `spawn_agent`。如果你的 harness 没有子智能体工具（例如未装扩展的 Pi），则由你自己完成探索与撰写。将用户的问题和以下指令交给它：

> 你正在为一位高级工程师撰写架构说明。请探索代码库并写一份说明，让不熟悉该领域的高级工程师读完后能够建立起扎实的心智模型。他们应当足够理解架构，从而自信地开始在其中开展工作。你对代码库拥有只读权限。

## 2. 呈现

呈现该子智能体的输出。为了清晰度或结合对话上下文做轻微编辑是可以的。不要大幅重写。
