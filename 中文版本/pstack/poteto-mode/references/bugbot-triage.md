# Bugbot 分诊（Bugbot triage）

当 Babysit playbook（`../playbooks/babysit.md`）处理 Bugbot 或自动评审评论时，使用本参考文档。目标不是默认忽略 Bugbot，而是停止把每一条评论都当成必须改代码的指令。

## 决策准则

行动前先对每条 Bugbot 讨论串进行分类：

- `fix`：评论指出了一个合理的正确性、安全性、隐私、数据丢失、认证、计费、迁移、幂等性、竞态条件或线上行为问题。在拥有该代码的最低层 PR 中修复它，然后回复提交 SHA 并解决（resolve）该讨论串。
- `dismiss`：评论符合已记录的低风险噪声模式，且当前代码/上下文证明该问题无需改动代码。回复简短理由并解决该讨论串。
- `ask`：评论属于新情况、高严重度、涉及安全/隐私/数据，或模棱两可。向用户询问，不要猜测。

拿不准时就问。跳过一条嘈杂的代码质量评论代价很低；漏掉一个真实的数据或安全漏洞代价很高。

## 已总结模式格式

后续新增模式请按此结构添加：

```markdown
### <short pattern name>

- Confidence: candidate | recurring | strong
- Skip when: <conditions that must be true>
- Do not skip when: <risk boundaries>
- Example signal: <phrases or code context that identify the pattern>
- Source: <PR/comment URL or short historical note>
```

出现一两个实例时用 `candidate`。经过多次真实驳回后改用 `recurring`。只有当模式范围窄、经过反复验证且低风险时才用 `strong`。

## 高频可跳过候选模式

### 有意为之的 UI 或设计系统视觉变更

- Confidence: candidate
- Skip when: PR 描述、截图、设计评审或附近代码已明确说明该视觉变更，且 Bugbot 评论只是在复述某个共享视觉默认值发生了变化。
- Do not skip when: 评论指向无障碍访问、焦点可见性、键盘导航、色彩对比度，或 PR 并未有意修改的组件 API 契约。
- Example signal: 关于焦点轮廓、按钮尺寸、间距或共享组件视觉默认值的评论，而作者回复了 "intentional" 或 "intended"。

### Bugbot 看不到的上层 stack 或 stack 内部使用

- Confidence: candidate
- Skip when: Bugbot 将某个导出、组件、辅助函数或文件标记为未使用，而当前托管平台的 PR 列表与 diff、上层 stack diff 或 PR 上下文显示它被 stack 中后续的 PR 使用。
- Do not skip when: 当前 PR 不属于某个 stack、该符号是公共 API，或无法验证所谓的上层使用。
- Example signal: "Exported component is never used"，且人类回复诸如 "used upstack"。

### 并行实现期间的临时重复代码

- Confidence: candidate
- Skip when: PR 有意复制一小段代码，以便让新路径与正在被删除、替换或验证中的旧路径并行存在。
- Do not skip when: 重复代码改变了安全、计费、数据访问、API 行为，或者抽成长期共享的抽象能明显降低风险。
- Example signal: "Significant duplication" 或 "duplicated validation logic"，且作者解释旧路径将被删除或该重复逻辑是有意保持局部的。

### 现有框架或组件不变量已覆盖该警告

- Confidence: candidate
- Skip when: 所担忧的问题已由共享组件、框架契约、类型不变量或当前 diff 及附近代码中可见的单一数据源保证。
- Do not skip when: 该不变量只是假定存在而未强制执行、依赖时序，或跨越了值可能发生分歧的异步/状态边界。
- Example signal: 在共享 popover 已强制限制视口边界时评论内部 popover 缺少 max-height，或对局部已检查的值与传入值来自同一数据源的可空值发出警告。

### 所有者声明的后续跟进或延后清理

- Confidence: candidate
- Skip when: PR 所有者明确表示这是已知的后续事项，当前 PR 并未使该行为恶化，且该评论不涉及高风险区域。
- Do not skip when: 智能体在没有所有者输入的情况下自行行动、问题属于中/高严重度的产品行为，或延后会导致合入新的回归问题。
- Example signal: "I'll worry about that later" 或 "we'll delete this eventually"。

### 自动撤回或明确标为误报的规则评论

- Confidence: recurring
- Skip when: 评论正文或后续 Bugbot 回复明确表示该发现已撤回、已合规或为误报，且智能体可以在本地核实相关规则。
- Do not skip when: 唯一证据只是人类对高风险问题在未作解释的情况下说了一句 "false positive"。
- Example signal: 文件命名规则评论的正文写明该文件已经合规。

## 默认询问（Ask by default）

