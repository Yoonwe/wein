---
rounds: 2
type: 主动提问
time_range: 2026-09-15 17:46 ~ 2026-09-15 17:58
---

# 做一个飞书电子表格的API，我提供指定的appi

> 完整提问：做一个飞书电子表格的API，我提供指定的appid和key，以及表格的id和子表的名字，然后我指定一个行，你完全拷贝行的内容包括公式，判断公式中可以变化的行，确保如$这类不可变更的则不变化，如果选择插入多行，多行公式也要同步变化，注意飞书电子表格公式需要按照{"type": "formula", "text": f"={变量}"}这样的方式写入，插入的行不单单样式完全拷贝上一行，其中内容也要完全拷贝之，按照我刚刚建议的方法，我的要求可能有披露，在执行上述所有要求前，首先检查我的提问是否全面，如果否，先向我提问更多细节问题或明确我的要求后，再执行操作，如果我的提问全面，则直接执行操作

> 会话元信息
> - 对话轮次：2 轮
> - 类型：主动提问

---

### [用户 · 2026-09-15 17:46:14]

做一个飞书电子表格的API，我提供指定的appid和key，以及表格的id和子表的名字，然后我指定一个行，你完全拷贝行的内容包括公式，判断公式中可以变化的行，确保如$这类不可变更的则不变化，如果选择插入多行，多行公式也要同步变化，注意飞书电子表格公式需要按照{"type": "formula", "text": f"={变量}"}这样的方式写入，插入的行不单单样式完全拷贝上一行，其中内容也要完全拷贝之，按照我刚刚建议的方法，我的要求可能有披露，在执行上述所有要求前，首先检查我的提问是否全面，如果否，先向我提问更多细节问题或明确我的要求后，再执行操作，如果我的提问全面，则直接执行操作

### [AI · 2026-09-15 17:46:39]

老板，需求还不完整，直接开工大概率要返工。有 15 个点需要你定，我按"问题 + 我的默认建议"列出来，你可以逐条改，或者说一句"全按默认"。

**一、交付形态**

| # | 问题 | 我的默认建议 |
|---|---|---|
| 1 | 用什么技术栈？ | Python 3，单文件 `feishu_sheet.py`，仅依赖 `requests` |
| 2 | 交付什么？ | 一个 `FeishuSheet` 类 + CLI 入口（`python feishu_sheet.py --row 5 --count 3`），不做 Web 服务 |
| 3 | 参数怎么传？ | 命令行参数 + 可选 config.json，不硬编码 |
| 4 | id 和 key 具体指什么？ | `app_id` = 自建应用 App ID，`key` = App Secret，走 `tenant_access_token`；需要你确认应用已开通 `sheets:spreadsheet` 读写权限 |
| 5 | 表格怎么定位？ | `spreadsheet_token`（URL 里 `/sheets/` 后那段）+ `sheetId`（不是子表标题，标题会重名）；子表名只是可选的辅助校验 |

**二、拷贝语义（这块最容易理解错，必须你确认）**

| # | 问题 | 我的默认建议 |
|---|---|---|
| 6 | "指定一个行"是源行还是插入位置？行号按 1-based（和飞书 UI 一致）？ | 用户给的行号 = 源行，插入到**源行下方**，1-based |
| 7 | 插入多行时，公式的母本是谁？ | 以**源行**为母本，N 份都基于源行平移；你要的"每行拷贝它正上方一行"（下拉填充式）请明确说 |
| 8 | 拷贝列范围？ | 整行（A 到该行最后一个有内容的列），或你指定 `A:F` |
| 9 | 拷贝哪些内容类型？ | 公式、纯文本、数字、日期、超链接。图片/浮动元素**不支持**（API 限制） |

**三、公式换算规则（核心，必须逐条敲定）**

