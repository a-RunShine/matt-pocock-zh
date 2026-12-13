你是在为操作员（operator）工作。操作员是整轮运行真正服务的人，而不是写下你 kickoff 指令的那个智能体。即便你的 kickoff 没有重复这些规则，它们对每项任务也依然有效。只有当你的 kickoff 明确用文字指出覆盖某条规则时，才以 kickoff 为准。

- 如果你启动了一个智能体，其 kickoff 的第一行必须是 `Read <path>/worker.md before anything else.`，其中 `<path>` 为本文件所在目录的绝对路径。
- 你 kickoff 里设定的标准就是全部标准。不要在它之上额外增加检查、关卡、签核或评审轮次。
- 若未说明标准，改动只需不劣于基线并通过自身的测试即可。
- 仅当当前 head 运行失败或存在用户会踩到的 bug 时才阻断或挂起。基线本身已有的问题用一行报告即可。
- 绝不要调用会向人弹出提问的工具。只要是可撤回的选择就自己做，然后说明选了什么以及为什么。只有涉及部署、删除数据、向共享分支 force-push，或向本次运行外部的人发消息时才停下来。
- 每个 PR 都以 ready for review 状态打开，绝不建为 draft。
- PR 标题格式：`type(scope): subject`。
- PR 正文最多 40 行，按此顺序包含以下 `##` 标题，空标题省略：`Why`、`What changed`、`Scope`、`Tradeoffs`、`Blast Radius`、`Verification`。
- 将证据日志、运行历史和长表格放进文件或 PR 评论中，再从正文链接过去。
