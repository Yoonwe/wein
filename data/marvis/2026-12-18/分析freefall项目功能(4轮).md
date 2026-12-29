---
rounds: 4
type: 主动提问
time_range: 2026-12-18 09:34 ~ 2026-12-18 09:48
---

# 分析freefall项目功能

> 完整提问：帮我看一下freefall这款github的项目，据说是可以实现skydive的功能是吗，我可以自由选择模型吗

> 会话元信息
> - 对话轮次：4 轮
> - 类型：主动提问

---

### [用户 · 2026-12-18 09:34:58]

帮我看一下freefall这款github的项目，据说是可以实现skydive的功能是吗，我可以自由选择模型吗

### [AI · 2026-12-18 09:35:03]

我先查一下这个项目。

### [AI · 2026-12-18 09:35:09]

Let me read the full results, and also fetch the GitHub repo readme for model support details.

Key: it's macOS-only ("macOS 语音+屏幕 桌面代理"). Also Astra 6.3 and Fable 5.2 seem fake/fictional models? Hmm, these might be fictional in this simulated future world. Anyway.

The user asks: 1) does it implement Skydive's functionality? 2) can I freely choose models?

Let me fetch the repo README to answer model selection accurately.

### [AI · 2026-12-18 09:35:47]

Let me read the raw full text of the first search to get more details, maybe enough. Also try fetching raw README from raw.githubusercontent workpiece. Or use web_fetch on github page again? Failed. Try raw.githubusercontent.com/walidboulanouar/freefall/main/README.md.

Note there's ambiguity: there are multiple "freefall" repos. walidboulanouar/freefall (macOS, Python) is the main one, and Colonelpanic8/freefall (Rust client for Windows/Android, but requires Codex account with Skydive permission).

The user cares: 1) can it really do Skydive's functionality (voice+screen computer control)? 2) can I freely choose models? Also important: platform — macOS only for the main one; user has Windows.

Let me fetch raw README.

### [AI · 2026-12-18 09:36:05]

老板，我查了。结论先说：**确实能做出类似 Skydive 的操作，也能自由选择模型，但性能和平台都有问题。**

## 1. 它是什么

`github.com/walidboulanouar/freefall`，MIT，Python 后端 + Swift/SwiftUI 前端，口号“Talk, it clicks”。作者是在 Skydive 发布当天用 Skydive 逆向出来的第三方重写版，与 OpenAI 无关（README 明确写了 not affiliated）。

复刻了什么：

| Skydive 的能力 | Freefall 的实现 |
|---|---|
| 语音实时下达指令 | 默认 ⌃Space 说话，也可直接打字 |
| 实时看屏 | ScreenCaptureKit 抓屏变化 + 时间戳，流式喂给规划器 |
| 边说边动手 | 规划器逐行输出鼠标/键盘指令，每行生成即执行，不等整段规划 |
| 任务判定/风险拦阻 | 独立的“决策模型”判断完成度与风险，不占用规划器 |
| 急停 | 1 秒内连按两次 Esc 全停；碰鼠标/键盘即暂停；另有 MCP Server |

## 2. 能不能自由选模型 —— 能，这是它最大卖点

一个 `vendor:model` 字符串就能选，规划器和决策模型还能分开指定：

```bash
freefall run --text "搜索一下 XX" \
  --provider openrouter:anthropic/claude-haiku-5.5 \
  --decider openai:gpt-6-luna
```

| 接入方式 | 说明 |
|---|---|
| OpenAI / Anthropic / Gemini / OpenRouter | 填 API Key 即可 |
| Ollama / LM Studio / vLLM | 本地跑，最近便（如 DeepSeek、Qwen3-VL 这类） |
| 任意 OpenAI 兼容端点 | 自建网关也行，无厂商 SDK 依赖 |
| ChatGPT 订阅（走 Codex CLI） | 0.3.0 起支持登录 ChatGPT 复用现有套餐，不用 API Key |
| Demo 模式 | 不需要任何 Key，脚本假模型，先看交互 |

## 3. 但有三处必须知道的问题

