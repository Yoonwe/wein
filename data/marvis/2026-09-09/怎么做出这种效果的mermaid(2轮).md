---
rounds: 2
type: 主动提问
time_range: 2026-09-09 14:22 ~ 2026-09-09 14:24
---

# 怎么做出这种效果的mermaid

> 完整提问：怎么做出这种效果的mermaid

> 会话元信息
> - 对话轮次：2 轮
> - 类型：主动提问

---

### [用户 · 2026-09-09 14:22:49]

怎么做出这种效果的mermaid

### [AI · 2026-09-09 14:22:53]

用户想根据图片内容了解如何做出这种效果的mermaid。我先分析图片内容。

### [AI · 2026-09-09 14:23:33]

老板，这类图是 **Mermaid flowchart（流程图）** 做的，核心手法就 4 个：`subgraph` 分组、`classDef` 自定义颜色、不同节点形状、箭头变体。下面按你图里的元素逐一拆解。

## 效果 → 语法对照

| 图里看到的效果 | Mermaid 写法 | 说明 |
|---|---|---|
| 深灰/灰底大分组框 | `subgraph 组名` … `end` | 承载模块分组的容器 |
| 圆角矩形节点（紫色服务、绿/蓝/金节点） | `A("文字")` | 小括号=圆角矩形 |
| 矩形节点（模块框） | `A["文字"]` | 方括号=普通矩形 |
| 菱形决策点 | `A{"验证通过?"}` | 花括号=菱形 |
| 斜角矩形（右侧存储/日志模块） | `A[/"存储模块"/]` | 斜杠方向决定斜角方向 |
| 数据库圆柱 | `A[("数据库表")]` | 带括号嵌套 |
| 实线箭头 | `A --> B` | 主流程/调用 |
| 虚线箭头 | `A -.-> B` | 条件分支、失败路径 |
| 自环 | `A --> A` | 内部循环/重试 |
| 节点/线条上的文字 | `A -->|"文字"| B` | 或 `A --> B \|文字\|` |
| 紫/绿/蓝/红/金/白配色 | `classDef 类名 fill:...,stroke:...` | 先定义再 `:::类名` 引用 |
| 布局方向 | `flowchart TB` / `LR` | 上下或左右排布 |

## 还原度最高的模板

```mermaid
flowchart TB

    subgraph S1["接入层"]
        direction LR
        U("用户登录请求"):::green
        AG["API 网关"]:::red
    end

    subgraph S2["核心服务层"]
        direction LR
        Auth("身份验证服务"):::purple
        Perm("权限管理服务"):::purple
        Risk("风控引擎"):::gold
        SMS("短信验证码服务"):::blue
        Log("日志服务"):::blue
    end

    subgraph S3["数据层"]
        direction LR
        DB[("数据库表")]:::white
    end

    subgraph S4["存储模块"]
        ST[/"对象存储"/]
    end

    U --> AG
    AG --> Auth
    AG --> Risk
    Risk -->|"放行"| Perm
    Auth -.->|"否"| SMS
    Auth -->|"是"| DB
    SMS --> AG
    DB --> DB
    Auth --> Log
    Perm --> Log
    Risk --> ST

    classDef green fill:#8bc34a,stroke:#33691e,color:#fff
    classDef red fill:#e53935,stroke:#b71c1c,color:#fff
    classDef purple fill:#ab47bc,stroke:#6a1b9a,color:#fff
    classDef blue fill:#1e88e5,stroke:#0d47a1,color:#fff
    classDef gold fill:#ffb300,stroke:#e65100,color:#1b1b1b
    classDef white fill:#ffffff,stroke:#546e7a,color:#263238
```

## 关键技巧

1. **颜色分组不靠手写每个节点**：先 `classDef xxx fill:...` 声明样式类，节点后加 `:::xxx` 即可批量上色，改色只动一处。
2. **subgraph 里的方向**：默认子图跟全局方向，图里左右列效果需要 `direction LR` / `TB` 单独控制。
3. **标题**：`flowchart TB` 后可加注释或直接在图外用 `<center>` 写标题；想带标题边框就用最外层再包一层 subgraph。
4. **预览调试**：贴到 [mermaid.live](https://mermaid.live) 即时看效果再调颜色。
5. **差异点**：原图那种"开放空心箭头"Mermaid 原生不支持，`-->`/`-.->` 是实心箭头，视觉上接近但不完全一致，不影响结构表达。

如果要把某个具体节点形状、颜色或分支逻辑还原成完整代码，把细节告诉我，我可以直接给你生成一份。

### [用户 · 2026-09-09 14:23:52]

我不要曲线

### [AI · 2026-09-09 14:24:04]

老板，Mermaid 默认连线是平滑曲线，改直线只需在开头加一行 `init` 配置，选 `linear`（斜直）或 `step`（直角阶梯）两种：

```mermaid
%%{init: {"flowchart": {"curve": "linear"}}}%%
flowchart TB
    A("用户登录请求") --> B["API 网关"]
    B --> C{"身份验证服务"}
    C -->|"是"| D["权限管理服务"]
    C -.->|"否"| E["短信验证码服务"]
```

想更贴近架构图的横平竖直风格，推荐用 `step`：

```mermaid
%%{init: {"flowchart": {"curve": "step"}}}%%
flowchart TB
    subgraph S1["接入层"]
        direction LR
        U("用户登录请求"):::green
        AG["API 网关"]:::red
    end

    subgraph S2["核心服务层"]
        direction LR
        Auth("身份验证服务"):::purple
        Risk("风控引擎"):::gold
        SMS("短信验证码服务"):::blue
    end

    U --> AG
    AG --> Auth
    Risk -->|"放行"| Auth
    Auth -.->|"否"| SMS

    classDef green fill:#8bc34a,stroke:#33691e,color:#fff
    classDef red fill:#e53935,stroke:#b71c1c,color:#fff
    classDef purple fill:#ab47bc,stroke:#6a1b9a,color:#fff
    classDef gold fill:#ffb300,stroke:#e65100,color:#1b1b1b
    classDef blue fill:#1e88e5,stroke:#0d47a1,color:#fff
```

两种区别：

| 配置 | 连线形态 | 适用 |
|---|---|---|
| `curve: "linear"` | 直线连接，带斜角转折 | 简洁数据流 |
| `curve: "step"` | 直角折线，横平竖直 | 架构图、原图这类框图 |

只改第一行即可，节点、颜色、虚线逻辑都不用动。
