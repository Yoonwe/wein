# AI 对话沉淀仓库

个人 AI 助手对话记录的集中沉淀库。将各个 AI 助手（Marvis、元宝等）的历史聊天记录按统一规范导出、脱敏、归档到本仓库，形成可持续积累的个人数据资产。

> 格式 v2（建议稿，见 `AI-Dialogue-Backup/FORMAT.md`）：新导出文件带文件头元信息、短文件名，并自动生成 `index.json`。已有的 405 个 Marvis 会话文件不删除、不重命名、不改写。

## 目录结构

```
wein/
├── README.md                 # 本说明（仓库总览 + 整理规范）
├── AI-Dialogue-Backup/        # 导出工具：export.py、ai-backup.ps1、FORMAT.md、脱敏报告模板
├── marvis-VVVVV/             # Marvis 对话沉淀（已导入，405 个会话）
│   └── index.json            # 由 export.py 自动生成（v2 新导出时）
└── <AI名>-<本机名>/          # 其他 AI 沉淀（规划中）
```

目录命名规则：`<AI名>-<本机名>`（如 marvis-VVVVV、yuanbao-VVVVV）。每个 AI 一个独立目录，互不干扰。

## 文件命名规范（v2）

每个对话会话单独导出一个 Markdown 文件：

```
<开始日期>_<短标题>(<对话轮次>).md
```

示例：

- `2026-05-23_人形机器人概念板块(1轮).md`
- `2026-09-04_五十岁左右男性就业(6轮).md`

字段说明：

- **开始日期**：会话首条消息日期，格式 `YYYY-MM-DD`
- **短标题**：会话主题提炼，**不超过 24 字**（旧版为完整问题做文件名，又长又易含非法字符）
- **对话轮次**：该会话中用户消息条数
- **完整主题 / 完整提问**：不再放文件名，放文件头（见下节）

## 文件内容格式（v2）

每个 `.md` 文件开头先写文件头元信息（YAML frontmatter），再写完整提问，最后是对话正文：

```markdown
---
ai: marvis
date: 2026-05-23
topic: 帮我在同花顺里看人形机器人概念板块，查看板块内个股的涨跌、市值、PE等关键指标，总结成报告
short_title: 人形机器人概念板块
rounds: 1
type: 主动提问
tags: [股票, 同花顺]
time_range: 2026-05-23 10:15 ~ 2026-05-23 11:02
source_file: marvis-VVVVV/2026-05-23_人形机器人概念板块(1轮).md
---

# 人形机器人概念板块

> 完整提问：帮我在同花顺里看人形机器人概念板块，查看板块内个股的涨跌、市值、PE等关键指标，总结成报告。

> 会话元信息
> - 时间范围：2026-05-23 10:15 ~ 2026-05-23 11:02
> - 对话轮次：1 轮
> - 类型：主动提问

---

### [用户 · 2026-05-23 10:15:12]
<用户消息原文>

### [Marvis · 2026-05-23 10:15:20]
<AI 回复原文>
```

字段说明：`ai` 为 AI 名；`type` 为 `主动提问` 或 `定时任务`（启发式初分，导出后请抽查）；`tags` 最多 3 个，无命中为空数组。完整规范见 `AI-Dialogue-Backup/FORMAT.md`。

## 索引 index.json（v2 新增）

每次导出，`export.py` 在该 AI 目录下自动生成（覆盖）`index.json`：

```json
{
  "ai": "marvis",
  "folder": "marvis-VVVVV",
  "total_sessions": 405,
  "total_rounds": 2287,
  "active_sessions": 191,
  "scheduled_sessions": 214,
  "date_range": ["2026-05-23", "2026-09-04"],
  "sessions": [
    {
      "file": "2026-05-23_人形机器人概念板块(1轮).md",
      "path": "marvis-VVVVV/2026-05-23_人形机器人概念板块(1轮).md",
      "ai": "marvis", "date": "2026-05-23",
      "topic": "……", "short_title": "人形机器人概念板块",
      "rounds": 1, "type": "主动提问", "tags": ["股票", "同花顺"],
      "redacted": 0
    }
  ]
}
```

