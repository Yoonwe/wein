---
rounds: 3
type: 主动提问
time_range: 2026-09-07 09:01 ~ 2026-09-07 09:09
---

# 安装这个skill，https github.c

> 完整提问：安装这个skill，https://github.com/kangarooking/cangjie-skill

> 会话元信息
> - 对话轮次：3 轮
> - 类型：主动提问

---

### [用户 · 2026-09-07 09:01:33]

安装这个skill，https://github.com/kangarooking/cangjie-skill

### [AI · 2026-09-07 09:01:40]

我先查看这个仓库的内容，确认 skill 类型和安装方式。

### [AI · 2026-09-07 09:01:47]

这是把书籍/长视频/播客蒸馏成 Agent Skills 的工具类仓库，含 SKILL.md、methodology、extractors、templates 等文件，属于本地 skill 包。我先定位本机 skill 安装目录。

### [AI · 2026-09-07 09:01:56]

找到 skill 目录了，先看现有结构以确定安装格式。

### [AI · 2026-09-07 09:02:08]

目录结构有点混排，再精确确认 market 与根目录的关系。

### [AI · 2026-09-07 09:02:16]

按 custom 目录格式安装。参考现有 custom skill 的结构，并检查 git 可用性。

### [AI · 2026-09-07 09:02:22]

安装方式确认：克隆仓库到 custom skills 目录。

### [AI · 2026-09-07 09:02:39]

克隆似乎未返回完成信息，检查目录状态。

### [AI · 2026-09-07 09:02:48]

克隆完成且内容完整。清理无用的 `.git` 元数据，避免目录臃肿并检查最终体积。

### [AI · 2026-09-07 09:02:55]

`.git` 目录保留即可，方便日后 `git pull` 更新。确认安装结果。

### [AI · 2026-09-07 09:03:01]

SKILL.md 头部有 name: cangjie-skill，格式符合。文件乱码只是 PowerShell 输出编码问题（Get-Content 用 GBK 显示 UTF-8），文件本身是 UTF-8 应该没问题。为确保无误，用 read_text 读一下确认没乱码（read_text 按 UTF-8 读）。

### [AI · 2026-09-07 09:03:06]

老板，skill 已安装完成。

- **仓库**：kangarooking/cangjie-skill v2.5.0（把书、长视频、播客等蒸馏成可执行 Agent Skills 的元技能）
- **安装位置**：`C:\Users\EDY\AppData\Roaming\Tencent\Marvis\User\oAN1i2csE047j99GTcirrC4FyKEg\skills\custom\cangjie-skill`（custom 目录，含 SKILL.md、methodology、extractors、templates、scripts 等全套文件，约 6.5 MB）
- **保留说明**：`.git` 目录一并保留，之后可直接 `git pull` 升级

注意：skill 列表是启动时扫描的，需要**重启一次 Marvis 或开启新会话**后，`cangjie-skill` 才会出现在可用技能里。届时对我说「用 cangjie-skill 把某本书蒸馏成技能」即可调用。

### [用户 · 2026-09-07 09:08:09]

这个skill整理内容的逻辑是什么，按照这个skill的整理逻辑，你帮我看一下yoonup这个mcp有什么需要优化的地方呢

### [用户 · 2026-09-07 09:09:03]

这个skill整理内容的逻辑是什么，按照这个skill的整理逻辑，你帮我看一下yoonup这个mcp有什么需要优化的地方呢