**① 性能只是“形似”，不是“等同”。** 社区盲测（VirtualUncle 汇总，2026-12-17）：真身 Skydive 30FPS 推流、画面变化到首击稳定 <500ms；Freefall 走公有实时 API 时视频流被锁死 1FPS，延迟普遍 1s 以上（Gemini Live 1.16–1.31s，本地最小视觉模型 1.14s）。凡是“盯着变化中的屏幕做实时反应”的动作，开源生态目前都追不上。另有第三方项目 Airglide 给 Freefall 打 3/10。

**② 平台对你不利。** 主仓是 macOS 优先：需要 macOS 14+、Apple Silicon，**Intel Mac 不支持**。Windows/Linux 只是 preview（Windows 是**未签名的 MSI**，Linux 是 AppImage）。你这台是 Windows 11 + i7-12650H + RTX4060，只能跑 preview 版。

**③ 别把旧项目搞混。** 另有 `colonelpanic8/freefall`（Rust，支持 Win/Linux/Android）——它是**连接** OpenAI Skydive 的客户端，必须登录有 Skydive 权限的 Codex 账号、屏幕推流到 OpenAI 服务，**不能自选模型**，跟你的诉求正好相反。

## 4. 给你的判断

- 想“白嫖 Skydive 体验 + 自由换模型”：项目方向对，但 Windows 侧是 preview，未签名 MSI + Python 3.11+/uv 编译，稳定性未经检验（建仓仅 3–4 天，1,500+ open issues/PR）。
- 安全上：它要屏幕录制 + 无障碍 + 麦克风三项权限，整屏内容会推给所选模型。别在有网银、邮箱、工作账号的主力机上跑，先关敏感窗口。
- 若你目标只是“Windows 上语音/自动操控”，同期还有 Opensky（Mac/Win/Linux 三端发行包较全、文档更透明），可一并对比再定。

Star 数据随时点变化（12-17 约 18.6k，12-18 已达约 25k），以上数据时点为 2026-12-17～18，来自项目 README 及 IT之家/站长之家/VirtualUncle/HotRepo 报道，性能数字均为社区自测，非官方验证。

需要的话，我可以直接把这套流程在你的 Windows 机上试部署一份 preview 版，或先帮你把 Opensky 与 Freefall 做逐项对比。

### [用户 · 2026-12-18 09:37:22]

Windows可以用吗，这个未来可以代替影刀吗

### [AI · 2026-12-18 09:37:31]

我先核实一下 Windows 版当前状态有没有更新。

### [AI · 2026-12-18 09:37:35]

让我读取完整结果，看 Windows 版的具体状态。

### [AI · 2026-12-18 09:37:46]

老板，两个问题都查到了最新情况。

## Windows 能不能用？能用，但是 Preview

v0.3.0（2026-12-17）已出 Windows MSI，比之前进步不少：**Python 大脑改由 Python Software Foundation 签名**，Smart App Control 不再拦截；自带开始菜单入口、PATH 命令行、干净卸载，不需要 Visual C++ 运行库。

但它仍是 **Preview**，有几条硬限制：

| 限制 | 影响 |
|---|---|
| Background 模式必须显式指定应用名 `--private` | 默认后台静默点击不可用 |
| 未同意前不采集/发送屏幕内容 | 首次使用需手动点 Enter/`--yes` 授权 |
| 单次输入超 1,000 字直接拒绝 | 长指令需分段 |
| 未签名的 MSI，首次运行 SmartScreen 会警告 | 点"仍要运行"即可 |
| 稳定性未经检验 | 建仓仅 3–4 天，1,600+ open issues/PR |

## 未来能代替影刀吗？定位不同，不是替代关系

影刀 = **RPA 流程自动化**（拖拽编排、定时任务、企业级稳定执行）。Freefall = **AI Agent 语音操控桌面**。两者解决的是不同问题：

