---
rounds: 2
type: 主动提问
time_range: 2026-09-04 06:00 ~ 2026-09-04 06:00
---

# 检索yoonupmcp工具

> 完整提问：检索yoonupmcp工具

> 会话元信息
> - 对话轮次：2 轮
> - 类型：主动提问

---

### [用户 · 2026-09-04 06:00:02]

检索yoonupmcp工具

### [AI · 2026-09-04 06:00:07]

我来列出 yoonup MCP 服务的工具清单。

### [AI · 2026-09-04 06:00:12]

yoonup MCP 服务共 4 个工具：

| 工具名 | 说明 | 关键参数 |
|--------|------|----------|
| `list_skills` | 列出所有可用技能（id/name/description） | 无参数 |
| `get_skill_spec` | 获取指定技能的规范全文与校验清单 | `skill_id`（必填），`include_checklist` |
| `plan_requirement` | 按技能规范生成执行计划骨架（规则引擎，不依赖 LLM） | `requirement`（必填），`skill_id`（可选，自动识别） |
| `check_result` | 对执行结果目录做末端整合校验，按技能校验清单逐项核对 | `project_dir`（必填），`skill_id`（可选，默认全技能），`include_details` |

整体工作流：`list_skills` 查看可用技能 → `plan_requirement` 按需求生成计划 → 执行交付 → `check_result` 末端校验。需要我展开哪个工具的具体用法或直接执行某项操作，老板说一声即可。

### [用户 · 2026-09-04 06:00:45]

告诉我使用方式

### [AI · 2026-09-04 06:00:51]

yoonup 是一套「技能规范 → 执行计划 → 结果校验」的工作流工具，典型使用方式分三步：

**1. 查看可用技能**
调用 `list_skills`（无参数），返回当前可用的技能清单，如 `yoonup-workflow`、`python-app-standard`、`web-js-app-implementation` 等，每个技能带 id、名称、描述和校验章节。

**2. 生成执行计划**
调用 `plan_requirement`，传入用户原始需求，例如：

```
requirement: "帮我写一个Python图片压缩小工具"
skill_id: 不传（系统按关键词自动匹配技能）
```

返回分步计划 `plan_steps`；若需求有歧义，会返回 `questions_to_user` 待确认事项——拿到后需结合需求细化步骤，有拆分时要先向你确认执行顺序，不能自行跳过提问。

**3. 末端校验交付结果**
全部执行完成、产物落盘后，调用 `check_result` 做最终校验：

```
project_dir: "C:\...\output"（交付目录绝对路径）
skill_id: 不传则按全部技能校验
```

返回 `auto_passed` / `auto_failed` / `all_auto_passed` 等结论，以及 `ai_checklist`（需 AI 逐项核对的清单文本）。未通过的项目要修复后重新校验，全部通过才算交付完成。

**辅助：查看技能规范**
想了解某个技能的具体规范全文和校验清单，可调 `get_skill_spec`，传 `skill_id` 即可，返回技能 MD 全文与结构化校验清单。

老板，要不要我现在实际跑一遍 `list_skills` 看看当前有哪些技能可用？