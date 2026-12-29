---
rounds: 4
type: 主动提问
tags: [编程开发]
time_range: 2026-08-12 13:43 ~ 2026-08-12 13:49
---

# 我想要通过rpa导出指定网页的har文件

> 完整提问：我想要通过rpa导出指定网页的har文件，有方法可以做到吗

> 会话元信息
> - 对话轮次：4 轮
> - 类型：主动提问

---

### [用户 · 2026-08-12 13:43:00]

我想要通过rpa导出指定网页的har文件，有方法可以做到吗

### [AI · 2026-08-12 13:43:31]

可以做到。HAR（HTTP Archive）本质是浏览器网络请求的 JSON 快照，RPA 场景下有几条成熟路线，按实现成本排序：

| 方案 | 实现方式 | 优点 | 缺点 | 推荐度 |
|------|---------|------|------|--------|
| Playwright 录制 | `record_har_path` 参数，浏览器操作完自动落盘 HAR | 一行参数搞定，可自定义录制范围，不依赖外部工具 | 需要 playwright 环境（影刀 Python 指令里可跑） | ★★★★★ |
| Selenium-wire | `driver.har` 直接取 HAR dict | API 简单，逻辑清晰 | chromedriver 版本需严格匹配，偶尔有兼容坑 | ★★★★ |
| Fiddler / Charles | 浏览器走代理，操作完手动 Export Sessions → HAR | 零代码，最不折腾，还能看实时流量 | 需要手动导出，不适合全自动流程 | ★★★★ |
| Chrome netlog 转 HAR | 启动参数加 `--log-net-log=xx.json`，结束后用 netlog-to-har 转换 | 无需侵入代码 | 转换需额外工具，流程繁琐 | ★★ |

推荐组合：**影刀做页面操作 + Playwright 录制 HAR**。在影刀的「Python 指令」节点里跑这段即可：

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
        record_har_path=r"D:\output\page.har"  # 关闭 context 时自动写盘
    )
    page = context.new_page()
    page.goto("https://目标网址")
    # 在这里做你的页面交互，全部请求都会被记录
    context.close()
    browser.close()
```

要点：
- HAR 在 `context.close()` 时才写盘，记得先关闭 context 再取文件
- 只记录指定页面：用完即关 context，不影响其他标签页
- 影刀里如果不想走 playwright，退而求其次用 selenium-wire 也只需 `json.dump(driver.har, f)` 一行

如果你告诉我目标网页、需要录制的交互动作（比如登录后点几个页面），我可以直接帮你写好完整的影刀 Python 指令脚本，产出到 output 目录。

### [用户 · 2026-08-12 13:45:00]

纯自动可复用的方案呢

### [AI · 2026-08-12 13:45:18]

可以。纯自动可复用的核心就三件事：**headless 无人值守 + 参数化脚本 + 外部调度触发**。一次写好，之后喂 URL 就出 HAR，全程零人工。

## 架构

```
输入（URL 列表 / 配置文件）
   ↓
Playwright headless（record_har_path 自动落盘）
   ↓
输出（每个 URL 对应一个 .har）
   ↓
触发：Windows 计划任务 / 影刀定时 / 命令行批处理
```

## 可复用脚本骨架

```python
import sys, json, time
from pathlib import Path
from playwright.sync_api import sync_playwright

def export_har(url: str, out_path: str, wait_sec: int = 3) -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)          # 纯自动关键：无头
        context = browser.new_context(
            record_har_path=out_path,
            record_har_url_filter="*",                       # 可改 "*://api.example.com/*" 只录关键域
        )
        page = context.new_page()
        page.goto(url, wait_until="networkidle", timeout=60000)
        time.sleep(wait_sec)                                 # 兜底等异步请求
        context.close()                                      # HAR 在此刻写盘
        browser.close()
    return out_path

if __name__ == "__main__":
    # 入参：URL 或 URL 列表文件，输出目录
    targets = sys.argv[1:] if len(sys.argv) > 2 else [sys.argv[1]]
    out_dir = Path(sys.argv[-1] if len(sys.argv) > 2 else ".")
    for i, url in enumerate(targets):
        export_har(url, str(out_dir / f"har_{i}_{int(time.time())}.har"))