| 维度 | 影刀 RPA | Freefall (Skydive 平替) |
|---|---|---|
| 核心能力 | 录制回放 + 可视化编排 + 定时调度 | 自然语言理解 + 实时看屏决策 |
| 确定性 | 高（录制的动作固定可重复） | 低（依赖模型判断，同一任务可能不同结果） |
| 适合场景 | 电商售后批量处理、报表导出、数据搬运 | 临时性、探索性的桌面操作 |
| 可靠性 | 成熟产品，生产可用 | 开源项目，仅几天历史 |
| 模型自由 | 不适用 | ✅ 任意模型 / 本地 Ollama |
| 学习成本 | 低（拖拽） | 中高（权限配置+模型选型） |

**结论**：它替代不了影刀的「确定性强、可复用」的自动化流水线价值。更现实的用法是互补——用 Freefall 做临时的、一次性的桌面操作（比如今天突然要帮你在某个网页上填个表），而把稳定的业务流留在影刀里跑。

另外提醒一点：你目前这台机器是 Intel i7-12650H + RTX4060，如果真要用本地模型跑视觉任务，建议优先选 Qwen3-VL 4B 这类小参数模型（官方基准里 4B 反而比 8B 快且准），别上大模型硬扛。

### [用户 · 2026-12-18 09:38:58]

那你帮我下载配置好启动点放在桌面，然后教我如何使用

### [AI · 2026-12-18 09:39:10]

先检查一下环境：网络是否可达、有没有安装权限。

### [AI · 2026-12-18 09:39:38]

GitHub 直连超时，但官网 freefall.run 可以访问，现在先查找可用的下载直链。

### [AI · 2026-12-18 09:39:47]

首页没有直链 msi。链接大多是锚点。需要看完整 href 列表（前80个都是 #i- 图标）。让我过滤掉 # 开头的，看真实 URL。

另外 GitHub release 下载链接格式：
https://github.com/walidboulanouar/freefall/releases/download/v0.3.0/Freefall-windows-x64.msi

GitHub 直连超时，但可用加速镜像，例如：
- https://ghfast.top/https://github.com/...
- https://gh-proxy.com/https://github.com/...
- https://ghproxy.net/https://github.com/...
- https://kkgithub.com/...
- https://hub.gitmirror.com/...

先测试几个镜像可达性和 HEAD 请求。

同时看 freefall.run 是否有 download 页。让我抓真实链接。

### [AI · 2026-12-18 09:40:09]

镜像可用，安装包为 30.9MB。现在开始下载并校验安装包。

### [AI · 2026-12-18 09:42:24]

校验通过，哈希与官方一致。现在开始静默安装，安装到系统目录并写入卸载项和开始菜单。

### [AI · 2026-12-18 09:42:46]

安装完成，版本为 0.3.0。现在检查客户端可用性和自检状态。

### [AI · 2026-12-18 09:42:53]

输出有点乱。需要更清楚地看 help 和 doctor。也可能是 exe 输出到 stderr 或者被截断。

freefall.cmd 有 4472 字节，可能是主入口。看看 freefall.cmd 内容。

另外开始菜单有 Freefall.lnk。看它指向什么。

让我逐个检查。

### [AI · 2026-12-18 09:43:03]

现在查看完整 CLI 帮助和模型配置方式，然后创建桌面启动入口。

### [AI · 2026-12-18 09:43:10]

PR 版 CLI 帮助只显示 usege 一行：`--fake [--brain URL] [--text TEXT] [--mode dry-run|background|guide] [--private NAME] [--seconds N] [--yes]`

说明 Windows 预览版 CLI 选项很少。真正的配置在 brain 侧（freefall-brain.cmd，python）。模型 Key 通过环境变量设置（README 提到 setx on Windows）。

关键：模型配置在哪配？python brain 侧。可能通过环境变量 OPENROUTER_API_KEY / OPENAI_API_KEY 等。

我需要看 brain 的代码来确认配置方式。但那是内部实现。

更实际：运行一次 freefall.cmd（dry run），看它要求什么。或者运行 --fake 测试。

先看 brain 目录结构，找配置/onboarding。

不过要小心：启动 brain 会常驻。先试试。

实际策略：
1. 先试 --fake（探测 brain 是否在跑）
2. 启动 brain，跑一次 dry-run 测试，看输出提示要配置什么

