# 脱敏报告模板

> 这是一份**模板**，不是某次真实导出的报告。
> 每次运行 `export.py` / `ai-backup.ps1` 后，按下面格式填写一份运行记录，
> 保存在导出目录或 PR 描述里，不要把真实凭据值写进来。
> 填写时只写“命中了哪类模式、多少处”，不要贴原始 secret。

## 运行信息

- 导出时间：YYYY-MM-DD HH:mm（UTC+8）
- AI：marvis（或 yuanbao / doubao / 其他）
- 导出目录：`<AI名>-<本机名>/`，如 `marvis-VVVVV/`
- 会话数：___ 个
- 总轮次：___ 轮
- index.json：已生成 / 未生成
- 推送方式：分支 + PR squash 合并（分支名：___，PR：#___）

## 脱敏结果

| 凭据类型 | 命中次数 | 处理方式 |
|----------|----------|----------|
| GitHub PAT（`github_pat_` / `ghp_` 等） | 0 | 前缀 + `***REDACTED***` |
| OpenAI / 其他 `sk-` Key | 0 | 前缀 + `***REDACTED***` |
| AWS `AKIA` | 0 | 前缀 + `***REDACTED***` |
| JWT（`eyJ...`） | 0 | 前缀 + `***REDACTED***` |
| PEM 私钥（`-----BEGIN ... PRIVATE KEY-----`） | 0 | 前缀 + `***REDACTED***` |
| `key=value` 赋值（api_key / secret / password / token 等） | 0 | 前缀 + `***REDACTED***` |
| 固定已知凭据（本地配置，不进仓库） | 0 | 前缀 + `***REDACTED***` |
| 其他（请注明类型） | 0 | |
| **合计** | **0** | |

- 单文件脱敏计数：见对应目录 `index.json` 中每条 `redacted` 字段。
- 命中最多的文件（只写文件名，不写内容）：___

## 需要轮换的凭据

- [ ] 本次无命中，无需轮换
- [ ] 有命中，以下凭据需要轮换（只写类型 / 用途，不写值）：
  - [ ] GitHub PAT：___
  - [ ] 飞书 App Secret：___
  - [ ] 其他：___

> 提醒：打码只是防止凭据继续外泄，已经出现在对话里、且曾被提交进仓库历史的
> 真实凭据，**必须轮换**，仅靠打码不够。如 GitHub 提示 secret scanning 告警（GH013），
> 按告警指引轮换并清理相关提交。

## 检查清单

- [ ] 导出后全量扫描，无未打码的明文凭据残留
- [ ] `config.json`（含真实 token）未提交进仓库
- [ ] 本次推送走分支 + PR，未直推 main
- [ ] `index.json` 已随本次导出一起提交
- [ ] 看板 / 检索读取的是最新 `index.json`
