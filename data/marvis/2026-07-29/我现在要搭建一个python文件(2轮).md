---
rounds: 2
type: 主动提问
tags: [编程开发]
time_range: 2026-07-29 15:20 ~ 2026-07-29 15:22
---

# 我现在要搭建一个python文件

> 完整提问：我现在要搭建一个python文件，需要分别调用这两个文件。命名为主流程

> 会话元信息
> - 对话轮次：2 轮
> - 类型：主动提问

---

### [用户 · 2026-07-29 15:20:27]

我现在要搭建一个python文件，需要分别调用这两个文件。命名为主流程

### [AI · 2026-07-29 15:20:30]

老板要我把两个Python文件合成一个主流程来调用。我先读一下这两个文件的内容。

### [AI · 2026-07-29 15:20:34]

这两个文件分别是群聊通知和消息回复的调用示例，引用了同一个`通知`模块。我需要先看看该模块的具体实现，再搭建主流程。

### [AI · 2026-07-29 15:20:38]

两个目录下都有"通知.py"文件。让我看看它们的内容是否相同。

### [AI · 2026-07-29 15:20:52]

两个模块都在`通知.py`里，但位于不同目录且模块名相同。主流程需要使用 `importlib` 按路径加载来避免命名冲突。

### [AI · 2026-07-29 15:20:57]

验证一下模块加载是否正常：

### [AI · 2026-07-29 15:21:01]

PowerShell 不支持 `&&`，用 `;` 或者分两行。

### [AI · 2026-07-29 15:21:05]

模块加载验证通过。登记产物。

### [AI · 2026-07-29 15:21:10]

已生成主流程文件，模块加载验证通过。

```<yyb-product>
[主流程.py](<C:\Users\EDY\AppData\Roaming\Tencent\Marvis\User\oAN1i2csE047j99GTcirrC4FyKEg\workspace\conv_19facbf0210_45c28d322c33\output\主流程.py>)
```

**说明：**

- 使用 `importlib` 按路径加载两个原始模块，无需复制文件，原始结构保持不变
- 对外暴露 `notify()` 和 `reply()` 两个函数，支持指定参数或使用默认值
- 直接运行可进入交互菜单选择功能
- 其他脚本中引用：`from 主流程 import notify, reply`

### [用户 · 2026-07-29 15:21:59]

你只需要调用，不需要这么多参数，搞清楚一点

### [AI · 2026-07-29 15:22:11]

老板觉得我写得过于复杂了，参数太多。他想要一个更简洁的版本——直接调用两个文件，不需要交互式输入、不需要默认参数，也不需要写那么多函数封装。

回顾一下两个调用文件的内容：

**飞书群聊通知\调用.py**：
```python
APP_ID = "cli_a729a2469afed00c"
APP_SECRET = "cPVQMyS7***REDACTED***"
GROUP_NAME = "万威, 黄俊文, 肖晓雯"
MESSAGE = "abc"

if __name__ == "__main__":
    from 通知 import notify_group
    notify_group(app_id=APP_ID, app_secret=APP_SECRET, group_name=GROUP_NAME, message=MESSAGE)
```

**飞书消息回复\调用.py**：
```python
APP_ID = "cli_a729a2469afed00c"
APP_SECRET = "cPVQMyS7***REDACTED***"
MESSAGE_ID = "om_x100b553b7f9284b4c3f790e4b13825a"
REPLY_TEXT = "测试"

if __name__ == "__main__":
    from 通知 import reply_message
    reply_message(app_id=APP_ID, app_secret=APP_SECRET, message_id=MESSAGE_ID, text=REPLY_TEXT)
```

老板要的就是一个极简的主流程，只负责调用这两个文件。最干净的方式就是用 `os.system` 或 `subprocess` 直接运行这两个 `调用.py` 文件本身。或者用 importlib 加载并直接调用，但不需要多余的封装。

让我想想最简单的做法：直接用 subprocess 运行两个调用.py 文件，或者用 importlib 加载它们然后调用。

其实最简洁的方式：直接用 `os.system` 或 `subprocess.run` 调用两个 `调用.py` 脚本。

或者，直接 import 两个调用.py 脚本的模块（用 importlib 加载），然后调用它们的 main 部分。

但调用.py 中实际逻辑在 `if __name__ == "__main__"` 里，直接 import 不会执行。

所以我需要：
1. 用 importlib 加载两个调用.py 脚本
2. 执行它们的核心逻辑

或者更简单：直接 subprocess 执行两个 python 文件。

不过调用.py 里写的是 `from 通知 import notify_group`，那个"通知"模块与调用.py在同目录下。如果用 subprocess 执行，需要切换到对应目录。

让我重新想一下最简单的方式：

最简单的方式1：直接 os.system 或 subprocess 跑这两个调用.py
```python
import subprocess
subprocess.run(["python", r"C:\Users\EDY\Desktop\飞书api\飞书群聊通知\调用.py"])
subprocess.run(["python", r"C:\Users\EDY\Desktop\飞书api\飞书消息回复\调用.py"])
```

最简单的方式2：用 importlib 分别加载两个调用.py

其实方式1最简单直接。但调用.py 里有相对路径导入 from 通知 import notify_group，所以需要设置 cwd。

我重写一个极简版本。

### [AI · 2026-07-29 15:22:14]

它自动重命名了，因为之前那个文件还在。我应该先删掉旧的主流程.py，或者用这个新的文件路径。让我先删掉旧的，然后用正确的文件名重新写入。

### [AI · 2026-07-29 15:22:14]



### [AI · 2026-07-29 15:22:20]

现在把自动重命名的那个新文件移到正确的文件名。

### [AI · 2026-07-29 15:22:28]

等一下，`调用.py` 里有 `from 通知 import notify_group` 这样的相对导入，需要切换到对应目录下执行。修正一下：

### [AI · 2026-07-29 15:22:32]

旧的文件还在回收站所以还在？哦不对，delete 已经删到回收站了，但文件系统可能还有个同名记录。让我直接强制覆盖一个干净的文件名。先删掉旧的。

### [AI · 2026-07-29 15:22:32]



### [AI · 2026-07-29 15:22:40]

现在把新的重命名回来。

### [AI · 2026-07-29 15:22:44]

好，让我验证一下这个文件的内容是否正确。

### [AI · 2026-07-29 15:22:48]

内容正确。`os` 其实没用到，但无关紧要。简洁明了，就是一个循环执行两个调用.py。现在登记产物并输出最终回复。

### [AI · 2026-07-29 15:22:52]

搞定，就是循环调用两个文件，干净利落。

```<yyb-product>
[主流程.py](<C:\Users\EDY\AppData\Roaming\Tencent\Marvis\User\oAN1i2csE047j99GTcirrC4FyKEg\workspace\conv_19facbf0210_45c28d322c33\output\主流程.py>)
```