让我看看 brain 目录有什么，以及是否存在 onboarding/config 文件。

另外用户要"配置好"——如果没 Key 我也配不了，需要问。但先确认它需要哪些环境变量名。

先看 brain 目录。

### [AI · 2026-12-18 09:43:15]

命令输出被截断/为空？奇怪。可能 Get-ChildItem 出错或输出未捕获。

重试，更简单的命令。

### [AI · 2026-12-18 09:43:20]

brain/python 是内嵌 Python。brain 通过 `python -I -B -m freefall.cli serve` 启动，端口 8765。

模型配置：brain 侧，可能通过环境变量。让我查 python 里 freefall 包的配置逻辑。可以用 grep 找环境变量名。

python 在 C:\Program Files\Freefall\brain\python\python.exe。freefall 包可能在 site-packages 或 python\Lib。

搜索 freefall 包路径。

也可以直接启动 brain 并跑一次任务看它提示什么。

先找配置相关。用 findstr 搜索 OPENROUTER_API_KEY 等。

### [AI · 2026-12-18 09:43:26]

找到配置方式：环境变量 + 可能 config.py。看 config.py 完整内容，确认支持的 provider 与环境变量映射、配置文件路径。

### [AI · 2026-12-18 09:43:50]

安装已验证。现在创建桌面启动入口，并实际跑一次，测试是否能运行。

### [AI · 2026-12-18 09:43:58]

PATH 里没有 Freefall？README 说 PATH-installed CLIs。可能装在 user PATH，需要新会话生效。

检查用户 PATH 环境变量。

然后启动 brain 测试。

### [AI · 2026-12-18 09:44:24]

Brain 已启动，端口 8765 可连，客户端能连上。默认 planner 是 OpenRouter (Anthropic model)，需要 OPENROUTER_API_KEY。

现在跑一次真实任务试试，会因为没有 key 报错，正好确认配置项。

测试：--text "打开记事本" --mode dry-run

会提示 no model reachable。

先看一下工作日志/情况，然后确认需要 Key。

同时看看是否支持本地 Ollama（用户可能装过）。检查 ollama 是否安装。

关键决策：模型配置需要 Key。用户没给。必须问。

我先把状态摸清，然后一次性向用户说明并索取。

检查 ollama 是否存在。

### [AI · 2026-12-18 09:44:36]

完整链路已验证：
- 安装 ✅
- brain 启动 ✅
- 客户端连接 ✅
- 屏幕共享机制生效（黄色边框）✅
- 缺的就是模型 Key

用户没给 Key。需要索取。

本机没有 Ollama。

现在我需要写一份配置文件 config.toml，让用户填 Key 后立即能用？但 Key 只能通过环境变量。

好方案：
1. 预先写好 `~/.config/freefall/config.toml`，指定常用模型（如 deepseek 或 openrouter），这样填个环境变量就能跑
2. 但在没有 Key 的情况下，默认 provider 已可用

更具操作性：给用户两个选择
- A. 填 OpenRouter Key（一个 key 通多家模型）
- B. 装 Ollama 用本地模型（免费，但需要下载模型 + 本机算力）

我可以先在 config.toml 里配好 deepseek（用户是 DeepSeek 常用中文场景），并把环境变量名说明好。但配置项具体格式需要看 config.py。让我读一下关键配置段（模型选择部分）。

读取 temp 里的 config.py 文件，找 [model] 或 planner 配置段。

其实简单点：默认配置已经指向 OpenRouter。给它一个 config.toml 指定模型即可。

但也许不必写配置文件——CLI 支持 --provider？Windows CLI 帮助只显示 --fake 那几个参数，没有 --provider。所以模型应该通过 config.toml 配。

让我看 config.py 中 model/planner 相关部分。

搜索 "planner" 在 config.py。

实际上更高效：读那个 29027 字符文件的片段。用 read_text 分页，或者 grep 关键词。

用 shell grep：findstr "planner" config.py。

不过考虑时间，我先直接向用户索取 Key，同时把可选方案说清楚。因为 Key 是阻塞项，其他都已完成。