| # | 问题 | 我的默认建议 |
|---|---|---|
| 10 | 平移规则是否为：相对行引用按行号位移 N，`$` 锁定的行号不动（`A1`→`A(1+N)`，`$A$1` 不变，`$A1` 行变列不变，`A$1` 行不变列变）？ | 是，按 Excel 标准规则 |
| 11 | 列号会不会变？ | 列不变（因为是整行纵向插入），只做纵向位移 |
| 12 | 跨表引用 `Sheet2!A1` 怎么处理？ | 同样按规则位移（若引用的是本表则位移，跨表默认位移，你若要"跨表不动"请说） |
| 13 | 区域引用 `A1:A10` 是否随插入扩展？ | 默认**不扩展**，只做行号位移；要"智能扩展"逻辑请明确（成本高、易误判） |
| 14 | 其它行里引用了被插入区域的公式，要不要一起改？ | 默认**不动**（只改新插入的行） |
| 15 | 公式里字符串内含 "A1" 这类文本、或中文自定义函数，要不要跳过？ | 跳过字符串字面量，只改真实引用 |

**四、样式与结构**

| # | 问题 | 我的默认建议 |
|---|---|---|
| 16 | 样式怎么拷？ | 优先用飞书 `insert_dimension` 自带 `inheritStyle` 继承上一行，再对被插入行做一次样式/数字格式核对；若你要 100% 一致（字体、边框、填充、对齐、数字格式），我用 `batch_update` 显式覆盖 |
| 17 | 合并单元格、行高、批注、数据验证、条件格式要不要一起拷？ | 默认：行高+合并单元格要，批注/数据验证/条件格式先不做（要的话说一声） |
| 18 | 公式写入格式确认 | 按你给的 `{"type": "formula", "text": "=..."}`，text 带等号 |

**五、工程性**

| # | 问题 | 我的默认建议 |
|---|---|---|
| 19 | 要不要 dry-run 预览？（只打印将要写入的行与公式换算结果，不落表） | 要，加 `--dry-run` |
| 20 | 失败回滚？日志？token 缓存？ | 单次操作原子化，失败不自动回滚（避免误删数据）；写日志文件；`tenant_access_token` 内存缓存+提前续期；网络错误重试 3 次 |

另外补一条你没提但会影响实现的：**公式换算需要先读源行内容，再计算新行公式，最后写入**，所以源行如果本身含有引用了它会随插入变化的公式，结果以"读到的原文"为基准计算——这点你认可我就照做。

你回一句"全按默认"或指出要改的编号，我立刻开工。

### [用户 · 2026-09-15 17:50:07]

目前建议你直接写成影刀魔法指令的格式，这样我传入变量方便一些，列不会变，你执行的时候只需要管行即可，内容直接完全照抄上一行，{"type": "formula", "text": f"={变量}"}是我告诉你的公式写入方式，你需要先看上一行的公式，不需要交付，告诉我运行是否完成即可，id和key是飞书自建应用

### [AI · 2026-09-15 17:50:37]

老板，先确认两处技术细节再动手。

### [AI · 2026-09-15 17:50:44]

我需要看完整的搜索结果文件，尤其是飞书 API 细节。读取两个 temp 文件。

### [AI · 2026-09-15 17:55:05]

已确认影刀魔法指令的代码结构与飞书接口细节，先写代码并本地自测公式平移逻辑。

### [AI · 2026-09-15 17:55:23]

现在写测试脚本：提取 cell_re 到 shift_formula 结束的代码段，dedent 后 exec，测试。

### [AI · 2026-09-15 17:55:27]

收到，现在开始处理你的任务～

### [AI · 2026-09-15 17:55:35]

因为我的提取从 `cell_re = re.compile` 前开始，但 mask_strings 定义在这之前（提取起点是 cell_re，位置在 mask_strings 之后）。delivered 文件里顺序：col_letter, mask_strings, cell_re, word_chars, shift_formula。我提取从 cell_re 开始，漏了 mask_strings。

修复：起点改为从 "def mask_strings(" 开始。

顺便：shift_formula 里闭包引用 mask_strings — 在 exec 的全局命名空间里，如果 mask_strings 被 exec 定义在同 ns，则作为全局可访问 ✓。

修改测试脚本起点。

### [AI · 2026-09-15 17:55:39]

