# AI-Dialogue-Backup

AI 对话记录一键沉淀工具：将本地 AI 客户端对话记录导出为 Markdown、脱敏后自动推送 GitHub。

> 格式 v3（建议稿，见 `FORMAT.md`）：**零变量**——不用用户填任何占位符，AI 自己判断；三层分文件（平台 → 日期 → 聊天关键词），路径本身就是元信息；水位线 + 重合度判重。旧的 405 个 Marvis 文件不搬家、不强制迁移。

## 文件说明

| 文件 | 用途 |
|------|------|
| `ai-backup.ps1` | 一键脚本：定位数据源 → 导出脱敏 → clone → 分支提交 → push → PR squash 合并 |
| `export.py` | 导出引擎：读 SQLite（conversations/messages）生成三层目录文件，精简文件头，自动生成 `index.json`；水位线跳过旧会话，水位线当天按重合度判重（≥90% 跳过，50%–89% 续聊更新，<50% 新建） |
| `FORMAT.md` | 格式规范 v3：三层目录、精简文件头、水位线、重合度、只在三种情况下问用户 |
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

## 约定（v3）

- 仓库目录：三层，`<AI名>-<本机名>/<开始日期>/<短标题>(轮次).md`，如 `marvis-VVVVV/2026-05-23/人形机器人概念板块(1轮).md`
- 平台由 AI 从数据源 / 内容自行判断，固定关键词对照表见 `FORMAT.md` 第 1 节
- 日期层：文件夹名 `YYYY-MM-DD`；判断不了日期的放 `未知日期/`，不编造日期
- 水位线：该 AI 目录下最大的日期文件夹名；早于水位线的直接跳过、不读内容；只在水位线当天判重合度
- 文件头：只保留路径里没有的信息（`rounds` / `type` / `tags` / `time_range`），平台、日期、短标题、完整主题在路径和正文里，不重复写
- `type`：`主动提问` 或 `定时任务`，由 `export.py` 按关键词启发式初分，导出后请抽查 `index.json`
- 索引：每次导出在该 AI 目录下生成（覆盖）`index.json`，只根据路径和文件名生成，不重读正文；顶部含 `watermark_date`。`index.json` 是生成文件，不要手工改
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
2. 没有导出功能时，手动复制对话，再按 `FORMAT.md` 整理成三层文件，并补 `index.json`；
3. 不要硬套 Marvis 的 SQLite 逻辑。

一句话导入提示词（零变量，直接复制，前提是它能读到本地数据和本仓库规范）：

> 请按 Yoonwe/wein 仓库的格式规范 v3，把我和你的历史对话导入这个仓库：先列平台目录名定平台，再列日期文件夹名定水位线，早于水位线的直接跳过不读内容，水位线当天按文件名先判关键词、相近才读文件头和首问算重合度，90%以上跳过、50%到89%用较长版本更新原文件、50%以下新建，三层按平台、日期、聊天关键词分文件，命名直接复用检索到的平台名、日期、关键词，脱敏所有凭据后经分支加 PR squash 合并推送到 main，完成后告诉我导入了多少会话、跳过了多少、更新了多少。