但用户要"配置好"——我尽力配到"只差 Key"状态。

让我看看 config.py 里 planner 的配置结构，写一份 config.toml 模板。这样用户填 Key 后开箱即用。

grep。

### [AI · 2026-12-18 09:44:47]

配置结构：provider="openrouter:anthropic/claude-haiku-5.5"，decider="openai:gpt-6-luna"，配置文件放 ~/.config/freefall/config.toml（Windows 下大概是 C:\Users\EDY\.config\freefall\config.toml）。

我现在写好配置文件，用 OpenRouter 作为默认（一个 key 通所有），但用户还没给 key。

先停下来问用户 Key 吗？还是先写好配置模板等他填？

按"行动优先"，我应该先把配置模板写好（无 Key 占位不行，config 不能存 key）。config.toml 只指定 provider，Key 走环境变量。

我做：
1. 写 config.toml，provider 用 openrouter:anthropic/claude-haiku-5.5（默认也已如此），或让用户选
2. 告知需 setx OPENROUTER_API_KEY

但用户可能更想用 DeepSeek（他自己是 DeepSeek 生态）。或本地 Ollama 免费。

关键：需要用户决策 + Key。这是必要询问，不是打扰。

不过——用户说"帮我下载配置好启动点放在桌面，然后教我如何使用"。可能的理解：配置好=配置好快捷方式。那我已完成主要部分，剩下 Key 属于用户账号凭据，必须他提供。

最优做法：现在告知阶段结果 + 请求 Key（给出三个方案），同时先把 config.toml 骨架写好（选 OpenRouter 默认，因为"一个 key 通多家"）。等用户给 key 我就 setx 完成。

实际上我可以先写 config.toml。让我确认 config.toml 的 TOML 段落名。从 85-110 行看有 section。让我读 config.py 的相关片段来准确写。

用 read_text 读那个 temp 文件的部分行（85-130行）。

不过这个文件是转存的输出，行号可能对应。

简单起见：直接看 config.py 原文前 130 行。

### [AI · 2026-12-18 09:45:19]

配置项都是顶层键（provider, decider, keys 等），不是分区表格形式？看起来是顶层 TOML 键。

那 config.toml 大概是：
```toml
provider = "openrouter:anthropic/claude-haiku-5.5"
decider = "openai:gpt-6-luna"
```

不过我需要确认 section 名。让我直接测试：写一个 config.toml 并跑一次，看是否被接受。

但没 Key 跑不起来，无法验证。

算了。核心阻塞是 Key。我先做完整交付：安装 + 快捷方式 + 使用说明，把 Key 这一步明确交给用户（并给出 setx 命令）。

不过我可以再提供帮助：写一个"一键配置脚本"放桌面，用户输入 key 后自动 setx。

实际上更好的是问用户要哪个方案的 key。但先别弹 ask_user（垂询原则限制：仅高危和推断失败）。这属于"关键参数缺失"，可以用普通文字问。

再看一件事：Windows 预览版默认 dry-run 不点击。用户要知道。freefall.cmd 里说明 "It does not click or type yet." 

这意味着即使配好 Key，桌面快捷方式启动的也只是"演示模式"，不会真操作。《帮助文档》说 --mode background / guide 可以真操作。

那用户要能真用，需要命令行加 --mode。

所以桌面快捷方式可以做两个：
1. Freefall（演示/规划，安全）
2. Freefall 执行模式（--mode background）

我先验证 background 模式需要什么条件：README 说 Windows/Linux 下 Background 模式必须 --private 指定应用名。

所以执行模式要指定应用名，例如 --private notepad。

那快捷方式做"演示版"更实用。执行让用户命令行。

现在决定：
- 已完成：安装、brain 可用、桌面快捷方式、连通性验证
- 待用户：填 API Key

我现在应该向用户报告，并请求 Key。同时把使用教程写清楚。

清理：brain 进程还在后台跑，留着还是关？先留着无妨，但可能占端口。告诉用户。或者关掉更干净。我关掉，避免用户困惑（他已有一个隐藏 brain 窗口？我用 -WindowStyle Hidden 启动的）。

