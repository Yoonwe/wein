---
rounds: 1
type: 主动提问
time_range: 2026-12-21 16:34 ~ 2026-12-21 16:35
---

# 评估OpenSky项目

> 完整提问：opensky这个开源项目怎么样

> 会话元信息
> - 对话轮次：1 轮
> - 类型：主动提问

---

### [用户 · 2026-12-21 16:34:34]

opensky这个开源项目怎么样

### [AI · 2026-12-21 16:34:37]

用户问的是"opensky这个开源项目怎么样"。这是一个关于开源项目的评价问题。我需要先确认 opensky 是什么项目，然后给出评价。

opensky 可能指多个项目：
1. OpenSky Network - 一个开源的空中交通监控网络（ADS-B 数据）
2. OpenSky - 其他同名项目

我应该先搜索确认一下，然后给出评价。让我搜索一下。

### [AI · 2026-12-21 16:34:42]

搜索结果主要指向 saadkamal/opensky，这是 OpenAI Skydive 的开源替代方案。但用户问的"opensky"可能指多个项目。让我再搜索一下 OpenSky Network（ADS-B 数据）来确认用户可能指的是哪个项目。

实际上，从搜索结果看，saadkamal/opensky 是最近（2026年12月）很火的项目，与 OpenAI Skydive 相关。而 OpenSky Network 是一个更老的项目（2009年创立）。

我应该搜索确认一下，看看哪个更符合用户的意图。考虑到用户是 RPA 工程师兼 vibe coding 工程师，可能对 AI agent / computer-use 方向感兴趣。让我再搜索一下 OpenSky Network 来对比。

### [AI · 2026-12-21 16:34:47]

两个项目都存在：
1. saadkamal/opensky - OpenAI Skydive 的开源替代方案，AI 桌面代理（6616 stars）
2. openskynetwork - OpenSky Network，ADS-B 空中交通监控网络

用户问"opensky这个开源项目怎么样"。由于用户是 RPA/vibe coding 工程师，可能对 AI agent / computer-use 方向更感兴趣。但为了准确回答，我应该说明这两个项目并给出评价。

让我再搜索一下 saadkamal/opensky 的更多细节来给出更完整的评价。

### [AI · 2026-12-21 16:35:12]

老板，同名项目有两个，先说结论：如果你关注的是 **AI 桌面代理**，那大概率是 saadkamal/opensky；如果是 **航空数据监控**，则是 openskynetwork。下面按你的技术背景给个对比：

| | saadkamal/opensky | OpenSky Network (openskynetwork) |
|---|---|---|
| 定位 | OpenAI Skydive 的开源平替，AI 桌面智能体 | ADS-B 空中交通监控网络 |
| Stars | ~6,600+（2026-12-18） | opensky-api 4,774 stars；tar1090 353 forks |
| 协议 | MIT | GPL v3.0 |
| 语言 | JavaScript (Electron + Node) | Python、Java、Shell、TeX |
| 核心能力 | 语音/文字操控桌面：打开应用、点击、滚动、跨窗口输入 | 全球飞机实时追踪、航班数据 API、多站联合定位(MLAT) |
| 适合谁 | Windows/Linux/Mac 上想本地跑 AI agent 的人；computer-use 开发者参考实现 | 航空数据研究、ADS-B 接收机部署者 |

**saadkamal/opensky 简评：**
- 亮点：迭代极快（v0.8→v0.9.1 仅用约 3 天），支持 ChatGPT/Gemini Live 或 Ollama+Whisper 离线运行，隐私友好，架构模块化易扩展
- 短板：刚起步不久，生态和稳定性待验证；依赖外部 LLM API 时需自备密钥
- 你的场景契合度：作为 vibe coding/RPA 工程师，它本质是「AI 手眼」自动化层，可与你现有影刀 RPA 形成互补——RPA 做流程编排，Opensky 做自然语言驱动的桌面执行

需要我深入看它的代码结构、安装方式，还是直接帮你跑起来试试？