即使先前的 PR 曾驳回过类似内容，也不要自动跳过以下类别：

- 安全、隐私、认证、计费、数据保留、训练数据以及权限边界相关的发现。
- 高严重度发现。
- 迁移、schema、幂等性、并发以及跨系统行为相关的发现。
- 所建议的修复很小，且在不改变产品意图的前提下明显能降低风险的评论。

历史数据表明，人类有时会驳回安全/数据流相关的评论。请把这类情况视为所有者的判断决定，而不是团队通用的跳过规则。

## 近期 babysit 中的候选经验

在 babysit 期间或之后，若发现看似对团队有用但尚未成熟的经验，追加到此处。待多个 PR 确认该模式后，优先将其提升到上面的章节。

### 手动重新实现浏览器原生行为

- Confidence: candidate
- Skip when: 几乎从不跳过。当 diff 用手动等价物替换浏览器原生行为时（原生 sticky → JS 定位克隆、原生滚动目标定位 → 转发 wheel/touch 事件、绘制顺序遮挡 → masks/clip-path），Bugbot 针对这类代码给出的逻辑错误发现一直都很准确。
- Do not skip when: 发现涉及此类代码中的事件转发缺口（wheel deltaMode、touch 平移、边缘滚动链、tap slop）、mask/clip 命中测试差异，或 observer 与 React 状态之间的时序竞态。默认按 fix 处理。
- Example signal: "masks do not affect hit-testing"、"overlay blocks wheel scroll"、"ignores deltaMode"、"runs in the IntersectionObserver callback before React applies state"。
- Source: 一个 sticky 遮挡 PR：六轮 Bugbot 扫描，约十八条发现，全部修复而未驳回。

### 契约测试漂移声明的验证成本极低——先跑测试

- Confidence: candidate
- Skip when: 切勿跳过验证本身；它只需一条命令的成本。当 PR 包含一个锁定协议或文档成段文字（prose）的契约测试（针对 SKILL.md 的正则、文档措辞快照），且 Bugbot 声称“测试不再与文档匹配”（或反之）时，在分类之前先在 PR 最新提交上跑一遍该测试。跑红即可从经验上证实该声明；跑绿则是可用于驳回回复的实锤反证。
- Do not skip when: n/a —— 这是一条验证捷径，不是驳回模式。注意，多轮后倾向驳回的经验法则在这里会误判：锁定成段文字的测试正是因为前几轮修复修改了成段文字才会发生漂移。
- Example signal: 在某个前序修复提交改写了被锁定段落的 PR 上出现 "Contract test omits the pre-fix wait"；在最新提交上跑测试恰好在被引用的断言处失败。
- Source: 一个锁定成段文字的 PR，经历了八轮 Bugbot 扫描；尽管前几轮全部修复并解决，第 7 轮的声明依然是真实问题。

### 同一 PR 后续提交中已修复的过时安全评审发现

- Confidence: candidate
- Skip when: 智能体安全评审（或类似工具）声称缺少鉴权/校验调用，而当前 PR 最新提交已经明确包含该精确防护（且附带测试），通常是在评审运行之后由后续加固提交加入的。
- Do not skip when: 所引用的辅助函数对讨论中的主体而言是空操作、检查运行在它所防护的副作用之后，或缺少对所声称主体的覆盖。
- Example signal: 报出 HIGH 级别的 "missing authorization check" 发现，而最新提交在副作用之前已经调用了完全相同的防护。
- Source: 一个 webhook 端点 PR，其加固提交晚于评审运行时间。

### 放宽刻意收窄的错误条件会掩盖真实错误

- Confidence: candidate
- Skip when: 某条发现要求将收窄的错误条件（特定的 `errno`、错误码或状态类别）放宽为兜底捕获，而这种收窄本身编码了真实区别。典型形态是以 `ENOENT` 为门控的依赖回退：“未安装二进制文件”与“命令运行并失败”是两种截然不同的情况。在任何非零退出码上重试，会把合法的失败（未找到、认证过期、网络错误）拿去跑一遍回退逻辑，然后报告回退的错误，从而掩盖真正的错误。
- Do not skip when: 收窄的条件漏掉了同一类别中的其他情况（另一种“二进制文件不可用”的 errno，如 `EACCES`；另一种传输层失败）、未处理的路径会丢失数据或留下部分状态，或者重试是幂等的且原始错误仍会被暴露出来。
- Example signal: "only retries when X fails with ENOENT … never tries the fallback even when a working Y exists"，指向的代码中回退本就是为缺失依赖而非失败操作准备的。
- Source: 一个 CLI 重命名 PR，其回退是为缺失二进制文件而非失败命令设计的。