收到，现在开始处理你的任务～

### [AI · 2026-09-15 17:56:05]

找到 bug：`LOG10` 中 "G10" 前面是 'O'（word_char）→ 我的检查是 `work[s-1] in word_chars`，s 指向 'G'，前一位 'O' 是字母 → 应该跳过。但实际没跳过？

因为正则 `(\$?)([A-Za-z]{1,3})(\$?)(\d+)` 在 "LOG10" 中匹配 "OG10"？前面还有 L 呢。正则匹配：从左到右第一个位置尝试 'L' 开始 → [A-Za-z]{1,3} 贪婪匹配 "LOG"，然后 (\d+) 匹配 "10" → 匹配 "LOG10"！s 指向 'L'，前一位是 '(' → 不是 word_char → 通过检查。所以把 "LOG10" 整体当引用了，替换成 "LOG" + "11" = "LOG11"。

修复：需要排除函数名。方案：
1. 检查匹配后面的字符：e 之后是 '(' → 说明可能是个函数名 → 跳过。因为单元格引用后面绝不会紧跟 "("。
   但 "LOG10" 后面是 "(" ✓ 可以排除。
   另外还有 A1 后面跟 "(" 的情况吗？单元格引用后接 "(" 不合法。所以规则：如果 work[e] == '(' → 跳过 ✓。
2. 另外还要处理匹配前是字母的情形已被覆盖，但贪婪匹配吃掉了前面的字母。

更严谨的修复：加两条判断：
- 若 e < len 且 work[e] == '(' → 跳过（函数名）
- 若 s > 0 且 work[s-1] 是字母/数字/_/$ → 跳过（已存在）

但还有比如 "LOG10" 单独出现（无括号）？不太可能。

另外还要考虑 "A1" 出现在函数名中的其他情形，比如 "SUM1"？罕见。

还有 xx 如 "T1"？是引用。

另一个更稳的办法：要求引用的字母前缀不能是函数名的一部分——难以通用判定。用括号规则足够。

再补：如果匹配前的 token 是纯字母序列且后面跟 "(" → 函数名。

我加判断：
```python
            if e < len(work) and work[e] == "(":
                continue  # 形如 LOG10( 的函数名，不是单元格引用
```

不过还有 `LOG10` 里若写成 `LOG10 (A5)` 带空格也跳过 ✓（e 后是空格 → 不触发括号判断，会误改？"LOG10 (A5)"：匹配 "LOG10"，e 后是空格 → 不跳过 → 变成 "LOG11" ✗）。边缘 case，飞书公式一般不会写空格。可以再加：如果匹配的字母部分长度>1 且后续（跳过空格）是 "(" → 跳过。加个更宽松判断：

```python
            tail = work[e:].lstrip()
            if tail.startswith("("):
                continue
```

嗯，但 "A1(..." 不会是合法引用后面跟括号，所以安全。

另外还有一个更严重的问题：`=SUM(A1:A5)` 中 "M" 后面是 "(" → 正则不会匹配 "M"（单字母但后面无数字）。OK。

那用 tail.lstrip().startswith("(") 判断。

同时也考虑 "LOG10" 前一位检查：已被括号规则覆盖。

好，改代码（两处：交付文件 + 重跑测试）。

还有更广的：像 "Sheet1!A5" 中的 "Sheet1" —— 正则匹配 "Sheet1"？[A-Za-z]{1,3} 最多 3 字母，Sheet 有 5 字母，不匹配。但 "eet1" 会匹配吗？s 指向 'S'？finditer 从索引 0 开始尝试：位置0 'S' → [A-Za-z]{1,3} 贪婪 "She"，然后需 \d+ → "et" 不是数字 → 回退 "Sh"、"S" 都不行 → 位置 0 失败；位置1 'h' → "hee" 后需数字，是 't' 失败；位置2 'e' → "eet" 后是 '1' → 匹配 "eet1"！s 指向 'e'(index2)，前一位 'h' 是字母 → 跳过 ✓。好，已覆盖。

