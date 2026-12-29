# AI 对话沉淀仓库

个人 AI 助手对话记录的集中沉淀库。将各个 AI 助手（Marvis、元宝等）的历史聊天记录按统一规范导出、脱敏、归档到本仓库，形成可持续积累的个人数据资产。

> 格式 v3（建议稿，见 `AI-Dialogue-Backup/FORMAT.md`）：**零变量**——导入时不用用户填任何占位符，AI 自己判断；三层分文件（平台 → 日期 → 聊天关键词），路径本身就是元信息；水位线 + 重合度判重。已有的 405 个 Marvis 会话文件不删除、不重命名、不改写、不搬家。

## 目录结构

```
wein/
├── README.md                 # 本说明（仓库总览 + 整理规范）
├── AI-Dialogue-Backup/        # 导出工具：export.py、ai-backup.ps1、FORMAT.md、脱敏报告模板
├── marvis-VVVVV/             # Marvis 对话沉淀（已导入，405 个会话，旧文件平铺在根目录）
│   ├── index.json            # 由 export.py 自动生成（v3 新导出时）
│   └── 2026-05-23/           # 新导出：按日期分文件夹
│       └── 人形机器人概念板块(1轮).md
└── <AI名>-<本机名>/          # 其他 AI 沉淀（规划中）
    ├── index.json
    └── <开始日期>/
        └── <短标题>(轮次).md
```

目录命名规则：`<AI名>-<本机名>`（如 marvis-VVVVV、yuanbao-VVVVV）。每个 AI 一个独立目录，互不干扰。

## 文件命名规范（v3）

每个对话会话单独导出一个 Markdown 文件，三层路径：

```
<AI名>-<本机名>/<开始日期>/<短标题>(<对话轮次>).md
```

示例：

- `marvis-VVVVV/2026-05-23/人形机器人概念板块(1轮).md`
- `marvis-VVVVV/2026-09-04/五十岁左右男性就业(6轮).md`

- **开始日期**：只在文件夹名里，格式 `YYYY-MM-DD`；判断不了日期的放 `未知日期/`，不编造日期
- **短标题**：会话主题提炼，**不超过 24 字**，完整问题放正文开头，不放文件名
- **对话轮次**：该会话中用户消息条数
- **路径本身就是元信息**：平台、日期、关键词都能从路径直接读出，不用再解析正文

## 文件内容格式（v3）

每个 `.md` 文件开头只写精简文件头（只保留路径里没有的信息），再写完整提问，最后是对话正文：

```markdown
---
rounds: 1
type: 主动提问
tags: [股票, 同花顺]
time_range: 2026-05-23 10:15 ~ 2026-05-23 11:02
---

# 人形机器人概念板块

> 完整提问：帮我在同花顺里看人形机器人概念板块，查看板块内个股的涨跌、市值、PE等关键指标，总结成报告。

> 会话元信息
> - 对话轮次：1 轮
> - 类型：主动提问

---

### [用户 · 2026-05-23 10:15:12]
<用户消息原文>

### [Marvis · 2026-05-23 10:15:20]
<AI 回复原文>
```

`type` 为 `主动提问` 或 `定时任务`（启发式初分，导出后请抽查）；`tags` 最多 3 个，无命中为空数组。完整规范见 `AI-Dialogue-Backup/FORMAT.md`。

## 导入流程（零变量）

导入时没有任何需要用户填的占位符，AI 按下面顺序自己判断：

1. **平台层**：只列平台目录名，用固定关键词对照表匹配，不读文件内容。
2. **日期层**：只列日期文件夹名，最大的那个日期就是水位线；早于水位线的直接跳过、不读内容。
3. **到具体某天才判重合度**：先列那天的文件名，关键词无关直接新建；相近才读文件头和首问，判不清才读正文。≥90% 跳过，50%–89% 用较长版本更新原文件，<50% 新建。
4. **命名直接复用**：检索到的平台名、日期、关键词直接当元信息用，不重读正文重新生成。

只在三种情况下问用户：拿不到数据源、重合度判不清、发现凭据已泄露。除此之外全部由 AI 自行决定。

## 索引 index.json（v3）

每次导出，`export.py` 在该 AI 目录下自动生成（覆盖）`index.json`，只根据路径和文件名生成，不重读正文：

```json
{
  "ai": "marvis",
  "folder": "marvis-VVVVV",
  "watermark_date": "2026-09-04",
  "total_sessions": 405,
  "total_rounds": 2287,
  "active_sessions": 191,
  "scheduled_sessions": 214,
  "date_range": ["2026-05-23", "2026-09-04"],
  "sessions": [
    {
      "file": "人形机器人概念板块(1轮).md",
      "path": "marvis-VVVVV/2026-05-23/人形机器人概念板块(1轮).md",
      "ai": "marvis", "date": "2026-05-23",
      "short_title": "人形机器人概念板块",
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
- 按上述三层规范生成 Markdown 文件，并生成精简文件头与 `index.json`
- 每个 AI 导出到独立目录，如 `marvis-VVVVV/`

### 3. 敏感信息脱敏（必做）

对话中常含真实凭据（API Key、App Secret、Token、JWT 等），GitHub 安全扫描（secret scanning push protection）会拦截含有效凭据的推送（报错 `GH013`）。推送前必须打码：

- 识别常见凭据模式：`github_pat_`、`ghp_`、`sk-`、`AKIA`、飞书 `App Secret` / `app_token`、JWT（`eyJ...`）、HMAC secret、Telegram Bot Token 等
- 将真实值替换为前缀 + `***REDACTED***`
- 打码后全量扫描验证无残留
- 每文件脱敏次数记在 `index.json` 的 `redacted` 字段；每次导出按 `AI-Dialogue-Backup/redaction-report.md` 模板填写一份运行记录
- **不要把真实 secret 写进代码或配置文件并提交**；旧版 `export.py` 曾硬编码一组固定凭据，v2 已清空，已提交进历史的旧值必须轮换

### 4. 推送（本仓库 main 分支规则）

main 分支受仓库规则保护，**禁止直接 push**，需走分支 + PR：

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

**元宝 / 豆包无法自动导出**：它们没有 Marvis 那样的本地 SQLite 数据库，不能直接跑 `export.py` 自动导出。需先确认各自有没有“导出聊天记录”入口；没有时只能手动复制对话，再按 `FORMAT.md` 整理成三层文件，并补 `index.json`。

## 备注

- 本仓库为个人备份用途，请勿将 token、密钥明文提交
- 如导出内容包含打码凭据，属正常脱敏，不影响对话内容阅读