```

## 三种复用形态

| 形态 | 做法 | 适用 |
|------|------|------|
| 命令行批处理 | `python export_har.py url1 url2 ... 输出目录` | 临时批量导出 |
| 影刀指令封装 | 包成 Python 指令节点，输入=URL+输出目录，输出=HAR 路径列表 | 作为 RPA 流程的可复用子流程 |
| 定时无人值守 | Windows 计划任务/影刀定时任务触发，每天定点跑 | 周期性抓取（如监控接口变更） |

## 复用要点

- **登录态复用**：需要登录的站点，首次手动登录后 `context.storage_state(path="state.json")` 存凭据，之后每次 `new_context(storage_state="state.json")` 免登录
- **录制范围裁剪**：`record_har_url_filter` 指定只录目标 API 域名，HAR 体积可控
- **失败不中断**：单 URL 失败记录日志继续下一个，保证批处理跑完
- **版本锁定**：脚本开头 `pip install playwright && playwright install chromium` 写好依赖说明，换机器一条命令恢复

需要的话，我可以直接把这套脚本写成完整的影刀 Python 指令（带 inputs/outputs 定义和日志输出），放到 output 目录，你说一声即可。

### [用户 · 2026-08-12 13:46:04]

我需要把这个指令放到影刀当中我应该怎么做，需要输入什么参数

### [AI · 2026-08-12 13:48:25]

我直接把这套方案写成标准的影刀 Python 指令文件，你导入即可用。先落盘：

### [AI · 2026-08-12 13:48:29]

文件已写入。现在需要：
1. declare_products 登记产出物
2. 回复用户：放置步骤 + 参数说明

先 declare_products。

### [AI · 2026-08-12 13:48:53]

指令文件已生成。放置与使用步骤如下：

## 一、导入影刀

1. 打开影刀 RPA 编辑器，左侧面板进入「指令」→「新建指令」，类型选 **Python 指令**
2. 把 .py 文件内容整体粘贴到代码区（或直接导入该文件），保存并命名为「导出网页HAR」
3. 保存后即出现在指令列表中，在流程里像普通组件一样拖入使用

## 二、输入参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `url` | 字符串 | 是 | - | 目标网页完整地址，如 `https://example.com/page` |
| `out_dir` | 字符串 | 是 | - | HAR 输出目录绝对路径，不存在会自动创建 |
| `wait_sec` | 整数 | 否 | 3 | 页面加载完成后额外等待秒数，用于捕获异步请求 |
| `url_filter` | 字符串 | 否 | `*` | 录制过滤通配符，如 `*://api.example.com/*` 只录指定域 |
| `storage_state` | 字符串 | 否 | 空 | 登录态 json 路径，传入后免登录录制 |

输出三个值：`success`（是否成功）、`har_path`（HAR 绝对路径）、`message`（结果说明）。

## 三、依赖安装（关键步骤）

影刀内置 Python 环境需要装 playwright，否则运行报 ImportError：

```
python -m pip install playwright
python -m playwright install chromium
```

具体执行方式：在影刀中新建「命令行」指令跑上面两条命令，或直接找到影刀安装目录下的 `python.exe` 执行。浏览器下载需联网，首次约 100MB+。

## 四、可复用方式

- 批量：循环调用指令，每次传不同 `url`，`out_dir` 传同一目录即可自动按时间戳命名多个 HAR
- 定时：包进主流程后用影刀「定时任务」触发，即实现无人值守周期抓取
- 登录站点：首次手动生成 `state.json` 后，把路径固定传给 `storage_state`，后续全自动

```<yyb-product>
[导出网页HAR_影刀指令.py](<C:\Users\EDY\AppData\Roaming\Tencent\Marvis\User\oAN1i2csE047j99GTcirrC4FyKEg\workspace\conv_19ff47ed3f9_f2dc789f6562\output\导出网页HAR_影刀指令.py>)
```

### [用户 · 2026-08-12 13:49:30]

out_dir是什么

### [AI · 2026-08-12 13:49:35]

`out_dir` 是 **HAR 文件的保存目录**，即生成的 `.har` 文件写到哪个文件夹。

- 传入一个文件夹的绝对路径，比如 `D:\har_files`，指令运行后会在该目录下生成类似 `har_1723456789.har` 的文件
- 目录不存在会自动创建，不需要你提前建好
- 同一个目录可以反复用：每次运行会按当前时间戳生成新文件名，不会互相覆盖

所以它和你之前问的"输出目录"是一个意思——脚本里的 `out_dir` 对应影刀指令表单里的 `out_dir` 参数，填你想存放抓包结果的文件夹路径即可。