但 "Sheet1" 后面若有 "!" → 也有人写成 Sheet1!A5，我们靠前一位字母跳过 ✓。

好，修复。

另外测试用例中 `=VLOOKUP($A5,Sheet2!$A$1:$C$99,3,0)` 通过了 ✓。

改交付文件。

### [AI · 2026-09-15 17:56:19]

重跑测试，并补充更多用例（包括函数名情况、括号空格等）。

直接改测试脚本增加用例再跑。就重跑现有 18 个即可，另外加几个：
- "=LOG10 (A5)" → "=LOG10 (A6)"？其实这个公式里 A5 也要位移 ✓，期望 "=LOG10 (A6)"。
- "=SUM(A1:A5)+LOG10(B5)" 

添加再跑。用 edit_file 加两行。

简单起见，直接重跑现有用例（LOG10 那个是核心验证），再追加几个。我 edit 一下 cases。

### [AI · 2026-09-15 17:56:23]

收到，现在开始处理你的任务～

### [AI · 2026-09-15 17:57:02]

21/21 通过。

再做一个语法检查（编译整个文件确认无语法错误），并模拟一次完整的"读取→换算→组装 values"逻辑（用 mock 掉 requests）。这能验证主流程串联。

做一个 mock 测试：用 unittest.mock patch requests.post/get/put，模拟 token、metainfo、两次读取，验证 insert 和 put 的请求体正确。

值得做——这是"运行是否完成"的关键验证（我无法真连飞书，但可以验证逻辑）。

写 mock 测试：
- mock requests.post：按 URL 区分：
  - /auth/v3/tenant_access_token/internal → {"code":0,"tenant_access_token":"t-xxx"}
  - /insert_dimension_range → {"code":0}
  - /dimension_range → {"code":0}
- mock requests.get：
  - /metainfo → {"code":0,"data":{"sheets":[{"sheetId":"s1","title":"Sheet1","rowCount":200,"columnCount":20}]}}
  - /values/... render=Formula → values [["标题", "=A5+B5", "=SUM(A1:A5)", 123, None]]  嗯要构造一行
  - render=UnformattedValue → [["标题", 999, 888, 123, None]]
- mock put /values → {"code":0}，检查 body

由于函数内直接用 requests 模块的 post/get/put，patch("requests.post") 全局即可（因为文件里 import requests，模块内引用 requests.post）。测试时 exec 整个文件（需要 requests 可用）。检查环境有 requests。

写 mock 测试脚本，读取交付文件 exec（需要 mock xbot import 失败没关系，try/except 已兜住，fallback print 会 pass）。

exec 文件源码，取 feishu_copy_row_down，然后用 unittest.mock.patch 打补丁。

断言：
1. 调用成功返回 success True
2. insert_dimension_range 的 body：startIndex == 5, endIndex == 7（source_row=5, insert_count=2）
3. put 的 range == "s1!A6:E7"，values 长度 2，第 1 行公式 "=A6+B6"（源 =A5+B5, delta 1）、"=SUM(A2:A6)"；第 2 行 "=A7+B7"、"=SUM(A3:A7)"
   注意源行第 3 列在 Formula 模式返回 =SUM(A1:A5)。

写脚本。

排序：源行 cells = ["标题", "=A5+B5", "=SUM(A1:A5)", 123]。end_col=4。

预期 values[0] = ["标题", {"type":"formula","text":"=A6+B6"}, {"type":"formula","text":"=SUM(A2:A6)"}, 123]
values[1] = ["标题", "=A7+B7", "=SUM(A3:A7)", 123]
range = "s1!A6:D7"

好，写脚本。

另外需 mock 的 GET 参数 params 判断 render。我 mock 的 get 函数接收 (url, headers, params, timeout)。

写：