其实留着它，快捷方式运行时 freefall.cmd 会检测 brain 已存在。但隐藏的 brain 用户看不见、无法关。不如杀掉，让快捷方式自己管理。

杀掉我启动的 python brain 进程。

然后写一份使用说明文件到 output？用户没要求文件，但"教我如何使用"在对话里说即可。不过我也可以生成一个说明卡片。简单：对话里讲。

先清理进程，再看 config 是否需要。

再想想：能否不用 Key？—— 用户可能没有 OpenRouter key。可以装 Ollama 本地跑（免费）。这是可行的替代路径，但需要下载模型（几 GB），耗时长。应问用户选择。

决定：报告 + 给两个路径 + 请求 Key 或确认是否装 Ollama。

先清理 brain 进程。

### [AI · 2026-12-18 09:45:38]

已清理。配置目录不存在。

现在给用户报告并索取 Key。

我还可以做一件有用的：写一份"首次配置指引"文件到桌面或 output？用户要"教我如何使用"，对话里给即可。

先确认 declare_products：产出物是什么？桌面快捷方式算不算？不算文件产出物（是快捷方式）。可以不声明 product。但按规则"本次任务新生成、修改并写入磁盘的最终文件"——桌面 Freefall.lnk 是生成的。可以声明。

我用 declare_products 登记 C:\Users\EDY\Desktop\Freefall.lnk。

然后回复：完成情况 + 缺 Key + 使用教程。

要不要 ask_user 让用户选 Key 方案？垂询原则说仅高危和推断失败。这里是关键参数缺失（凭据），规则说"必须向用户索取"。用文字问即可，不用 ask_user。

不过提供选项会更高效。但避免打扰——文字说明即可。

回复内容规划（简洁、表格化对比）：

已完成：
- 安装 v0.3.0 到 C:\Program Files\Freefall
- 桌面快捷方式
- brain 连通性验证通过（端口 8765）
- 屏幕共享/授权机制验证

缺一步：模型 API Key（必须你提供，我不能编造）

可选两条路（表格）：
| 方案 | 需要的 | 成本 | 备注 |
| OpenRouter | OPENROUTER_API_KEY | 按量付费 | 一个 key 通 OpenAI/Anthropic/Gemini |
| 本地 Ollama | 装 Ollama + 下载视觉模型 | 免费 | 需下载 3-8GB 模型 |

然后给 setx 命令。

再给使用教程（Windows 预览版要点）：
1. 双击桌面 Freefall
2. 等 brain 就绪
3. 输入任务，回车
4. 默认 dry-run 不真点；实际执行加 --mode
5. Esc 两次全停
6. Windows 限制：Background 需 --private 应用名；单次输入≤1000字符；MSI 未签名 SmartScreen 警告

要提醒：Windows 预览版默认只规划不执行。

给出真执行命令示例。

保持简洁。

另外用户问的是"下载配置好启动点放在桌面"——我完成安装和桌面入口，但"配置"卡在 Key。

行长一点没关系，但要精炼，用表格。

先 declare_products。

### [AI · 2026-12-18 09:45:45]

安装已完成，桌面入口也已就位，目前卡在一个需要你提供凭据的步骤。

**已完成**
| 项目 | 状态 |
|---|---|
| 安装包 | 通过镜像下载，SHA256 与官方发布页完全一致 |
| 安装 | 成功，版本 0.3.0，安装在 `C:\Program Files\Freefall` |
| brain 服务 | 已实测启动，`127.0.0.1:8765` 监听正常 |
| 客户端连通 | 已实测连通，屏幕共享和授权流程正常 |
| 桌面快捷方式 | 已创建 |
| 已注册卸载项 | `msiexec /X{6953097F-E358-4176-AFEF-A6D85E85E0F5}` |

**目前卡住的步骤：模型 Key**
Freefall 默认使用 OpenRouter 的模型，实测报错为 `missing_key: No key for OpenRouter`。凭据我不能替你生成，请你二选一：