看板 / 检索只读这一个文件，不用逐个解析文件名。`index.json` 是生成文件，不要手工改；上面汇总数字为 2026-12-29 统计快照示例，以每次导出生成的为准。

## 整理方式（沉淀流程）

### 1. 数据定位

AI 助手本地数据通常位于用户目录下的数据文件中（Marvis 为 SQLite 数据库）：

```
%APPDATA%\Tencent\Marvis\User\<用户ID>\database\data.db
```

关键表：`conversations`（会话列表）、`messages`（消息明细）。

### 2. 导出

- 按会话聚合消息，时间字段转为 UTC+8
- 只导出用户与 AI 的可见对话（user / assistant 角色），跳过工具调用等过程消息
- 按上述命名规范生成 Markdown 文件，并生成文件头元信息与 `index.json`
- 每个 AI 导出到独立目录，如 `marvis-VVVVV/`

### 3. 敏感信息脱敏（必做）

对话中常含真实凭据（API Key、App Secret、Token、JWT 等），GitHub 安全扫描（secret scanning push protection）会拦截含有效凭据的推送（报错 `GH013`）。推送前必须打码：

- 识别常见凭据模式：`github_pat_`、`ghp_`、`sk-`、`AKIA`、飞书 `App Secret` / `app_token`、JWT（`eyJ...`）、HMAC secret、Telegram Bot Token 等
- 将真实值替换为前缀 + `***REDACTED***`，如 `cPVQ***REDACTED***`
- 打码后全量扫描验证无残留
- 每文件脱敏次数记在 `index.json` 的 `redacted` 字段；每次导出按 `AI-Dialogue-Backup/redaction-report.md` 模板填写一份运行记录
- **不要把真实 secret 写进代码或配置文件并提交**；旧版 `export.py` 曾硬编码一组固定凭据，v2 已清空，已提交进历史的旧值必须轮换

### 4. 推送（本仓库 main 分支规则）

main 分支受仓库规则保护，**禁止直接 push**（会报 `GH013`），需走分支 + PR：

```bash
git clone https://github.com/Yoonwe/wein.git
git checkout -B <导入分支名> origin/main
# 拷贝导出目录，git add + commit
git push https://x-access-token:<TOKEN>@github.com/Yoonwe/wein.git <导入分支名>
```

再通过 GitHub API 创建并合并 PR：

```
POST /repos/Yoonwe/wein/pulls   { head: <导入分支名>, base: main }
PUT  /repos/Yoonwe/wein/pulls/<PR号>/merge   { merge_method: squash }
```

### 5. 收尾

- 删除远端临时分支
- 清除本地 git 仓库 remote URL 中的 token
- `git reflog expire --expire=now --all && git gc --prune=now` 清除本地残留的含凭据对象

## 多 AI 沉淀规划

| AI 助手 | 目录 | 数据来源 | 状态 |
|---------|------|----------|------|
| Marvis | marvis-VVVVV | 本地 SQLite data.db | 已导入（405 会话） |
| 腾讯元宝 | yuanbao-<本机名> | 待定位（客户端/网页端数据导出） | 规划中，需用户本地确认 |
| 豆包 | doubao-<本机名> | 待定位（网页/手机 App，无本地 SQLite） | 规划中，需用户本地确认 |
| 其他 AI | <AI名>-<本机名> | 按各自数据形态评估 | 规划中 |

各 AI 数据形态不同（本地库 / 导出功能 / 网页抓取），沉淀前需先定位各自数据来源并评估脱敏点。格式统一遵循本规范，便于日后检索与统计。

**元宝 / 豆包无法自动导出**：它们没有 Marvis 那样的本地 SQLite 数据库，不能直接跑 `export.py` 自动导出。需先确认各自有没有“导出聊天记录”入口；没有时只能手动复制对话，再按 `FORMAT.md` 整理成 `.md` + frontmatter，并补 `index.json`。

## 备注

- 本仓库为个人备份用途，请勿将 token、密钥明文提交
- 如导出内容包含打码凭据，属正常脱敏，不影响对话内容阅读
