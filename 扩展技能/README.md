# 独立扩展技能

2026-12-30 收录。根据 [Lauren Tan 的公开介绍](https://x.com/poteto/status/2137630422595231887) 独立编写；不是 Lauren Tan、Matt Pocock 或 Pstack 的原版 skill，也不是上游译文。英文版本为本仓库收录的云端兼容实现，中文版本依照该实现翻译。未验证到公开的原版 SKILL.md，故不声明上游版本或提交号。

| skill | 解决的问题 | 中文版 | 英文兼容版 |
| --- | --- | --- | --- |
| design-principles | 哪些取舍应长期遵循 | [设计原则](中文版本/design-principles/SKILL.md) | [English](英文版本/design-principles/SKILL.md) |
| project-goals | 怎样证明项目和子系统达到目标 | [项目目标](中文版本/project-goals/SKILL.md) | [English](英文版本/project-goals/SKILL.md) |
| empirical-research | 哪个方案有真实证据支持 | [实证研究](中文版本/empirical-research/SKILL.md) | [English](英文版本/empirical-research/SKILL.md) |

## 如何搭配使用

先建立目标，再约定长期取舍，最后通过实验检验方案；任意一项也可以单独调用。例如，开发校园课表工具时：

- `$project-goals`：明确成功标准是用户能从可信数据源查到选定学期的真实课表，而不是接口调用成功。
- `$design-principles`：规定预览课表不能覆盖当前学期缓存；遇到不确定状态要告知用户。
- `$empirical-research`：在相同的学期与账户条件下比较两个数据源，用实际读取结果和回归测试检查假设，同时区分模拟与真实账户验证。

上面是调用示例，不是已经完成的实验报告。

## 安装

从中文版本或英文版本选择其一，将想使用的完整 skill 目录复制到智能体实际使用的 skills 目录。例如：

```bash
cp -R 扩展技能/中文版本/project-goals ~/.codex/skills/
```

确保目标目录存在并且没有同名的已有 skill；如有同名项，先比较内容再决定是否替换。ChatGPT 云端技能管理器可按实际支持的方式导入 SKILL.md。各扩展均不依赖额外脚本、服务或付费账户；实际工具能力以运行环境为准。

## 维护与验证

独立扩展不进入原有五个桶、不参与上游零漂移统计，也不由 `scripts/deploy_zh.py` 自动安装。英文兼容版保留独立来源声明，中文译文保持 name、引用和行为一一对应。将来若原作者公开原版源码，应先对比原始文件，明确区别后再决定是否迁入正式上游快照。

在仓库根目录运行：

```bash
python scripts/verify_zh.py
python scripts/verify_extensions.py
```