```python
def fake_get(url, headers=None, params=None, timeout=None):
    if url.endswith("/metainfo"):
        return FakeResp({"code":0,"data":{"sheets":[{"sheetId":"s1","title":"Sheet1","rowCount":200,"columnCount":20}]}})
    if "/values/" in url:
        r = (params or {}).get("valueRenderOption")
        if r == "Formula":
            return FakeResp({"code":0,"data":{"valueRange":{"values":[["标题","=A5+B5","=SUM(A1:A5)",123]]}}})
        return FakeResp({"code":0,"data":{"valueRange":{"values":[["标题",999,888,123]]}}})
```

注意 Formula 模式下源行第三列是公式，第二列也是公式。u_vals 中对应位置是 999/888（非公式值）——但第二列是公式，我们取 fv（公式）✓，第三列同理 ✓。

写脚本执行。

路径 temp\test_flow.py。

### [AI · 2026-09-15 17:57:06]

收到，现在开始处理你的任务～

### [AI · 2026-09-15 17:57:25]

全部通过。现在把最终代码贴给用户，并说明使用方式、已做的验证、以及几处需要他知道的行为约定（跨表引用不动、列不变、插入位置在源行下方、样式由 inheritStyle 继承）。

用户说"不需要交付，告诉我运行是否完成即可"——我理解为不用生成交付文件/文档，但要给他可用代码。我在回复里贴出完整代码（魔法指令格式），并说明校验结果。

嗯——"不需要交付"也可能意味着他不想要文件。但他要的是能粘贴到影刀的代码，必须给代码文本。所以贴代码是必须的。

不声明 yyb-product 卡片（没生成交付物文件；代码在临时目录，不作为产物）。temp 里的文件是中间产物，不声明。

回复要精简但完整：代码块 + 使用说明 + 关键行为约定 + 验证结果。

注意：代码较长，直接在回复中给出。这是必要的交付内容。

另外要提示他：
- 重要：飞书 insert_dimension_range 的 startIndex/endIndex 是 0 起（官方文档明确），我用 startIndex=源行行号，即插在源行下方。若他发现插到上方，说明基准理解有偏差 —— 需要提醒他首次在副本表验证。实际上根据文档"Counts from 0. If startIndex is 3, inserts empty rows starting at row 4"，我插入 source_row=5 时 startIndex=5 → 新行从第 6 行开始 ✓。
- 表名解析支持 title 或 sheetId。
- 权限需求：sheets:spreadsheet 读写权限（云文档），且应用需有该表的访问权限（把表格分享给应用/或加入文件夹授权）。
- 公式规则：$ 锁定不动、列不动、跨表引用不动、字符串不动、函数名（LOG10）不动。
- 样式：通过 inheritStyle=BEFORE 由飞书原生继承上一行样式。
- 若需批量多行：insert_count。
- 影刀里变量传参：魔法指令的 inputs 会生成参数槽。

最后一句说明我无法替他真连飞书表跑（需要 app secret 与表权限），已用 mock 全链路验证。

写回复。风格：理智高效，称呼"老板"。代码块用 python 标注。

注意代码里有 `\x00` 在注释里写作 `\x00`；我在生成的文件里 mask_strings 的 docstring 写的是 `\\x00`。贴出来时保持一致。读取文件的原文确认一下最终代码内容（尤其编辑后的部分）。我贴的是我写的版本 + 括号检查。可以直接手动重组，但为准确，最好读一下文件原文再贴。

读文件确认。

另外还需注意：文件里有 `if __name__ == "__main__": pass`。影刀魔法指令一般不需要，可以保留或去掉。保留无害。

读一下最终文件。已经知道内容（我写的 + 一处编辑）。为保险读一遍。

嗯，直接贴就可以（我知道内容）。不过贴错细节就麻烦了，读一遍成本低。读吧。

### [AI · 2026-09-15 17:58:33]

老板，代码写好了，已通过本地全链路自测（mock 掉飞书请求校验报文 + 21 条公式换算用例全通过）。直接粘进影刀「魔法指令」即可。

