<p align="center">
  <img src="assets/readme/style-04.svg" alt="Matt Pocock 的 agent skills 中文译本 · 书呆子版头图" width="100%">
</p>

Matt Pocock 与 `backnotprop/pstack` 写的一套 agent skills，让 AI 编程智能体按固定流程干活：写 spec、拆 ticket、跑 TDD、审代码、交接会话，以及多模型竞技场、状态图验证与工程原则约束。这里是中文译本，与上游逐文件对齐，中英目录并排放着，方便对照。

## 规模（仅上游镜像）

| 99 | 778 | 0 |
|:--:|:--:|:--:|
| 个 skill | 个文件 | 处漂移 |

## 五个分类

| 分类 | 数量 | 做什么 | 入口 |
| --- | :--: | --- | --- |
| 工程 Engineering | 20 | 日常写代码：需求、spec、ticket、TDD、review、排错 | [中文版本/engineering](中文版本/engineering/README.md) |
| 生产力 Productivity | 7 | 不限于代码的工作流：访谈、交接、教学、写文档 | [中文版本/productivity](中文版本/productivity/README.md) |
| 进行中 In Progress | 8 | beta，随时会变，别急着依赖 | [中文版本/in-progress](中文版本/in-progress/README.md) |
| 杂项 Misc | 4 | 自用但少用的小工具 | [中文版本/misc](中文版本/misc/README.md) |
| pstack | 60 | 来自 `backnotprop/pstack` 的工作流（`poteto-mode` 等）、形式化验证与工程原则集 | [中文版本/pstack](中文版本/pstack) |

前四个分类的点名录在各自桶的 README 里，`pstack` 直接按目录名浏览，这里不重复列 99 行。

`pstack` 配套中文文档与角色定义单独放在 `中文版本/pstack-extras/`（不参与 skill 安装）：
- 使用指南（11 篇）：[中文版本/pstack-extras/docs/guide/README.md](中文版本/pstack-extras/docs/guide/README.md)
- Harness 适配说明：[Antigravity](中文版本/pstack-extras/docs/harness/antigravity.md) · [Claude Code](中文版本/pstack-extras/docs/harness/claude-code.md)
- 配套子智能体定义：[poteto-agent](中文版本/pstack-extras/agents/poteto-agent.md) · [comment-sicko](中文版本/pstack-extras/agents/comment-sicko.md)

<p align="center">
  <img src="assets/readme/sec-buckets.svg" alt="四个分类的索引：工程、生产力、进行中、杂项" width="100%">
</p>

## 独立扩展技能

另有三个独立扩展：`design-principles`、`project-goals`、`empirical-research`。根据 Lauren Tan 的公开介绍独立编写了英文兼容版和完整中文译本，不冒充原作者原版，也不计入上面的上游镜像统计。

[扩展技能一览、来源、调用示例与安装方法](扩展技能/README.md)

## 第一次来，先试这三个

- **ask-matt**：不知道该用哪个 skill 时问它，它会根据你的场景推荐，不用自己从 99 个里挑。
- **tdd**：红-绿-重构，一次一小步，先写出失败的测试。
- **handoff**：把当前对话整理成一份交接文档，交给另一个智能体接着做。

## 装到本地

中文版不是 npm 包，装法就是「把目录放进去」：

```bash
git clone https://github.com/a-RunShine/matt-pocock-zh.git
```

然后把 `中文版本/<分类>/<skill>` 整个目录拷进你所用智能体的 skills 目录，比如 `中文版本/engineering/tdd`。每个 skill 目录自带它需要的文件，不用挑。

<p align="center">
  <img src="assets/readme/sec-install.svg" alt="安装三步：克隆仓库、拷进 skills 目录、先试 ask-matt" width="100%">
</p>

## 附：编码规范模板

`CODING_STANDARDS/` 下有三份可以直接拷进项目使用的规范模板：TypeScript、Python、Java。它们不是 Matt Pocock skill 的内容，是调研结论的归纳；每条事故都是示例，照抄前必须换成你项目里真实的那次。

## 译文怎么保证没跑偏

```bash
python scripts/verify_zh.py
python scripts/verify_extensions.py
```

一次跑完这些检查：五个桶的 skill 一一对齐、frontmatter 能被解析、`name` 与目录同名、`openai.yaml` 键结构、旧术语残留、协议字符串计数、beta 提示、三个脚本的语法。独立扩展校验另外检查中英文文件对应、名称、来源声明和目录链接。全绿才算数，红了会打印文件和原因。

<p align="center">
  <img src="assets/readme/sec-verify.svg" alt="校验成绩单：8 项检查全绿，四桶对齐、文件对应、frontmatter、name 同名、openai.yaml、旧术语、协议字符串、脚本语法" width="100%">
</p>

## 目录结构

```text
中文版本/     ← 上游镜像译文，五个桶的全部 skill
英文版本/     ← 上游原文，只读参照，不要手改
扩展技能/   ← 独立扩展，中英兼容版并排（不参与上游镜像统计）
CODING_STANDARDS/  ← 编码规范模板，供拷进别的项目
docs/         ← wiki 记忆、术语规则、审计结论
scripts/      ← 校验与部署脚本，只读，不改译文
实操/         ← 亲手跑 skill 留下的产物，随时可删
```

## 维护边界

- 上游基线：
  - [mattpocock/skills](https://github.com/mattpocock/skills)：`main@6f7f783`（2026-11-25），对应前四个桶（版本号落后于 `main`，别拿发布标签当基准）。
  - [backnotprop/pstack](https://github.com/backnotprop/pstack)：`main@a1940ee`（2026-12-13），对应 `pstack/` 桶（`skills/`）与 `pstack-extras/`（`docs/` 与 `agents/`）。
- 上游更新后：先说清楚改了什么，再同步翻译；只重译有变化的文件，不在旧译文上打补丁。
- 有些地方是有意偏离（比如模板里给人填的标题占位符允许本地化），都记在 `docs/wiki/`，别当成误译修回去。
- 下面这些一律保持英文，因为它们要被程序读：frontmatter 的 `name`、分诊标签、tracker 协议行、脚本输出的 `BLOCKED:`。

## 出处

译文对应上游 [mattpocock/skills](https://github.com/mattpocock/skills) 与 [backnotprop/pstack](https://github.com/backnotprop/pstack)，版权归各自原作者所有。

发现译错或有更顺的说法，欢迎开 issue（走分诊），也可以直接发 PR（走评审）。译文 PR 请对照 `AGENTS.md` 的「翻译不变量」自查：`name`、分诊标签、tracker 协议行、代码围栏内的命令一律不译，术语以 `docs/wiki/rules/2026-10-27-terminology.md` 为准。

<p align="center">
  <img src="assets/readme/sec-footer.svg" alt="不知道从哪开始，就问 ask-matt" width="100%">
</p>
