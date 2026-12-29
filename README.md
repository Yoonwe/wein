# AI 对话沉淀仓库 v4

适合所有 AI 软件的统一聊天沉淀仓库。把和任何 AI（Marvis、元宝、豆包、Muse、ChatGPT 等）的对话，按同一套规范导出、脱敏、归档，形成可持续积累的个人数据资产。可以无限重复用：每加一个 AI，只加一个目录，不改结构。

> 本仓库是推倒重做（v4）。旧的 `marvis-VVVVV/` 平铺结构、旧的 `AI-Dialogue-Backup/export.py` / `ai-backup.ps1` / `config.example.json` 已全部删除，不保留旧逻辑。405 条旧 Marvis 记录已按新结构重建，内容本身没有删除。

## 目录结构

```
wein/
├── README.md                 # 本说明
├── FORMAT.md                 # 统一格式规范 v4
├── PROMPT.md                 # 零变量通用一句话导入提示词（所有 AI 通用）
├── index.json                # 全局索引（各 AI 汇总 + watermark_date）
├── redaction-report.md       # 脱敏报告模板
└── data/
    ├── marvis/
    │   ├── index.json        # 该 AI 的索引（405 个会话，2026-05-23 ~ 2026-09-04）
    │   ├── 2026-05-23/
    │   │   └── 帮我在同花顺里，看下机器人人形机器人概念板块(1轮).md
    │   └── 2026-09-04/
    │       └── 目前社会层面对于五十岁左右的男性就业者及其不友好(6轮).md
    ├── yuanbao/              # 以后加元宝，就在这里
    │   ├── index.json
    │   └── <YYYY-MM-DD>/
    ├── doubao/
    ├── muse/
    └── chatgpt/
```

## 规则（只记这 5 条）

1. **一个 AI 一个目录**：`data/<ai>/`，ai 用小写英文名（marvis、yuanbao、doubao、muse、chatgpt……），不带主机名。
2. **三层分文件**：`data/<ai>/<YYYY-MM-DD>/<短标题>(轮次).md`，路径本身就是元信息。
3. **短标题不超过 24 字**，完整问题放正文开头，不放文件名。
4. **文件头只写路径里没有的信息**：`rounds / type / tags / time_range`（读不到就省略，不编造）。
5. **每个 ai 目录和根目录都有 index.json**，顶部含 `watermark_date`（该 ai 最大日期）。

## 怎么导入新对话

直接把 `PROMPT.md` 里那句提示词整段复制，发给任何一个 AI。不用填任何变量，AI 自己判断：先看该 ai 目录下最大日期（水位线），只处理水位线当天及之后的新对话；到具体某天再判重合度（≥90% 跳过，50%–89% 合并，<50% 新建）。

- Marvis：有本地数据库，可以自动导出。
- 元宝 / 豆包 / 其他网页、手机 App：没有本地库，先手动导出或复制记录，再按同一句提示词整理。

## 脱敏

所有凭据、Token、密钥一律打码为 `***REDACTED***`，绝不在仓库里放真实凭据。每次导出填写 `redaction-report.md`，只写凭据类型和命中次数，不写真实值。旧版曾硬编码凭据，已全部清空；已提交进历史的旧值必须轮换，并检查 GitHub secret scanning 告警。

## 看板

本仓库是数据源，看板另外做。看板只读各目录的 `index.json`，不用解析文件名。