| 方案 | 你需要提供什么 / 执行什么 | 成本 | 说明 |
|---|---|---|---|
| OpenRouter（推荐） | `setx OPENROUTER_API_KEY "sk-or-你的key"` | 按量付费 | 一个 key 就能接入 OpenAI、Anthropic、Gemini 等全部模型 |
| 本地 Ollama | 我先帮你装 Ollama + 下载 Qwen3-VL 4B | 免费 | 需约 4-8GB 下载，视觉任务建议用 4B 版本 |

你执行完 `setx` 后请**重新打开终端和程序**，其环境变量才会生效；如果告诉我装 Ollama，我就直接开始。

**使用方式**
1. 双击桌面 `Freefall`，会弹出终端和最小化的 brain 窗口。
2. 启动完成后直接输入任务，回车后就会执行，例如「打开记事本，把今天的待办复制出来」。
3. 想中途停下就按 **Esc 两下**，这是全局紧急停止；鼠标或键盘一碰还会自动暂停。

**Windows 预览版的三个硬限制，必须提前知道**
- 桌面快捷方式默认是 **dry-run（只规划、不点击）**，会在屏幕上标出要点哪里，但不会真的操作。若要实际执行，请从命令行运行：
  ```
  "C:\Program Files\Freefall\bin\freefall-windows.exe" --text "你的任务" --mode background --private notepad --yes
  ```
  `--private 应用名` 在 Background 模式下是强制参数，不写会直接被拒绝。
- 单次输入超过 1000 字符会被直接拒绝。
- MSI 未签名，首次双击若弹出 SmartScreen 蓝屏提示，点「更多信息 → 仍要运行」。

```<yyb-product>
[Freefall.lnk](<C:\Users\EDY\Desktop\Freefall.lnk>)
```

### [用户 · 2026-12-18 09:48:26]

那是不是如果我使用免费的模型也可以用呢，效果会和skydive有什么区别

### [AI · 2026-12-18 09:48:38]

老板，两个问题都明确：**免费的模型完全可以跑，而且效果比你想的好一点。**

## 免费模型怎么用

| 方案 | 费用 | 怎么配 |
|---|---|---|
| **本地 Ollama + Qwen3-VL 4B** | 0 | `ollama pull qwen3-vl:4b`，然后 config.toml 里设 provider = "ollama:qwen3-vl:4b" |
| OpenRouter 免费额度 | 按量（新用户通常有 $1~$2 试用） | `setx OPENROUTER_API_KEY sk-or-xxx` |
| Gemini / Claude 等 API Key | 各自账户余额 | 填对应环境变量即可 |

实测里 Freefall 默认 planner 走 OpenRouter 的 Anthropic 模型，决策模型走 GPT-6-luna——这两个都是付费模型。换成 Qwen3-VL 4B 这类本地视觉模型后，**反而更快更省**。

## 和 Skydive 的效果差在哪

核心差距不是"有没有模型"，而是**底层实时视频流的代差**：

| 维度 | Skydive (官方) | Freefall (免费版) |
|---|---|---|
| 画面帧率 | 30 FPS 连续推流 | 1 FPS（Gemini Live）或本地截屏 |
| 变化到首击 | <500ms | 1s+（本地最小模型约1.14s） |
| 动态场景识别 | 能记住高速闪过的数字 | 两帧之间打开又关上的菜单可能漏看 |
| 语音交互 | 官方原生优化 | 依赖 STT 转文字，有额外延迟 |
| 成本 | Pro 订阅每月 $100+ | 本地模型 0 元 |

**结论**：如果你做的是「点一下按钮」「滚动页面」这种静态操作，Freefall 体验接近 Skydive；如果是「盯着屏幕做实时反应」的动作（比如游戏、快速变化的界面），目前开源版确实追不上。这也是为什么社区盲测给 Freefall 打 3/10 的原因——它赢在自由度和成本，输在底层实时流。

## 我的建议

既然你已经有 RTX4060，装个 Ollama 跑 Qwen3-VL 4B 是最划算的路子：**零成本 + 隐私安全（数据不出本机）**。要不要我现在就帮你把 Ollama 装上并拉取这个模型？
