### Worktree 与模拟器清理

1. 拍摄快照并审计。先记录 `df -h /`，然后运行 `scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]`（principle-build-the-lever）。不传 `-b` 时，它会相对 `origin/HEAD` 检查 `MERGED` 状态，因此当 PR 指向其他分支时，应传入 `-b origin/<branch>`。脚本从 `git worktree list` 读取路径，绝不手写路径，因为手写的 `myrepo-worktrees/x` 会漏掉位于 `.cursor/worktrees/myrepo/x` 的目录（principle-encode-lessons-in-structure）。它会按体积、创建时间、合并状态、未提交改动、PR 状态以及最近一次触碰它的对话对每个 worktree 分类，并给出建议归类。扫描对话记录较慢，可放到后台执行。
2. 归类只是建议，不是删除许可。真正权威的依据是置顶和活跃中的对话（principle-prove-it-works）。从用户或侧边栏获取这份集合，逐一核对每个候选对象。这个工具曾把用户置顶的一个 worktree 标成 `safe`，因此以置顶集合为准。
3. 删除前核实使用情况。对于每一行 `verify-recent-chat`，或任何存疑的条目，派发子智能体去读取对话记录，报告该对话是否置顶或仍在进行中，以及它触碰了哪些 worktree（principle-guard-the-context-window，对话记录体积很大）。置顶对话会通过后台子智能体在兄弟 worktree 里生成 arena 和复现树，即便这些名字从未出现在侧边栏里，它们也处于使用中。按 Subagents 一节的说明，为每个子智能体挑选合适的推理级别。
4. 遇到不可逆损失时暂停。`wip:N` 表示有 N 处已追踪文件的未提交修改。先展示 diff 并取得决定，因为删除干净的 worktree 还能从分支恢复，而未提交的工作一旦删掉就彻底没了。`scratch:N` 是未追踪的临时文件，可以安全丢弃，但要列出文件名。按 Autonomy 原则，干净、已合入且未在使用的 worktree 可直接推进；`wip` 和使用中的则必须暂停。
5. 清理已确认的集合。逐个路径执行 `git worktree remove --force <path>`。如果目录因存在被忽略的构建产物而残留，执行 `rm -rf` 删掉它，再运行 `git worktree prune`。分支引用仍然保留，因此不会丢失任何提交。最后再看一次 `df -h /` 并重新列出 worktree 确认。
6. 模拟器与其他空间回收项。模拟器通常是第二大空间占用源。可执行 `xcrun simctl --set testing delete all`（XCTestDevices 克隆体）、`xcrun simctl delete unavailable`，以及先 `xcrun simctl runtime list` 再用 `runtime delete <id>` 删除旧版 runtime。需要释放更多空间时再看：Xcode 的 `DerivedData` 与 `iOS DeviceSupport`、`~/Library/Application Support/Cursor`（`state.vscdb.backup`，以及 `snapshots/roots/<root>`，其中以你作为工作区打开过的文件夹命名的 `<root>` 会不断膨胀）、包管理器缓存（pnpm、uv、brew、yarn）。只清理用户未声明保留的缓存。

这是唯一一个会删除用户状态、且没有代码评审替你兜底的 playbook，因此上述关卡就是评审本身。

**回复内容：**清理前后的 `df -h /` 对比与释放的空间、已清理的 worktree，以及每个保留项的一行原因说明（正被哪个对话使用，或存在未提交工作）。