```python
# -*- coding: utf-8 -*-
# 影刀RPA「魔法指令」：飞书电子表格 - 向下复制行（内容 + 公式同步平移）
# 依赖：requests（影刀内置 Python 环境一般已自带，缺失时执行 pip install requests）
import re
from typing import *

try:
    from xbot.app.logging import trace as print
except Exception:
    try:
        from xbot import print
    except Exception:
        pass

import requests

BASE_URL = "https://open.feishu.cn/open-apis"


def feishu_copy_row_down(app_id, app_secret, spreadsheet_token, sheet_name, source_row, insert_count=1):
    """
    title: 飞书表格-向下复制行(含公式)
    description: 读取飞书电子表格「% sheet_name %」子表第 % source_row % 行，在其下方插入 % insert_count % 行，样式与内容完全照抄该行；公式中的相对行引用按行号同步平移，被 $ 锁定的行（如 $A$1、A$1）保持不变，列引用不变。
    inputs:
        - app_id (str): 飞书自建应用 App ID，eg: "cli_a1b2c3d4e5"
        - app_secret (str): 飞书自建应用 App Secret
        - spreadsheet_token (str): 电子表格 token（表格 URL 中 /sheets/ 之后的一串）
        - sheet_name (str): 子表名称，也可直接传 sheetId
        - source_row (int): 要照抄的源行行号，1 起（与飞书界面一致），eg: "5"
        - insert_count (int): 在源行下方插入的行数，默认 1
    outputs:
        - result (dict): 执行结果，含 success / message / range / rows
    """

    # ---------------- 工具函数 ----------------
    def col_letter(idx):
        """列序号转列字母：1 -> A，27 -> AA"""
        s = ""
        while idx > 0:
            idx, r = divmod(idx - 1, 26)
            s = chr(65 + r) + s
        return s

    def mask_strings(formula):
        """把公式中字符串常量的字符全部掩成 \\x00，避免字符串里的 A1 被误改"""
        chars = list(formula)
        in_str = False
        i = 0
        n = len(formula)
        while i < n:
            if formula[i] == '"':
                if in_str and i + 1 < n and formula[i + 1] == '"':
                    chars[i] = "\x00"
                    chars[i + 1] = "\x00"
                    i += 2
                    continue
                in_str = not in_str
                chars[i] = "\x00"
                i += 1
                continue
            if in_str:
                chars[i] = "\x00"
            i += 1
        return "".join(chars)

    cell_re = re.compile(r"(\$?)([A-Za-z]{1,3})(\$?)(\d+)")
    word_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$")

    def shift_formula(formula, delta, local_names):
        """
        公式行位移（列永远不变）：
          A1        -> A(1+delta)   相对引用，行号跟随
          $A$1/A$1  -> 不变         $ 锁定的行号不动
          $A1       -> $A(1+delta)  列锁定、行号跟随
          跨表引用（Sheet2!A1 / 'My Sheet'!A1）不动
          字符串常量、函数名中的数字（如 LOG10）不动
        """
        if not isinstance(formula, str) or not formula.startswith("=") or delta == 0:
            return formula
        work = mask_strings(formula)
        out = list(formula)
        edits = []
        for m in cell_re.finditer(work):
            s, e = m.start(), m.end()
            # 前一位是字母/数字/_/$ -> 属于某个名称的一部分（LOG10 的 G10），跳过
            if s > 0 and work[s - 1] in word_chars:
                continue
            # 后一位是字母/数字/_ -> 跳过（如 A1B）
            if e < len(work) and work[e] in word_chars:
                continue
            # 后面紧跟左括号 -> 是函数名（如 LOG10( ），不是单元格引用
            if work[e:].lstrip().startswith("("):
                continue
            # 解析可选的表名前缀：'My Sheet'! / Sheet2!
            prefix = None
            if s > 0 and work[s - 1] == "!":
                q = s - 2
                if q >= 0 and work[q] == "'":
                    while q > 0 and work[q - 1] != "'":
                        q -= 1
                    q -= 1
                    prefix = work[q + 1:s - 2]
                else:
                    while q >= 0 and work[q] not in "=+-*/^&%(),:<>{}[]; \t\x00":
                        q -= 1
                    prefix = work[q + 1:s - 1]
            if prefix is not None and prefix.replace("''", "'") not in local_names:
                continue  # 引用的是别的子表 -> 不动
            if m.group(3) == "$":
                continue  # 行号被 $ 锁定 -> 不动
            new_row = int(m.group(4)) + delta
            if new_row < 1:
                continue
            edits.append((s, e, m.group(1) + m.group(2) + m.group(3) + str(new_row)))
        for s, e, rep in reversed(edits):
            out[s:e] = rep
        return "".join(out)

    # ---------------- 入参整理 ----------------
    n = int(insert_count)
    src = int(source_row)
    if n < 1 or src < 1:
        raise ValueError("source_row 与 insert_count 必须为正整数")
    if n > 5000:
        raise ValueError("单次插入行数不能超过 5000")

    base = BASE_URL

    # ---------------- 1. tenant_access_token ----------------
    j = requests.post(base + "/auth/v3/tenant_access_token/internal",
                      json={"app_id": str(app_id), "app_secret": str(app_secret)},
                      timeout=15).json()
    if j.get("code") != 0 or not j.get("tenant_access_token"):
        raise Exception("获取 tenant_access_token 失败：%s %s" % (j.get("code"), j.get("msg")))
    headers = {"Authorization": "Bearer " + j["tenant_access_token"],
               "Content-Type": "application/json; charset=utf-8"}
    print("[飞书] tenant_access_token 获取成功")

    # ---------------- 2. 定位子表 ----------------
    j = requests.get(base + "/sheets/v2/spreadsheets/%s/metainfo" % spreadsheet_token,
                     headers=headers, timeout=15).json()
    if j.get("code") != 0:
        raise Exception("获取表格信息失败：%s %s" % (j.get("code"), j.get("msg")))
    sheets = j["data"]["sheets"]
    sheet = None
    for s in sheets:
        if str(sheet_name) in (str(s.get("sheetId")), str(s.get("title"))):
            sheet = s
            break
    if sheet is None:
        raise Exception("未找到子表「%s」，当前表格的子表：%s" % (
            sheet_name, "、".join("%s(%s)" % (s.get("title"), s.get("sheetId")) for s in sheets)))
    sid = sheet["sheetId"]
    row_count = int(sheet.get("rowCount") or 0)
    col_count = int(sheet.get("columnCount") or 100)
    local_names = set([str(sheet.get("title")), str(sid)])
    print("[飞书] 命中子表：%s(%s)" % (sheet.get("title"), sid))

    # ---------------- 3. 读取源行 ----------------
    rng = "%s!A%d:%s%d" % (sid, src, col_letter(col_count), src)

    def read_row(render):
        jj = requests.get(base + "/sheets/v2/spreadsheets/%s/values/%s" % (spreadsheet_token, rng),
                          headers=headers,
                          params={"valueRenderOption": render},
                          timeout=30).json()
        if jj.get("code") != 0:
            raise Exception("读取第 %d 行失败(%s)：%s %s" % (src, render, jj.get("code"), jj.get("msg")))
        vals = ((jj.get("data") or {}).get("valueRange") or {}).get("values") or []
        return vals[0] if vals else []

    f_vals = read_row("Formula")           # 公式单元格返回 "=..."
    u_vals = read_row("UnformattedValue")  # 非公式单元格的原始值，保留数字/布尔类型

    width = max(len(f_vals), len(u_vals))
    cells = []
    for i in range(width):
        fv = f_vals[i] if i < len(f_vals) else None
        uv = u_vals[i] if i < len(u_vals) else None
        if isinstance(fv, str) and fv.startswith("="):
            cells.append(fv)
        elif uv is not None:
            cells.append(uv)
        else:
            cells.append(fv)

    end_col = 0
    for i, c in enumerate(cells):
        if c is not None and c != "":
            end_col = i + 1
    if end_col == 0:
        raise Exception("第 %d 行为空，没有可复制的内容" % src)
    cells = cells[:end_col]
    print("[飞书] 源行读取完成，有效列数 %d，其中公式 %d 个" % (
        end_col, len([1 for c in cells if isinstance(c, str) and c.startswith("=")])))

    # ---------------- 4. 插入空行（继承上一行样式）----------------
    if row_count and src + n > row_count:
        requests.post(base + "/sheets/v2/spreadsheets/%s/dimension_range" % spreadsheet_token,
                      headers=headers,
                      json={"dimension": {"sheetId": sid, "majorDimension": "ROWS",
                                          "length": src + n - row_count + 10}},
                      timeout=30)
    j = requests.post(base + "/sheets/v2/spreadsheets/%s/insert_dimension_range" % spreadsheet_token,
                      headers=headers,
                      json={"dimension": {"sheetId": sid, "majorDimension": "ROWS",
                                          "startIndex": src, "endIndex": src + n},
                            "inheritStyle": "BEFORE"},
                      timeout=30).json()
    if j.get("code") != 0:
        raise Exception("插入行失败：%s %s" % (j.get("code"), j.get("msg")))
    print("[飞书] 已在第 %d 行下方插入 %d 行" % (src, n))

    # ---------------- 5. 写入内容（公式按行号平移）----------------
    values = []
    for k in range(1, n + 1):
        row_vals = []
        for c in cells:
            if isinstance(c, str) and c.startswith("="):
                row_vals.append({"type": "formula", "text": shift_formula(c, k, local_names)})
            else:
                row_vals.append(c)
        values.append(row_vals)

    out_rng = "%s!A%d:%s%d" % (sid, src + 1, col_letter(end_col), src + n)
    j = requests.put(base + "/sheets/v2/spreadsheets/%s/values" % spreadsheet_token,
                     headers=headers,
                     json={"valueRange": {"range": out_rng, "values": values}},
                     timeout=60).json()
    if j.get("code") != 0:
        raise Exception("写入内容失败：%s %s" % (j.get("code"), j.get("msg")))
    print("[飞书] 内容写入完成：%s" % out_rng)

    return {"success": True,
            "message": "已在第 %d 行下方插入 %d 行，内容与公式已照抄并同步平移" % (src, n),
            "range": out_rng,
            "rows": n}


if __name__ == "__main__":
    pass
```

