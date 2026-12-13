---
name: principle-migrate-callers-then-delete-legacy-apis
description: "在旧调用方仍存在时引入新的内部 API 时适用。在同一波变更中完成调用方迁移并删除旧 API，而不是保留兼容层。"
disable-model-invocation: true
---

# 迁移调用方然后删除遗留 API

- 更新测试以断言新的契约，并删除那些仅保护重构前实现细节的测试

**适用场景：**
- 没有外部用户依赖向后兼容性
- 项目能够承受协调一致的破坏性变更
- 新 API 属于简化或重构计划的一部分
