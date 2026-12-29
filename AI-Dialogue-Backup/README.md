# AI-Dialogue-Backup

AI 对话记录一键沉淀工具：将本地 AI 客户端对话记录导出为 Markdown、脱敏后自动推送 GitHub。

> 格式 v2（建议稿，见 `FORMAT.md`）：新导出文件带文件头元信息、短文件名，并自动生成 `index.json`。旧的 405 个 Marvis 文件不强制迁移。

## 文件说明

| 文件 | 用途 |
|------|------|
| `ai-backup.ps1` | 一键脚本：定位数据源 → 导出脱敏 → clone → 分支提交 → push → PR squash 合并 |
| `export.py` | 导出引擎：读 SQLite（conversations/messages）生成 `日期_短标题(轮次).md`，正则打码明文凭据；同时生成文件头元信息和 `index.json` |
| `FORMAT.md` | 格式规范 v2：文件头元信息、`type` 分类、`tags`、`index.json` 结构、多 AI 接入方式 |
| `redaction-report.md` | 脱敏报告模板：每次导出后按模板填写一份运行记录（只写类型和次数，不写真实凭据值） |
| `config.example.json` | 配置模板，复制为 `config.json` 后填入真实值（token 为 GitHub PAT，需 repo 权限） |

## 用法

```powershell
# 首次：复制模板并填写 repo / token / user_name / user_email
Copy-Item config.example.json config.json
notepad config.json

# Marvis 全量沉淀（自动发现数据源）
powershell -ExecutionPolicy Bypass -File ai-backup.ps1

# 仅导出不推送（调试）
powershell -ExecutionPolicy Bypass -File ai-backup.ps1 -SkipPush
```

仅导出时，`export.py` 已在输出目录生成 `index.json`，可直接用看板读取验证。

## 约定

- 仓库目录：`<AI名>-<主机名>/`（如 `marvis-VVVVV/`），每个会话一个 md 文件
- 文件命名（v2）：`开始日期_短标题(轮次).md`，短标题 ≤24 字，完整主题放文件头；同日同名自动追加 `-2/-3`
- 文件头：每文件开头一段 YAML frontmatter（`ai` / `date` / `topic` / `short_title` / `rounds` / `type` / `tags` / `time_range` / `source_file`），其后是完整提问与对话正文
- `type`：`主动提问` 或 `定时任务`，由 `export.py` 按关键词启发式初分，导出后请抽查 `index.json`，错分请补充 `SCHEDULED_KEYWORDS` 或直接改 frontmatter
- 索引：每次导出在该 AI 目录下生成（覆盖）`index.json`，含汇总数字与全部会话条目；看板只读此文件。`index.json` 是生成文件，不要手工改
- 脱敏：`github_pat_` / `sk-` / `AKIA` / 飞书 App Secret 等明文凭据替换为 `***REDACTED***`；每文件脱敏次数记在 `index.json` 的 `redacted` 字段，汇总见运行输出与脱敏报告
- 每次运行以当批导出为准精确同步远端目录（自动删除已下架会话）
- main 禁直推：脚本自动走新分支 + GitHub API PR squash merge
- 环境要求：git 需配置 `http.sslBackend=openssl` 并通过可用代理访问 github.com

## 安全提醒

- 不要把真实 secret 写进 `export.py` 或任何提交到仓库的文件里；固定凭据请放本地配置 / 环境变量。
- 旧版 `export.py` 曾硬编码一组固定凭据，v2 已清空该列表；已提交进仓库历史的旧值**必须轮换**，仅清空代码不能消除历史记录。
- `config.json`（含真实 token）不要提交进仓库。

## 其他 AI（元宝 / 豆包）

Marvis 有本地 SQLite，可以自动导出。元宝、豆包是客户端 / 网页端为主，**没有本地 SQLite，无法自动导出**，需用户先在本地确认：

1. 该 AI 有没有“导出聊天记录”入口；
2. 没有导出功能时，手动复制对话，再按 `FORMAT.md` 第 6 节整理成 `.md` + frontmatter，并补 `index.json`；
3. 不要硬套 Marvis 的 SQLite 逻辑。

一句话提示词（给任意 AI 用，前提是它能读到本地数据和本仓库规范）：

> 请按 Yoonwe/wein 仓库 README 和 AI-Dialogue-Backup/export.py 的规范，定位我本地 [AI名] 的全部对话数据，导出为 Markdown，按“日期_短标题(轮次).md”命名并带文件头元信息（ai/date/topic/rounds/type/tags），脱敏所有凭据后经分支+PR squash 合并推送到 main，完成后告诉我导入了多少会话、脱敏了哪些项。