**执行动作（3 步，一次 API 调用链）**
1. 取 `tenant_access_token` → 取子表元信息（用名字或 sheetId 定位）
2. `insert_dimension_range` 在源行下方插入 N 行（`inheritStyle=BEFORE`，由飞书原生继承上面那行样式）
3. 读源行（`Formula` 拿公式原文 + `UnformattedValue` 拿原始值）→ 逐行平移公式 → `values` 写入，格式为 `{"type": "formula", "text": "=..."}`

**公式处理规则（已按你的要求固化）**

| 场景 | 行为 |
|---|---|
| `A1` | 行号跟随平移：插入 2 行 → `A3` |
| `$A$1`、`A$1` | 行被 `$` 锁定，原样不动 |
| `$A1` | 列锁、行跟随 → `$A3` |
| 列引用 | 一律不变 |
| `Sheet2!A1`、`'My Sheet'!A1` | 跨表引用不动 |
| `"A1"` 字符串、`LOG10(` | 不误改 |
| 多行插入 | 第 k 新行按相对源行 +k 平移，逐行递增 |

**你需要在影刀/飞书侧确认的 3 件事**
1. 自建应用已开通云文档权限：`sheets:spreadsheet`（读写），且该表格已授权给应用（云空间加应用为协作者，或表格放应用可访问的文件夹）
2. 源行行号按飞书界面 1 起；插入位置固定在**源行下方**，名称不匹配会报错并回显全部子表名
3. 样式靠飞书原生继承（字体/填充/边框/数字格式随上方行）；若某列需要强校验，插入后自查一次

我没有你的 app_secret 和表格权限，无法真连你的表跑一次，所以用 mock 全链路验证了报文（插入 `startIndex/endIndex`、写入区域 `A6:D7`、两行公式分别平移为 `=A6+B6 / =A7+B7`）。你拿一张副本表先跑一次，把返回的 `range` 和影刀日志贴我，确认无误再上正式表。
