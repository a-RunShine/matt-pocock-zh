### 编写或修改 skill

**你对这个 skill 的行文风格（voice）负责。**

1. 使用你的 skill 编写工具：在 Cursor 中用内置的 **create-skill**，在其他环境中使用 Anthropic 的 `skill-creator`。如果两者都没有，遵循 agentskills.io 上的 Agent Skills 格式。
2. 校验 skill：frontmatter 必须包含 `name` 和 `description`，引用的文件必须存在，跨 skill 链接必须能解析。
3. 如果属于结构性改动则补充测试用例；如果是主观性规则则跳过。
4. 运行 **Opening a PR**。

拿不准时就删。只保留真正能改变决策的成段文字。直接告诉它要做什么，省掉原因解释；只有当规则缺少理由会让人困惑时才做解释。语气要与适用范围相匹配。按照 **encode-lessons-in-structure** 原则 skill，指向结构化的信息源（类型定义、README、配置文件）。通过路径委派给其他 skill，不要重复复述其内容。遇到反复出现但尚未沉淀的工作流 → 提议新建一个 skill。

**回复：** skill 摘要、关键设计决策、校验说明。
